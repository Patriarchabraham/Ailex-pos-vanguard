"""v4 — Recurrent Core with Beam Search + full agent pipeline"""
from __future__ import annotations
import asyncio
import copy
import math
import time
from typing import Optional

from .config  import MythosCognitiveConfig
from .types   import (
    AgentContribution, BeamState, HiddenState, LoopResult,
    abstraction_level, loop_phase,
)
from .llm_agents     import call_agent_llm, call_orion_synthesis
from .debate         import run_debate
from .meta_cognition import run_meta_cognition

# ── Agent roster ──────────────────────────────────────────────────────────────
SHARED_EXPERTS: list[str] = ["ORION"]
ROUTED_EXPERTS: list[str] = [
    "DEX", "QUINN", "ARIA", "UMA", "NOVA",
    "KAI", "RIVER", "ZARA", "DARA", "FELIX",
]

DOMAIN_AFFINITY: dict[str, list[str]] = {
    "code":          ["DEX", "QUINN", "ARIA", "FELIX"],
    "bug":           ["DEX", "QUINN", "ARIA"],
    "feature":       ["NOVA", "KAI", "DEX", "ARIA", "UMA", "QUINN"],
    "architecture":  ["ARIA", "KAI", "DEX", "NOVA", "FELIX"],
    "design":        ["UMA", "DEX", "QUINN", "NOVA"],
    "deploy":        ["FELIX", "QUINN", "DEX", "ARIA"],
    "data":          ["DARA", "DEX", "QUINN", "ARIA"],
    "strategy":      ["NOVA", "KAI", "ZARA", "RIVER"],
    "performance":   ["DEX", "FELIX", "ARIA", "QUINN"],
    "security":      ["ARIA", "FELIX", "QUINN", "DEX"],
    "testing":       ["QUINN", "DEX", "ARIA"],
    "refactor":      ["ARIA", "DEX", "QUINN", "KAI"],
    "documentation": ["ZARA", "NOVA", "RIVER"],
    "mobile":        ["UMA", "DEX", "QUINN", "FELIX"],
    "vague":         ["ARIA", "NOVA", "ZARA", "KAI", "DEX"],
}

CONFLICT_PAIRS: list[tuple[str, str, float]] = [
    ("DEX",  "ARIA",  0.60),
    ("NOVA", "KAI",   0.80),
    ("FELIX","QUINN", 0.65),
    ("UMA",  "DEX",   0.70),
    ("DARA", "DEX",   0.72),
]

CONFLICT_PREF: dict[tuple[str, str], dict[str, str]] = {
    ("DEX", "ARIA"):   {"architecture": "ARIA", "refactor": "ARIA",  "default": "DEX"},
    ("NOVA", "KAI"):   {"strategy": "KAI",      "feature":  "NOVA",  "default": "NOVA"},
    ("FELIX","QUINN"): {"deploy":   "FELIX",     "testing":  "QUINN", "default": "QUINN"},
    ("UMA",  "DEX"):   {"design":   "UMA",       "mobile":   "UMA",   "default": "DEX"},
    ("DARA", "DEX"):   {"data":     "DARA",                           "default": "DEX"},
}


def _detect_conflicts(active: list[str]) -> list[tuple[str, str]]:
    return [(a, b) for a, b, _ in CONFLICT_PAIRS if a in active and b in active]


def _resolve_weight(agent: str, conflicts: list[tuple[str, str]], domain: str) -> float:
    for a, b, penalty in CONFLICT_PAIRS:
        if (a, b) in conflicts or (b, a) in conflicts:
            if agent in (a, b):
                prefs    = CONFLICT_PREF.get((a, b), {})
                preferred = prefs.get(domain, prefs.get("default", a))
                return 1.0 if agent == preferred else penalty
    return 1.0


def _sigmoid(loop: int, midpoint: float, steepness: float) -> float:
    return 1.0 / (1.0 + math.exp(-steepness * (loop - midpoint)))


