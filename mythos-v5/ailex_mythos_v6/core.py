"""
AILEX-MYTHOS v6 — core.py
Hierarchical RecurrentCore: full parallel agents + neural layers + CHAOS critic
+ Neural Efficiency + P-FIT Integration + Working Memory + DMN + Attentional Gate.

Neuroscience-grounded layers (research-based):
  - Neural Efficiency: prune weak agents, early consensus halting
  - P-FIT Integration: explicit parietal/frontal stream synthesis
  - Working Memory: active forgetting, rehearsal, capacity management
  - Default Mode Network: spontaneous cross-domain insights
  - Attentional Gate: 4-stage signal filtering before ORION
"""
from __future__ import annotations

import asyncio
import time
from typing import List, Optional

from .agents                import AnthropicAgentPool, DOMAIN_AFFINITY
from .config                import MEMORY_DB, MythosCognitiveConfig
from .constitutional_critic import run_critique_loop
from .neural_layers         import NeuralLayerBundle
from .neural_efficiency        import NeuralEfficiencyOptimiser
from .integration_layer        import PFITIntegrationLayer
from .working_memory           import WorkingMemoryOptimiser
from .default_mode             import DefaultModeNetwork
from .attentional_gate         import AttentionalGate
from .neural_complexity        import NeuralComplexityAnalyser
from .apdof                    import APDOFEngine
from .neural_depth_intensity   import NeuralDepthIntensity
from .neural_connectivity      import NeuralConnectivityMap
from .routing               import (
    ConflictDetector, HaltingUnit, HiddenState,
    LoopQualityScorer, LoRADepthAdapter, MoERouter, OmegaMediator,
    SHARED_EXPERTS,
)
from .types                 import AgentContribution, CritiqueResult, LoopResult


