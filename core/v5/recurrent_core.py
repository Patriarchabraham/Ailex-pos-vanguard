"""v5 — Recurrent Core: beam diversity (FIX-1) + streaming (FIX-11) + tools (FIX-14)"""
from __future__ import annotations
import asyncio
import math
import time
from typing import Optional, AsyncGenerator

from .config         import MythosCognitiveConfig
from .types          import (AgentContribution, BeamState, BeamStrategy,
                              HiddenState, LoopResult, StreamEvent,
                              abstraction_level, loop_phase)
from .llm_agents     import call_agent_llm, call_orion_synthesis
from .debate         import run_debate
from .meta_cognition import run_meta_cognition
from .tools          import ToolExecutor

SHARED = ["ORION"]
ROUTED = ["DEX","QUINN","ARIA","UMA","NOVA","KAI","RIVER","ZARA","DARA","FELIX"]

AFFINITY: dict[str, list[str]] = {
    "code":          ["DEX","QUINN","ARIA","FELIX"],
    "bug":           ["DEX","QUINN","ARIA"],
    "feature":       ["NOVA","KAI","DEX","ARIA","UMA","QUINN"],
    "architecture":  ["ARIA","KAI","DEX","NOVA","FELIX"],
    "design":        ["UMA","DEX","QUINN","NOVA"],
    "deploy":        ["FELIX","QUINN","DEX","ARIA"],
    "data":          ["DARA","DEX","QUINN","ARIA"],
    "strategy":      ["NOVA","KAI","ZARA","RIVER"],
    "performance":   ["DEX","FELIX","ARIA","QUINN"],
    "security":      ["ARIA","FELIX","QUINN","DEX"],
    "testing":       ["QUINN","DEX","ARIA"],
    "refactor":      ["ARIA","DEX","QUINN","KAI"],
    "documentation": ["ZARA","NOVA","RIVER"],
    "mobile":        ["UMA","DEX","QUINN","FELIX"],
    "vague":         ["ARIA","NOVA","ZARA","KAI","DEX"],
}

# Adversarial agents — intentionally include conflict-prone combinations
ADVERSARIAL: dict[str, list[str]] = {
    "bug":           ["ARIA","DEX","FELIX"],    # ARIA vs DEX in conflict
    "feature":       ["NOVA","KAI","UMA","DEX"],# NOVA vs KAI, UMA vs DEX
    "architecture":  ["DEX","ARIA","DARA"],     # multiple tensions
    "deploy":        ["FELIX","QUINN","ARIA"],   # FELIX vs QUINN
    "default":       ["ARIA","DEX","NOVA","KAI"],
}

CONFLICTS: list[tuple[str,str,float]] = [
    ("DEX","ARIA",0.60),("NOVA","KAI",0.80),("FELIX","QUINN",0.65),
    ("UMA","DEX",0.70),("DARA","DEX",0.72),
]
CONFLICT_PREF: dict[tuple[str,str],dict[str,str]] = {
    ("DEX","ARIA"):   {"architecture":"ARIA","refactor":"ARIA","default":"DEX"},
    ("NOVA","KAI"):   {"strategy":"KAI","feature":"NOVA","default":"NOVA"},
    ("FELIX","QUINN"):{"deploy":"FELIX","testing":"QUINN","default":"QUINN"},
    ("UMA","DEX"):    {"design":"UMA","mobile":"UMA","default":"DEX"},
    ("DARA","DEX"):   {"data":"DARA","default":"DEX"},
}


def _conflicts(active: list[str]) -> list[tuple[str,str]]:
    return [(a,b) for a,b,_ in CONFLICTS if a in active and b in active]


def _resolve_w(agent: str, conflicts: list[tuple[str,str]], domain: str) -> float:
    for a,b,pen in CONFLICTS:
        if (a,b) in conflicts or (b,a) in conflicts:
            if agent in (a,b):
                prefs = CONFLICT_PREF.get((a,b),{})
                return 1.0 if agent == prefs.get(domain, prefs.get("default",a)) else pen
    return 1.0


def _sigmoid(loop: int, mid: float, steep: float) -> float:
    return 1.0 / (1.0 + math.exp(-steep * (loop - mid)))