def _loop_quality(contribs: list[AgentContribution],
                  conflicts: list[tuple[str, str]]) -> float:
    if not contribs:
        return 0.0
    total_w = sum(c.weight for c in contribs)
    if total_w == 0:
        return 0.0
    w_conf = sum(c.confidence * c.weight for c in contribs) / total_w
    c_pen  = len(conflicts) * 0.06
    f_score = sum(
        0.04 if "high_impact" in c.flags else
        -0.03 if "needs_clarification" in c.flags else 0.0
        for c in contribs
    )
    return max(0.0, min(1.0, w_conf - c_pen + f_score))


async def _run_single_loop(
    request:     str,
    domain:      str,
    secondary:   list[str],
    h:           HiddenState,
    t:           int,
    max_t:       int,
    cfg:         MythosCognitiveConfig,
    episodic_ctx: str,
    causal_hints: list[str],
    world_ctx:   str,
) -> LoopResult:
    """Execute one recurrent loop: route agents, collect LLM contributions, debate, meta-check."""
    phase       = loop_phase(t, max_t)
    abstraction = abstraction_level(t, max_t)

    # ── Injection decay ─────────────────────────────────────────────────────
    inj_weight = math.exp(-cfg.injection_decay_rate * h.confidence)

    # ── Dynamic agent routing ────────────────────────────────────────────────
    candidates = list(DOMAIN_AFFINITY.get(domain, ROUTED_EXPERTS))
    # Add secondary domain agents
    for sec in secondary:
        for ag in DOMAIN_AFFINITY.get(sec, []):
            if ag not in candidates:
                candidates.append(ag)
    # Phase/regression-based k adjustment
    if h.quality_regressing and t > 1:
        k_adj = 2   # explore more when regressing
    elif phase == "exploration":
        k_adj = 1
    elif phase == "refinement":
        k_adj = 0
    else:
        k_adj = -1
    k = max(1, min(cfg.n_experts_per_tok + k_adj, len(candidates)))
    # Demote circuit-open and last-loop low-confidence agents
    if h.loop_history:
        last_low = {c.agent for c in h.loop_history[-1].contributions if c.confidence < 0.4}
        candidates = [a for a in candidates if a not in last_low] + \
                     [a for a in candidates if a in last_low]
    routed  = [a for a in candidates[:k] if not h.is_circuit_open(a)]
    active  = SHARED_EXPERTS + routed
    conflicts = _detect_conflicts(active)

    # ── Working memory + workspace context ──────────────────────────────────
    wm_ctx   = h.working_memory.to_context_str()
    ws_ctx   = h.workspace.to_context_str()
    combined_ctx = f"{wm_ctx} | EPISODIC: {episodic_ctx}"
    if causal_hints:
        combined_ctx += f" | CAUSAL HINTS: {', '.join(causal_hints)}"
    if world_ctx:
        combined_ctx += f" | PROJECT: {world_ctx}"

    # ── Async LLM calls for all routed agents ────────────────────────────────
    async def get_contrib(agent: str, idx: int) -> AgentContribution:
        if h.is_circuit_open(agent):
            h.record_failure(agent)
            return AgentContribution(
                agent=agent, loop=t, phase=phase, abstraction=abstraction,
                domain=domain, reasoning="[CIRCUIT OPEN — skipped]",
                confidence=0.0, key_insight="", risks=[], flags=["circuit_open"],
                weight=0.0,
            )
        # Compute weight
        base_w = 1.0 / (idx + 1)
        total_base = sum(1.0 / (i + 1) for i in range(k))
        base_w /= total_base
        cw = _resolve_weight(agent, conflicts, domain)
        final_w = base_w * cw

        approach, risk, insight, conf, tokens, llm_gen = await call_agent_llm(
            agent=agent, request=request, domain=domain,
            phase=phase, abstraction=abstraction,
            working_memory_ctx=combined_ctx,
            workspace_ctx=ws_ctx,
            loop=t, cfg=cfg,
        )
        # Flags
        flags: list[str] = []
        if h.prelude_ambiguity > 0.6:
            flags.append("needs_clarification")
        if any(agent in (a, b) for a, b in conflicts):
            flags.append("conflict_risk")
        if phase == "precision" and idx == 0:
            flags.append("high_impact")

        if conf < 0.35:
            h.record_failure(agent)

        reasoning = f"[{abstraction.upper()}] {approach}"
        if risk:
            reasoning += f" | RISK: {risk}"

        return AgentContribution(
            agent=agent, loop=t, phase=phase, abstraction=abstraction,
            domain=domain, reasoning=reasoning,
            confidence=conf, key_insight=insight,
            risks=[risk] if risk else [],
            flags=flags, weight=final_w,
            tokens_used=tokens, llm_generated=llm_gen,
        )

    # ORION always runs
    orion_conf = min(0.95, 0.70 + t * 0.02)
    orion_contrib = AgentContribution(
        agent="ORION", loop=t, phase=phase, abstraction=abstraction,
        domain=domain,
        reasoning=f"[{abstraction.upper()}] ORION meta-orchestration loop {t}",
        confidence=orion_conf, key_insight=f"Orchestrating {len(routed)} agents at {abstraction}",
        risks=[], flags=["orchestrator"], weight=1.0, llm_generated=False,
    )

    # Run routed agents in parallel
    routed_contribs = await asyncio.gather(*[get_contrib(ag, i) for i, ag in enumerate(routed)])
    contribs = [orion_contrib] + list(routed_contribs)

    # ── Debate conflicting agents ────────────────────────────────────────────
    debate_result = None
    if conflicts and phase in ("exploration", "refinement"):
        a, b = conflicts[0]
        contrib_a = next((c for c in contribs if c.agent == a), None)
        contrib_b = next((c for c in contribs if c.agent == b), None)
        if contrib_a and contrib_b and abs(contrib_a.confidence - contrib_b.confidence) < cfg.debate_min_confidence_gap + 0.1:
            debate_result = await run_debate(
                agent_a=a, agent_b=b,
                contrib_a=contrib_a, contrib_b=contrib_b,
                request=request, domain=domain,
                round_n=t, cfg=cfg,
            )

    # ── ORION synthesis → Global Workspace update ───────────────────────────
    synth, consensus, question, orion_conf2, orion_tokens, orion_llm = \
        await call_orion_synthesis(
            request=request, domain=domain,
            contributions=contribs,
            debates=[debate_result] if debate_result else [],
            working_memory_ctx=combined_ctx,
            loop=t, cfg=cfg,
        )
    h.workspace.update(
        understanding=synth,
        consensus=[consensus] if consensus else [],
        questions=[question] if question else [],
        loop=t,
    )
    orion_contrib.key_insight = synth[:120] if synth else orion_contrib.key_insight
    orion_contrib.confidence  = orion_conf2
    orion_contrib.tokens_used = orion_tokens

    # ── Meta-cognition (every N loops) ──────────────────────────────────────
    meta_report = None
    if t % cfg.meta_cognition_every_n == 0:
        meta_report = await run_meta_cognition(h, request, domain, t, cfg)

    # ── Quality score ────────────────────────────────────────────────────────
    quality = _loop_quality(contribs, conflicts)

    # ── ACT halt probability ─────────────────────────────────────────────────
    midpoint, steepness = cfg.domain_curves.get(domain, (5.0, 1.0))
    base_halt = _sigmoid(t, midpoint, steepness)
    knowledge_bonus = (sum(item.content.get("confidence", 0.0) for item in h.working_memory.items
                          if isinstance(item.content.get("confidence"), (int, float)))
                       / max(h.working_memory.size, 1)) * 0.12 if h.working_memory.items else 0.0
    p_halt = min(0.92, base_halt + knowledge_bonus + h.avg_quality * 0.08)

    # Build result (cumulative + halted set after h.update)
    result = LoopResult(
        loop=t, phase=phase, abstraction=abstraction,
        active_agents=active, contributions=contribs,
        halt_prob=p_halt, cumulative=0.0,
        quality_score=quality, conflicts=conflicts,
        halted=False,
        backtracked=h.quality_regressing and t > 1,
        debate=debate_result,
        meta=meta_report,
        workspace_state=h.workspace.to_context_str(),
    )
    return result


