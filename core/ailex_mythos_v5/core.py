"""
AILEX-MYTHOS v5 — core.py
RecurrentCore: async forward pass with ACT (Graves 2016).
"""
from __future__ import annotations

import asyncio
import time
from typing import List, Optional

from .agents  import AnthropicAgentPool
from .config  import MythosCognitiveConfig
from .routing import (
    SHARED_EXPERTS, ConflictDetector, HaltingUnit, HiddenState,
    LoopQualityScorer, LoRADepthAdapter, MoERouter, OmegaMediator,
)
from .types   import AgentContribution, LoopResult


class RecurrentCore:
    def __init__(
        self,
        cfg:        MythosCognitiveConfig,
        agent_pool: Optional[AnthropicAgentPool] = None,
    ):
        self.cfg        = cfg
        self.agent_pool = agent_pool
        self.router     = MoERouter(top_k=cfg.n_experts_per_tok)
        self.adapter    = LoRADepthAdapter(
            rank=cfg.lora_rank,
            max_loops=cfg.max_loop_iters,
            decay_rate=cfg.injection_decay_rate,
        )
        self.halting  = HaltingUnit()
        self.conflict = ConflictDetector()
        self.scorer   = LoopQualityScorer()
        self.mediator = OmegaMediator()

    async def forward_async(
        self,
        context_e:         dict,
        domain:            str,
        secondary_domains: List[str],
        prelude_ambiguity: float,
        force_loops:       Optional[int] = None,
        request:           str = "",
        stream_orion:      bool = False,
    ) -> HiddenState:
        use_real = bool(self.agent_pool and self.agent_pool.available and request)

        if (domain == "vague"
                and prelude_ambiguity >= self.cfg.extreme_ambiguity_exit
                and force_loops is None):
            h = HiddenState(embedding=context_e, prelude_ambiguity=prelude_ambiguity)
            h.confidence = 0.0
            h.loop_depth = 0
            return h

        h         = HiddenState(embedding=context_e, prelude_ambiguity=prelude_ambiguity)
        max_t     = force_loops if force_loops is not None else self.cfg.max_loop_iters
        remainder = 1.0

        for t in range(1, max_t + 1):
            loop_start = time.time()

            adapt  = self.adapter.adapt(t, h, self.cfg)
            mode   = adapt["mode"]
            inj_w  = adapt["injection_w"]

            routed, weights = self.router.route(
                domain, secondary_domains, adapt, h, self.cfg
            )
            active    = SHARED_EXPERTS + routed
            conflicts = self.conflict.detect(active)

            tokens_this_loop = len(active) * 500
            if h.token_budget_used + tokens_this_loop > self.cfg.token_budget:
                break

            # ── Run routed experts in parallel ────────────────────────────────
            if use_real:
                async def _real(agent: str, w: float, idx: int) -> AgentContribution:
                    cw = self.conflict.resolve_weight(agent, conflicts, domain)
                    return await self.agent_pool.call_expert(  # type: ignore
                        agent=agent, w=w, idx=idx, request=request,
                        domain=domain, mode=mode, h=h, loop_t=t,
                        inj_w=inj_w, conflicts=conflicts, cfg=self.cfg,
                        conflict_w=cw,
                    )
                tasks = [_real(ag, wt, i) for i, (ag, wt) in enumerate(zip(routed, weights))]
                routed_contribs: List[AgentContribution] = list(await asyncio.gather(*tasks))
            else:
                async def _demo(agent: str, w: float, idx: int) -> AgentContribution:
                    await asyncio.sleep(0)
                    if h.is_circuit_open(agent):
                        h.record_circuit_failure(agent)
                        return AgentContribution(
                            agent=agent, loop=t, mode=mode, domain=domain,
                            signal="[CIRCUIT OPEN]", confidence=0.0,
                            flags=["circuit_open"], weight=0.0,
                        )
                    cw        = self.conflict.resolve_weight(agent, conflicts, domain)
                    final_w   = w * cw
                    mode_conf = {"exploration": 0.74, "refinement": 0.84, "precision": 0.91}[mode]
                    conf = min(0.97, max(0.30, mode_conf * (1 - idx * 0.04) * (1 + inj_w * 0.1)))
                    flags: List[str] = []
                    if h.prelude_ambiguity > 0.6:
                        flags.append("needs_clarification")
                    if mode == "precision" and idx == 0:
                        flags.append("high_impact")
                    if conf < 0.35:
                        h.record_circuit_failure(agent)
                    return AgentContribution(
                        agent=agent, loop=t, mode=mode, domain=domain,
                        signal=f"{agent} → {domain} [{mode}, T={t}, inj={inj_w:.2f}] [DEMO]",
                        confidence=conf, flags=flags, weight=final_w,
                    )
                tasks = [_demo(ag, wt, i) for i, (ag, wt) in enumerate(zip(routed, weights))]
                routed_contribs = list(await asyncio.gather(*tasks))

            # ── ORION synthesis ───────────────────────────────────────────────
            if use_real:
                orion = await self.agent_pool.call_orion(  # type: ignore
                    request=request, domain=domain, mode=mode, loop_t=t,
                    contribs=routed_contribs, conflicts=conflicts, cfg=self.cfg,
                    stream=stream_orion,
                )
            else:
                arb = self.mediator.arbitrate(conflicts, routed_contribs, domain)
                orion = AgentContribution(
                    agent="ORION", loop=t, mode=mode, domain=domain,
                    signal=f"ORION orchestration — depth {t} [DEMO]",
                    confidence=min(0.95, 0.70 + t * 0.02),
                    flags=["orchestrator"], weight=1.0,
                )

            contribs = [orion] + routed_contribs

            arbitration_str = (
                orion.signal[:120] if use_real
                else self.mediator.arbitrate(conflicts, contribs, domain)
            )

            quality = self.scorer.score(contribs, conflicts)
            p_halt  = self.halting.compute(t, domain, h, self.cfg)

            loop_res = LoopResult(
                loop=t, mode=mode, active_agents=active,
                contributions=contribs, halt_prob=p_halt,
                cumulative=0.0,
                quality_score=quality, conflicts=conflicts,
                halted=False,
                backtracked=adapt["backtracking"],
                arbitration=arbitration_str,
            )

            h.update(loop_res, remainder, tokens_this_loop)
            remainder = h.remainder

            loop_res.cumulative = round(h.confidence, 4)
            loop_res.halted     = h.confidence >= self.cfg.act_threshold

            if time.time() - loop_start > self.cfg.loop_timeout_s:
                break

            if force_loops is None and t >= self.cfg.min_loops:
                if h.confidence >= self.cfg.act_threshold:
                    break

        return h

    def forward(self, *args, **kwargs) -> HiddenState:
        try:
            loop = asyncio.get_running_loop()
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, self.forward_async(*args, **kwargs))
                return future.result()
        except RuntimeError:
            return asyncio.run(self.forward_async(*args, **kwargs))