def _quality(contribs: list[AgentContribution], confs: list[tuple[str,str]]) -> float:
    if not contribs: return 0.0
    tw = sum(c.weight for c in contribs)
    if tw == 0: return 0.0
    # FIX-9: weight by insight_quality too
    wc = sum(c.confidence * c.weight * (0.7 + 0.3 * c.insight_quality) for c in contribs) / tw
    return max(0.0, min(1.0, wc - len(confs) * 0.06))


# FIX-1: beam routing strategies
def _route_agents(strategy: BeamStrategy, domain: str, secondary: list[str],
                  k: int, h: HiddenState) -> list[str]:
    if strategy == "primary":
        candidates = list(AFFINITY.get(domain, ROUTED))
    elif strategy == "secondary":
        candidates = []
        for d in secondary + [domain]:
            for ag in AFFINITY.get(d, []):
                if ag not in candidates: candidates.append(ag)
        if not candidates: candidates = list(AFFINITY.get(domain, ROUTED))
    else:  # adversarial
        candidates = list(ADVERSARIAL.get(domain, ADVERSARIAL["default"]))

    # Demote circuit-open + last-loop low-confidence
    if h.loop_history:
        low = {c.agent for c in h.loop_history[-1].contributions if c.confidence < 0.4}
        candidates = [a for a in candidates if not h.is_circuit_open(a) and a not in low] \
                   + [a for a in candidates if a in low and not h.is_circuit_open(a)]
    return candidates[:k]