class RecurrentCore:
    def __init__(
        self,
        cfg:        MythosCognitiveConfig,
        agent_pool: Optional[AnthropicAgentPool] = None,
    ):
        self.cfg      = cfg
        self.pool     = agent_pool
        self.router   = MoERouter(top_k=cfg.n_experts_per_tok)
        self.adapter  = LoRADepthAdapter(cfg.lora_rank, cfg.max_loop_iters, cfg.injection_decay_rate)
        self.halting  = HaltingUnit()
        self.conflict = ConflictDetector()
        self.scorer   = LoopQualityScorer()
        self.mediator = OmegaMediator()
        self.neural   = NeuralLayerBundle(MEMORY_DB, []) if cfg.use_neural_layers else None
        # Neuroscience-grounded layers (research-based, April 2026)
        self.efficiency = NeuralEfficiencyOptimiser()
        self.pfit       = PFITIntegrationLayer()
        self.wm         = WorkingMemoryOptimiser()
        self.dmn        = DefaultModeNetwork()
        self.attn_gate     = AttentionalGate()
        self.complexity    = NeuralComplexityAnalyser()
        self.apdof_eng     = APDOFEngine()
        self.depth_engine  = NeuralDepthIntensity()
        self.conn_map      = NeuralConnectivityMap()

    async def forward_async(
        self,
        context_e:         dict,
        domain:            str,
        secondary_domains: List[str],
        prelude_ambiguity: float,
        force_loops:       Optional[int] = None,
        request:           str = "",
    ) -> tuple[HiddenState, Optional[CritiqueResult]]:
        use_real = bool(self.pool and self.pool.available and request)

        if (domain == "vague" and prelude_ambiguity >= self.cfg.extreme_ambiguity_exit
                and force_loops is None):
            h = HiddenState(embedding=context_e, prelude_ambiguity=prelude_ambiguity)
            return h, None

        h         = HiddenState(embedding=context_e, prelude_ambiguity=prelude_ambiguity)
        max_t     = force_loops if force_loops is not None else self.cfg.max_loop_iters
        remainder = 1.0
        act_threshold = self.cfg.act_threshold

        # Pre-loop: route all agents for neural layer processing
        all_domain_agents = DOMAIN_AFFINITY.get(domain, [])
        neural_out = None
        if self.neural and self.cfg.use_neural_layers:
            neural_out = self.neural.process_pre_loop(
                request, domain, prelude_ambiguity, all_domain_agents, self.cfg.act_threshold
            )
            act_threshold = neural_out.dynamic_threshold
            h.neural_context["pre"] = neural_out.__dict__

        neural_boosts = neural_out.agent_boosts if neural_out else {}

        for t in range(1, max_t + 1):
            loop_start = time.time()
            adapt  = self.adapter.adapt(t, h, self.cfg)
            mode   = adapt["mode"]
            inj_w  = adapt["injection_w"]

            routed, weights = self.router.route(
                domain, secondary_domains, adapt, h, self.cfg, neural_boosts
            )
            active    = SHARED_EXPERTS + routed
            conflicts = self.conflict.detect(active)

            tokens_this_loop = len(active) * (800 if self.cfg.use_hierarchical_teams else 500)
            if h.token_budget_used + tokens_this_loop > self.cfg.token_budget:
                break

            # ── Parallel agent execution ──────────────────────────────────────
            if use_real:
                async def _real(ag: str, w: float, idx: int) -> AgentContribution:
                    cw = self.conflict.resolve_weight(ag, conflicts, domain)
                    return await self.pool.call_expert_with_team(  # type: ignore
                        agent=ag, w=w, idx=idx, request=request,
                        domain=domain, mode=mode, h=h, loop_t=t,
                        inj_w=inj_w, cfg=self.cfg, conflict_w=cw,
                    )
                tasks = [_real(ag, wt, i) for i, (ag, wt) in enumerate(zip(routed, weights))]
                routed_contribs: List[AgentContribution] = list(await asyncio.gather(*tasks))
            else:
                async def _demo(ag: str, w: float, idx: int) -> AgentContribution:
                    await asyncio.sleep(0)
                    if h.is_circuit_open(ag):
                        h.record_circuit_failure(ag)
                        return AgentContribution(agent=ag,loop=t,mode=mode,domain=domain,
                            signal="[CIRCUIT OPEN]",confidence=0.0,flags=["circuit_open"],weight=0.0)
                    cw      = self.conflict.resolve_weight(ag, conflicts, domain)
                    fw      = w * cw
                    mc      = {"exploration":0.74,"refinement":0.84,"precision":0.91}[mode]
                    conf    = min(0.97, max(0.30, mc * (1 - idx * 0.03) * (1 + inj_w * 0.1)))
                    flags: List[str] = []
                    if h.prelude_ambiguity > 0.6: flags.append("needs_clarification")
                    if mode == "precision" and idx == 0: flags.append("high_impact")
                    if conf < 0.35: h.record_circuit_failure(ag)
                    return AgentContribution(agent=ag,loop=t,mode=mode,domain=domain,
                        signal=f"{ag}→{domain}[{mode},T={t}][DEMO]",confidence=conf,flags=flags,weight=fw)
                tasks = [_demo(ag, wt, i) for i, (ag, wt) in enumerate(zip(routed, weights))]
                routed_contribs = list(await asyncio.gather(*tasks))

            # ── ORION synthesis ───────────────────────────────────────────────
            if use_real:
                orion = await self.pool.call_orion(  # type: ignore
                    request=request, domain=domain, mode=mode, loop_t=t,
                    contribs=routed_contribs, conflicts=conflicts, cfg=self.cfg,
                )
            else:
                orion = AgentContribution(
                    agent="ORION", loop=t, mode=mode, domain=domain,
                    signal=f"ORION synthesis T={t} [DEMO v6]",
                    confidence=min(0.95, 0.70 + t * 0.02),
                    flags=["orchestrator"], weight=1.0,
                )

            # ── Attentional Gate: filter weak signals before ORION ────────────
            filtered_contribs, gate_results = self.attn_gate.filter(
                routed_contribs, request, domain
            )
            # Log gate decisions (keep full list for quality scoring)
            pruned_by_gate = [r.reason for r in gate_results if not r.passed]

            # ── Neural Efficiency: prune redundant agents ─────────────────────
            efficient_contribs, pruned_agents = self.efficiency.prune_contributions(
                filtered_contribs, domain
            )
            # Early consensus check — skip remaining loops if top agents agree
            if (self.efficiency.check_early_consensus(efficient_contribs)
                    and force_loops is None and t >= self.cfg.min_loops):
                efficient_contribs_final = efficient_contribs
            else:
                efficient_contribs_final = efficient_contribs

            # ── P-FIT Integration: parietal (analysis) + frontal (action) ─────
            pfit_out = self.pfit.integrate(efficient_contribs_final, domain, request)

            # ── Neural Complexity (Φ) + APDOF + Depth + Connectivity ─────────
            complexity_m = self.complexity.measure(efficient_contribs_final, h, domain)
            apdof_state  = self.apdof_eng.compute(
                efficient_contribs_final, h, domain,
                ambiguity=prelude_ambiguity, loop=t,
            )
            efficient_contribs_final = self.apdof_eng.adjust_routing(
                apdof_state, efficient_contribs_final
            )
            # NDI: route agents by processing depth
            depth_profile  = self.depth_engine.profile(domain, prelude_ambiguity, t)
            by_depth_layer = self.depth_engine.route_agents_by_layer(
                efficient_contribs_final, depth_profile
            )
            # Connectivity: map live agent network, optimise routing
            conn  = self.conn_map.map(efficient_contribs_final, h, domain)
            efficient_contribs_final = self.conn_map.optimise_routing(
                conn, efficient_contribs_final
            )

            # ── Post-ORION neural layers ──────────────────────────────────────
            neural_insights = {}
            if self.neural and self.cfg.use_neural_layers and neural_out:
                post = self.neural.process_post_orion(request, domain, routed_contribs, h, orion)
                neural_insights = {
                    "knowledge_gaps":    post.orion_knowledge_gaps,
                    "prediction_errors": post.prediction_errors,
                    "root_cause_ok":     not post.root_cause_missing,
                    "active_layers":     post.active_layers,
                    "pfit_score":        pfit_out.integration_score,
                    "pruned_agents":     pruned_agents,
                    "phi":               complexity_m.phi,
                    "complexity_score":  complexity_m.complexity_score,
                    "small_world_idx":   complexity_m.small_world_index,
                    "apdof_mode":        apdof_state.mode,
                    "apdof_active":      apdof_state.active_dof,
                    "apdof_entropy":     apdof_state.entropy,
                    "effective_n":       apdof_state.effective_n,
                    "depth_layers":      depth_profile.depth,
                    "depth_intensity":   depth_profile.intensity,
                    "network_density":   conn.network_density,
                    "hubs":              [a for a,_ in conn.hubs[:3]],
                    "rich_club":         conn.rich_club[:3],
                }

            # ── Working Memory: update with active forgetting ─────────────────
            h.knowledge = self.wm.update(h.knowledge, t, quality if 'quality' in dir() else 0.5)

            # ── Default Mode Network: spontaneous insights ────────────────────
            dmn_insights = self.dmn.generate(request, domain, orion.signal, h)
            dmn_context  = self.dmn.inject_into_orion_context(dmn_insights)
            if dmn_context and orion.signal:
                # Append DMN insights to ORION signal for next loop consideration
                orion = AgentContribution(
                    agent=orion.agent, loop=orion.loop, mode=orion.mode,
                    domain=orion.domain,
                    signal=orion.signal + dmn_context,
                    confidence=orion.confidence, flags=orion.flags + ["dmn_active"],
                    weight=orion.weight,
                )

            contribs = [orion] + routed_contribs
            quality  = self.scorer.score(efficient_contribs_final, conflicts)
            p_halt   = self.halting.compute(t, domain, h, self.cfg, act_threshold)
            arb_str  = orion.signal[:120] if use_real else self.mediator.arbitrate(conflicts, contribs, domain)

            loop_res = LoopResult(
                loop=t, mode=mode, active_agents=active,
                contributions=contribs, halt_prob=p_halt, cumulative=0.0,
                quality_score=quality, conflicts=conflicts, halted=False,
                backtracked=adapt["backtracking"], arbitration=arb_str,
                neural_insights=neural_insights,
            )

            h.update(loop_res, remainder, tokens_this_loop)
            remainder = h.remainder
            loop_res.cumulative = round(h.confidence, 4)
            loop_res.halted     = h.confidence >= act_threshold

            if time.time() - loop_start > self.cfg.loop_timeout_s:
                break
            if force_loops is None and t >= self.cfg.min_loops:
                if h.confidence >= act_threshold:
                    break

        # ── Constitutional critic (post all loops) ────────────────────────────
        final_critique: Optional[CritiqueResult] = None
        if use_real and self.cfg.use_constitutional and h.loop_history:
            last_orion = next(
                (c for c in reversed(h.loop_history[-1].contributions) if c.agent == "ORION"),
                None,
            )
            if last_orion and "synthesis_failed" not in last_orion.flags:
                updated_orion, critique = await run_critique_loop(
                    last_orion, request, domain,
                    self.pool.client, self.cfg, self.cfg.constitutional_rounds  # type: ignore
                )
                # Replace last ORION in loop history
                h.loop_history[-1].contributions = [
                    updated_orion if c.agent == "ORION" else c
                    for c in h.loop_history[-1].contributions
                ]
                h.knowledge["ORION"] = {"signal": updated_orion.signal[:200],
                                         "confidence": updated_orion.confidence,
                                         "weight": 1.0, "loop": h.loop_depth}
                final_critique = critique

        return h, final_critique

    def forward(self, *args, **kwargs) -> tuple[HiddenState, Optional[CritiqueResult]]:
        try:
            loop = asyncio.get_running_loop()
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, self.forward_async(*args, **kwargs))
                return future.result()
        except RuntimeError:
            return asyncio.run(self.forward_async(*args, **kwargs))