class RecurrentCore:
    def __init__(self, cfg: MythosCognitiveConfig):
        self.cfg = cfg

    async def forward_beam(
        self,
        request:          str,
        domain:           str,
        secondary:        list[str],
        context_embedding: dict,
        prelude_ambiguity: float,
        episodic_ctx:     str,
        causal_hints_list: list[str],
        world_ctx:        str,
        force_loops:      Optional[int] = None,
    ) -> list[BeamState]:
        """
        Beam search: K=cfg.beam_width reasoning trajectories.
        Beams are pruned after beam_prune_after loops.
        Beams collapse to 1 at beam_collapse_at_mode phase.
        """
        # Early exit: domain is vague AND extreme ambiguity
        if domain == "vague" and prelude_ambiguity >= self.cfg.extreme_ambiguity_exit and force_loops is None:
            h = HiddenState(embedding=context_embedding, prelude_ambiguity=prelude_ambiguity, domain=domain)
            return [BeamState(beam_id=0, h=h, score=0.0, active=False)]

        max_t  = force_loops if force_loops is not None else self.cfg.max_loop_iters
        min_t  = self.cfg.min_loops

        # Initialise beams
        beams: list[BeamState] = []
        for k in range(self.cfg.beam_width):
            h = HiddenState(
                embedding=context_embedding,
                prelude_ambiguity=prelude_ambiguity,
                domain=domain,
            )
            beams.append(BeamState(beam_id=k, h=h, score=0.5))

        for t in range(1, max_t + 1):
            active_beams = [b for b in beams if b.active]
            if not active_beams:
                break

            # Determine if we should collapse beams
            current_phase = loop_phase(t, max_t)
            if current_phase == self.cfg.beam_collapse_at_mode and len(active_beams) > 1:
                # Keep only the best beam
                best = max(active_beams, key=lambda b: b.score)
                for b in active_beams:
                    if b.beam_id != best.beam_id:
                        b.active = False
                active_beams = [best]

            # Run one loop per active beam (in parallel)
            async def run_beam_loop(beam: BeamState) -> tuple[BeamState, LoopResult]:
                result = await _run_single_loop(
                    request=request, domain=domain, secondary=secondary,
                    h=beam.h, t=t, max_t=max_t, cfg=self.cfg,
                    episodic_ctx=episodic_ctx,
                    causal_hints=causal_hints_list,
                    world_ctx=world_ctx,
                )
                return beam, result

            beam_results = await asyncio.gather(*[run_beam_loop(b) for b in active_beams])

            for beam, result in beam_results:
                # Update hidden state
                beam.h.update(result, beam.h.remainder,
                              tokens=sum(c.tokens_used for c in result.contributions))
                # Fix cumulative + halted timing
                result.cumulative = round(beam.h.confidence, 4)
                result.halted     = beam.h.confidence >= self.cfg.act_threshold
                # Update beam score
                beam.update_score(result.quality_score, t)
                # Handle meta-cognition recommendations
                if result.meta:
                    if result.meta.recommendation == "halt":
                        beam.h.confidence = self.cfg.act_threshold  # force halt
                    elif result.meta.recommendation == "reframe":
                        pass  # router will naturally shift in next loop

            # Prune worst beam after beam_prune_after loops
            if t == self.cfg.beam_prune_after and len([b for b in beams if b.active]) > 1:
                active_sorted = sorted([b for b in beams if b.active], key=lambda b: b.score, reverse=True)
                # Deactivate bottom beam
                active_sorted[-1].active = False

            # Check halt on all active beams
            if force_loops is None and t >= min_t:
                all_halted = all(b.h.confidence >= self.cfg.act_threshold for b in active_beams)
                if all_halted:
                    break

        return beams

    def forward(self, *args, **kwargs) -> list[BeamState]:
        """Sync wrapper."""
        try:
            return asyncio.run(self.forward_beam(*args, **kwargs))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            try:
                return loop.run_until_complete(self.forward_beam(*args, **kwargs))
            finally:
                loop.close()