async def _single_loop(
    request:      str,
    domain:       str,
    secondary:    list[str],
    h:            HiddenState,
    t:            int,
    max_t:        int,
    cfg:          MythosCognitiveConfig,
    episodic_ctx: str,
    causal_hints: list[str],
    world_ctx:    str,
    tools:        ToolExecutor,
    event_queue:  Optional[asyncio.Queue] = None,
) -> LoopResult:
    phase       = loop_phase(t, max_t)
    abstraction = abstraction_level(t, max_t)
    inj_w       = math.exp(-cfg.injection_decay_rate * h.confidence)

    # k adjustment
    k_adj = (2 if h.quality_regressing and t > 1 else
             1 if phase == "exploration" else
             0 if phase == "refinement" else -1)
    k = max(1, min(cfg.n_experts_per_tok + k_adj, len(ROUTED)))

    routed   = _route_agents(h.beam_strategy, domain, secondary, k, h)
    active   = SHARED + routed
    confs    = _conflicts(active)

    # FIX-16: inform working memory about current agents
    h.working_memory.set_current_agents(active)

    # FIX-14: tool context for relevant agents
    tool_ctx = ""
    if cfg.allow_file_read and t <= 2:
        rel_files = tools.read_relevant_files(domain, request)
        if rel_files:
            tool_ctx = "\n".join(f"[{p}] {c[:150]}" for p,c in rel_files[:2])

    wm_ctx   = h.working_memory.to_context_str()
    ws_ctx   = h.workspace.to_context_str()
    ctx_full = f"{wm_ctx} | EPISODIC:{episodic_ctx} | CAUSAL:{','.join(causal_hints)}"
    if world_ctx:   ctx_full += f" | PROJECT:{world_ctx[:80]}"

    # Parallel agent calls
    async def get_contrib(agent: str, idx: int) -> AgentContribution:
        if h.is_circuit_open(agent):
            h.record_failure(agent)
            return AgentContribution(agent=agent, loop=t, phase=phase,
                                     abstraction=abstraction, domain=domain,
                                     reasoning="[CIRCUIT OPEN]", confidence=0.0,
                                     key_insight="", flags=["circuit_open"], weight=0.0)
        bw  = (1.0/(idx+1)) / sum(1.0/(i+1) for i in range(k))
        cw  = _resolve_w(agent, confs, domain)
        fw  = bw * cw
        approach, risk, insight, conf, tokens, llm = await call_agent_llm(
            agent=agent, request=request, domain=domain,
            phase=phase, abstraction=abstraction,
            wm_ctx=ctx_full, ws_ctx=ws_ctx, tool_ctx=tool_ctx,
            loop=t, cfg=cfg,
        )
        if conf < 0.35: h.record_failure(agent)
        flags: list[str] = []
        if h.prelude_ambiguity > 0.6: flags.append("needs_clarification")
        if any(agent in (a,b) for a,b in confs): flags.append("conflict_risk")
        if phase == "precision" and idx == 0: flags.append("high_impact")
        tool_outs = [tool_ctx[:100]] if tool_ctx and agent in ("DEX","ARIA") else []
        return AgentContribution(
            agent=agent, loop=t, phase=phase, abstraction=abstraction,
            domain=domain, reasoning=f"[{abstraction.upper()}] {approach}",
            confidence=conf, key_insight=insight,
            risks=[risk] if risk else [], flags=flags, weight=fw,
            tokens_used=tokens, llm_generated=llm, tool_outputs=tool_outs,
        )

    # ORION baseline
    orion = AgentContribution(
        agent="ORION", loop=t, phase=phase, abstraction=abstraction, domain=domain,
        reasoning=f"[{abstraction.upper()}] ORION orchestration loop {t}",
        confidence=min(0.95, 0.70 + t*0.02),
        key_insight=f"Orchestrating {len(routed)} agents at {abstraction} level",
        flags=["orchestrator"], weight=1.0,
    )

    routed_contribs = await asyncio.gather(*[get_contrib(ag,i) for i,ag in enumerate(routed)])
    contribs = [orion] + list(routed_contribs)

    # Stream contribution events (FIX-11)
    if event_queue:
        for c in contribs:
            await event_queue.put(StreamEvent(
                type="loop_contribution", loop=t, agent=c.agent,
                data={"insight": c.key_insight, "confidence": c.confidence},
            ))

    # Debate
    debate = None
    if confs and phase in ("exploration","refinement"):
        a_name, b_name = confs[0]
        ca = next((c for c in contribs if c.agent == a_name), None)
        cb = next((c for c in contribs if c.agent == b_name), None)
        if ca and cb:
            debate = await run_debate(a_name, b_name, ca, cb, request, domain, t, cfg)
            if event_queue:
                await event_queue.put(StreamEvent(
                    type="debate", loop=t,
                    data={"resolution": debate.resolution},
                ))

    # ORION synthesis
    synth, consensus, question, oconf, otok, ollm = await call_orion_synthesis(
        request=request, domain=domain, contribs=contribs,
        debates=[debate] if debate else [], wm_ctx=ctx_full, loop=t, cfg=cfg,
    )
    h.workspace.update(synth, [consensus] if consensus else [], [question] if question else [], t)
    orion.key_insight  = synth[:120]
    orion.confidence   = oconf
    orion.tokens_used  = otok

    if event_queue:
        await event_queue.put(StreamEvent(
            type="workspace", loop=t,
            data={"understanding": synth[:80]},
        ))

    # Meta-cognition
    meta = None
    if t % cfg.meta_every_n == 0:
        meta = await run_meta_cognition(h, request, domain, t, cfg)
        if event_queue and meta:
            await event_queue.put(StreamEvent(
                type="meta", loop=t,
                data={"recommendation": meta.recommendation, "circular": meta.circular},
            ))

    quality = _quality(contribs, confs)
    mid, steep = cfg.domain_curves.get(domain, (5.0,1.0))
    p_halt = min(0.92, _sigmoid(t, mid, steep)
                + (sum(i.content.get("confidence",0) for i in h.working_memory.items)
                   / max(h.working_memory.size,1)) * 0.12
                + h.avg_quality * 0.08)

    result = LoopResult(
        loop=t, phase=phase, abstraction=abstraction,
        active_agents=active, contributions=contribs,
        halt_prob=p_halt, cumulative=0.0,
        quality_score=quality, conflicts=confs, halted=False,
        beam_strategy=h.beam_strategy,
        backtracked=(h.quality_regressing and t > 1),
        debate=debate, meta=meta,
        workspace_snap=h.workspace.to_context_str(),
    )
    return result


class RecurrentCore:
    def __init__(self, cfg: MythosCognitiveConfig, tools: ToolExecutor):
        self.cfg   = cfg
        self.tools = tools

    async def forward_stream(
        self,
        request:       str,
        domain:        str,
        secondary:     list[str],
        context_e:     dict,
        ambiguity:     float,
        episodic_ctx:  str,
        causal_hints:  list[str],
        world_ctx:     str,
        force_loops:   Optional[int] = None,
    ) -> AsyncGenerator[StreamEvent, None]:
        """FIX-11: streaming async generator."""
        queue: asyncio.Queue = asyncio.Queue()

        async def _run():
            try:
                beams = await self._run_beams(
                    request, domain, secondary, context_e, ambiguity,
                    episodic_ctx, causal_hints, world_ctx, force_loops, queue
                )
                await queue.put(StreamEvent(type="beams_complete", data=beams))
            except Exception as e:
                await queue.put(StreamEvent(type="error", data=str(e)))
            finally:
                await queue.put(StreamEvent(type="done", data=None))

        task = asyncio.ensure_future(_run())
        while True:
            event = await queue.get()
            if event.type == "done":
                break
            yield event
        await task

    async def _run_beams(
        self,
        request: str, domain: str, secondary: list[str],
        context_e: dict, ambiguity: float,
        episodic_ctx: str, causal_hints: list[str], world_ctx: str,
        force_loops: Optional[int], queue: Optional[asyncio.Queue],
    ) -> list[BeamState]:
        # FIX-30: early exit
        if domain == "vague" and ambiguity >= self.cfg.extreme_ambiguity_exit and not force_loops:
            h = HiddenState(embedding=context_e, prelude_ambiguity=ambiguity, domain=domain)
            return [BeamState(beam_id=0, strategy="primary", h=h, score=0.0, active=False)]

        max_t = force_loops if force_loops is not None else self.cfg.max_loop_iters
        # FIX-1: create diverse beams
        strategies: list[BeamStrategy] = ["primary","secondary","adversarial"]
        beams = [
            BeamState(
                beam_id=i, strategy=strategies[i % len(strategies)],
                h=HiddenState(embedding=context_e, prelude_ambiguity=ambiguity,
                              domain=domain, beam_strategy=strategies[i % len(strategies)]),
            )
            for i in range(min(self.cfg.beam_width, 3))
        ]

        for t in range(1, max_t + 1):
            active = [b for b in beams if b.active]
            if not active: break

            # Collapse to best beam at refinement phase
            if loop_phase(t, max_t) == self.cfg.beam_collapse_at_phase and len(active) > 1:
                best = max(active, key=lambda b: b.score)
                for b in active:
                    if b.beam_id != best.beam_id:
                        b.active = False
                active = [best]

            if queue:
                await queue.put(StreamEvent(type="loop_start", loop=t,
                                            data={"beams": len(active)}))

            async def run_beam(beam: BeamState):
                result = await _single_loop(
                    request, domain, secondary, beam.h, t, max_t, self.cfg,
                    episodic_ctx, causal_hints, world_ctx, self.tools,
                    queue if beam.beam_id == 0 else None,  # only stream from beam 0
                )
                return beam, result

            beam_results = await asyncio.gather(*[run_beam(b) for b in active])

            for beam, result in beam_results:
                beam.h.update(result, beam.h.remainder,
                              tokens=sum(c.tokens_used for c in result.contributions))
                result.cumulative = round(beam.h.confidence, 4)
                result.halted     = beam.h.confidence >= self.cfg.act_threshold
                beam.update_score(result.quality_score, t)
                if result.meta:
                    if result.meta.recommendation == "halt":
                        beam.h.confidence = self.cfg.act_threshold

            # Prune worst beam
            if t == self.cfg.beam_prune_after:
                actv = [b for b in beams if b.active]
                if len(actv) > 1:
                    worst = min(actv, key=lambda b: b.score)
                    worst.active = False

            if queue:
                best_now = max((b for b in beams if b.active), key=lambda b: b.score)
                await queue.put(StreamEvent(type="loop_end", loop=t, data={
                    "confidence": round(best_now.h.confidence, 3),
                    "quality": round(best_now.h.avg_quality, 3),
                    "active_beams": sum(1 for b in beams if b.active),
                }))

            if not force_loops and t >= self.cfg.min_loops:
                if all(b.h.confidence >= self.cfg.act_threshold for b in beams if b.active):
                    break

        return beams

    def forward(self, *args, **kwargs) -> list[BeamState]:
        try:
            return asyncio.run(self._run_beams(*args, **kwargs, queue=None))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            try:   return loop.run_until_complete(self._run_beams(*args, **kwargs, queue=None))
            finally: loop.close()
