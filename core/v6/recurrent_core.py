"""
v6 — Recurrent Core with beam diversity + hierarchical teams

Loop structure per iteration T:
  1. Route 3-5 lead agents (primary/secondary/adversarial beams)
  2. Each lead runs a 2-specialist team in parallel  → asyncio.gather over all teams
  3. ORION synthesizes all team outputs with extended thinking
  4. After final loop: Constitutional Critic (CHAOS) validates synthesis
  5. ACT halt decision

Depth = (N agents × 2 specialists × extended thinking) > 200x vs v5
Speed = All teams parallel + specialists parallel within each team
"""
from __future__ import annotations

import asyncio
import math
import time
from dataclasses import dataclass, field
from typing import Optional, Any

from .config              import V6Config
from .hierarchical_teams  import run_all_teams, TeamResult, _parse_confidence
from .constitutional_critic import run_critique, CritiqueResult

# ── Domain routing ────────────────────────────────────────────────────────────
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

CONFLICTS: list[tuple[str, str, float]] = [
    ("DEX","ARIA",0.60),("NOVA","KAI",0.80),("FELIX","QUINN",0.65),
    ("UMA","DEX",0.70),("DARA","DEX",0.72),
]

_ORION_SYNTH_SYSTEM = (
    "You are ORION, master synthesizer of the AILEX cognitive system.\n"
    "You receive hierarchical team outputs (each team = lead + 2 specialists) and synthesize "
    "them into one clear, actionable recommendation.\n"
    "Resolve conflicts between teams explicitly. Bias toward:\n"
    "- quality/rigour for: architecture, security, data\n"
    "- pragmatism/speed for: bug, deploy, mobile\n\n"
    "Format:\n"
    "SYNTHESIS: [unified recommendation — 2-3 sentences]\n"
    "DECISION: [the concrete action]\n"
    "CONFLICTS_RESOLVED: [how you resolved any agent tensions]\n"
    "RISKS: [top 1-2 risks]\n"
    "NEXT_STEPS: [1-3 concrete actions]\n"
    "CONFIDENCE: [0.00-1.00]\n"
    "Max 500 words."
)


@dataclass
class LoopState:
    loop:          int
    mode:          str
    agents:        list[str]
    team_results:  list[TeamResult]
    orion_output:  str
    confidence:    float
    quality:       float
    halted:        bool = False


@dataclass
class V6HiddenState:
    domain:      str
    request:     str
    loops:       list[LoopState] = field(default_factory=list)
    confidence:  float = 0.0
    remainder:   float = 1.0
    critique:    Optional[CritiqueResult] = None
    used_api:    bool  = False
    dmn_triggered: bool = False

    @property
    def avg_quality(self) -> float:
        if not self.loops:
            return 0.0
        return sum(l.quality for l in self.loops) / len(self.loops)

    @property
    def loop_depth(self) -> int:
        return len(self.loops)

    @property
    def quality_regressing(self) -> bool:
        if len(self.loops) < 2:
            return False
        return self.loops[-1].quality < self.loops[-2].quality - 0.05


def _route(domain: str, secondary: list[str], k: int, loop: int, max_t: int) -> list[str]:
    """Route k agents with progressive beam strategy."""
    progress = loop / max(max_t, 1)
    if progress < 0.33:
        # Exploration: primary domain agents
        pool = list(AFFINITY.get(domain, ["DEX","QUINN","ARIA"]))
    elif progress < 0.67:
        # Refinement: primary + secondary domain agents
        pool = list(AFFINITY.get(domain, []))
        for d in secondary:
            for a in AFFINITY.get(d, []):
                if a not in pool:
                    pool.append(a)
    else:
        # Precision: adversarial mix (conflict-prone pairs)
        pool = list(AFFINITY.get(domain, []))
        # Add a conflicting agent intentionally
        conflict_agents = [a for a, b, _ in CONFLICTS if b in pool]
        for ca in conflict_agents:
            if ca not in pool:
                pool.append(ca)

    return pool[:k]


def _halt_prob(loop: int, domain: str, h: V6HiddenState, cfg: V6Config) -> float:
    mid, steep = cfg.domain_curves.get(domain, (5.0, 1.0))
    base = 1.0 / (1.0 + math.exp(-steep * (loop - mid)))
    knowledge_bonus = min(0.10, h.avg_quality * 0.12) if h.loops else 0.0
    return min(0.92, base + knowledge_bonus)


def _quality_score(teams: list[TeamResult]) -> float:
    if not teams:
        return 0.0
    confs = [t.confidence for t in teams]
    return sum(confs) / len(confs)


async def _call_orion(
    client:   Any,
    model:    str,
    request:  str,
    domain:   str,
    teams:    list[TeamResult],
    loop_t:   int,
    budget:   int,
    timeout:  float,
) -> str:
    """ORION synthesizes all team outputs with extended thinking."""
    team_summaries = "\n\n".join(
        f"## {t.lead} team (conf={t.confidence:.2f}):\n{t.synthesis[:600]}"
        for t in teams
    )
    # Surface team tensions
    active = [t.lead for t in teams]
    tensions = [(a, b) for a, b, _ in CONFLICTS if a in active and b in active]
    tension_str = (
        f"\nTensions to resolve: {[f'{a}↔{b}' for a, b in tensions]}"
        if tensions else ""
    )

    user_msg = (
        f"Request: {request}\nDomain: {domain} | Loop: {loop_t}\n\n"
        f"Team outputs:\n{team_summaries}{tension_str}\n\n"
        f"Synthesize into one unified recommendation."
    )

    if not client:
        return (
            f"SYNTHESIS: Teams converged on {domain} approach for '{request[:60]}'. "
            f"DECISION: Follow lead team recommendation. "
            f"CONFLICTS_RESOLVED: N/A (demo). "
            f"RISKS: Validate with real API. "
            f"NEXT_STEPS: Implement, test, deploy. "
            f"CONFIDENCE: 0.74"
        )

    system = [{"type": "text", "text": _ORION_SYNTH_SYSTEM, "cache_control": {"type": "ephemeral"}}]
    kwargs: dict[str, Any] = {
        "model":       model,
        "max_tokens":  budget + 1024,
        "system":      system,
        "messages":    [{"role": "user", "content": user_msg}],
        "thinking":    {"type": "enabled", "budget_tokens": budget},
        "temperature": 1,
    }
    try:
        resp = await asyncio.wait_for(client.messages.create(**kwargs), timeout=timeout * 1.5)
        return " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    except Exception as e:
        return f"SYNTHESIS: ORION error. DECISION: fallback. CONFIDENCE: 0.50 [{e}]"


class RecurrentCoreV6:
    def __init__(self, cfg: V6Config, client: Optional[Any] = None, model: str = "claude-opus-4-7"):
        self.cfg    = cfg
        self.client = client
        self.model  = model

    async def run(
        self,
        request:        str,
        domain:         str,
        secondary:      list[str],
        ambiguity:      float,
        force_loops:    Optional[int] = None,
        grounding:      str = "",
        neural_context: str = "",
        layers:         Any = None,
    ) -> V6HiddenState:
        h             = V6HiddenState(domain=domain, request=request, used_api=bool(self.client))
        h.dmn_triggered = False
        max_t     = force_loops or self.cfg.max_loops
        remainder = 1.0
        budget    = self.cfg.thinking_budget.get(domain, 5000)

        # Early exit for extreme vague
        if domain == "vague" and ambiguity >= 0.95 and not force_loops:
            return h

        for t in range(1, max_t + 1):
            t_start = time.time()
            mode    = "exploration" if t / max_t < 0.33 else "refinement" if t / max_t < 0.67 else "precision"

            # L12 DMN: if stuck, switch to alternative routing
            active_domain   = domain
            active_secondary = secondary
            if layers and hasattr(layers, "l12_dmn"):
                dmn = layers.l12_dmn.incubate(domain, h.confidence, h.loop_depth)
                if dmn.triggered:
                    h.dmn_triggered = True
                    # Override agents with DMN alternatives
                    agents = dmn.alternative_agents[:self.cfg.n_experts]
                else:
                    agents = _route(active_domain, active_secondary, self.cfg.n_experts, t, max_t)
                    # L13 Dopamine: re-rank by learned weights
                    if hasattr(layers, "l13_dopamine"):
                        agents = layers.l13_dopamine.rank_agents(domain, agents)
                        agents = agents[:self.cfg.n_experts]
            else:
                agents = _route(active_domain, active_secondary, self.cfg.n_experts, t, max_t)

            # Build context from previous loops + neural enrichment
            ctx_parts = [f"Domain: {domain}", f"Loop: {t}/{max_t}", f"Mode: {mode}"]
            if h.loops:
                last = h.loops[-1]
                ctx_parts.append(f"Previous ORION: {last.orion_output[:200]}")
            if neural_context:
                ctx_parts.append(neural_context[:300])
            context = " | ".join(ctx_parts)

            # Prepend grounding to context for agents
            grounded_request = request
            if grounding and t == 1:
                grounded_request = f"{grounding}\n\nREQUEST: {request}"

            # Run ALL teams in parallel (each team = lead + 2 specialists)
            teams = await run_all_teams(
                agents=agents,
                request=grounded_request,
                domain=domain,
                context=context,
                client=self.client,
                model=self.model,
                thinking_budget=budget,
                timeout_s=self.cfg.loop_timeout_s,
            )

            # L10 ACC: detect semantic conflicts in team outputs
            acc_annotation = ""
            if layers and hasattr(layers, "l10_acc"):
                from dataclasses import asdict
                # Build fake AgentContribution-like objects from team results
                class _FakeContrib:
                    def __init__(self, agent, signal, flags):
                        self.agent = agent
                        self.signal = signal
                        self.flags = flags
                fake_contribs = [_FakeContrib(t.lead, t.synthesis, []) for t in teams]
                acc_conflicts = layers.l10_acc.detect(fake_contribs)
                if acc_conflicts:
                    acc_annotation = layers.l10_acc.format_for_orion(acc_conflicts)

            # ORION synthesis (with ACC annotation if conflicts)
            orion_budget = max(6000, budget)
            synthesis_request = grounded_request if t == 1 else request
            if acc_annotation:
                synthesis_request = f"{acc_annotation}\n\nOriginal: {synthesis_request}"
            orion_out = await _call_orion(
                self.client, self.model, synthesis_request, domain, teams, t, orion_budget, self.cfg.loop_timeout_s
            )

            quality   = _quality_score(teams)
            p_halt    = _halt_prob(t, domain, h, self.cfg)
            loop_conf = _parse_confidence(orion_out)

            # Graves ACT
            quality_boost  = (loop_conf - 0.5) * 0.08
            eff_halt       = max(0.0, min(0.95, p_halt + quality_boost))
            h.confidence   = h.confidence + remainder * eff_halt
            remainder      = remainder * (1.0 - eff_halt)

            loop_state = LoopState(
                loop=t, mode=mode, agents=agents,
                team_results=teams, orion_output=orion_out,
                confidence=round(h.confidence, 4),
                quality=quality,
                halted=h.confidence >= self.cfg.act_threshold,
            )
            h.loops.append(loop_state)

            if time.time() - t_start > self.cfg.loop_timeout_s:
                break
            if force_loops is None and t >= self.cfg.min_loops:
                if h.confidence >= self.cfg.act_threshold:
                    break

        # Constitutional critic on final synthesis
        if self.cfg.enable_critic and h.loops:
            final_synthesis = h.loops[-1].orion_output
            h.critique = await run_critique(
                synthesis=final_synthesis,
                request=request,
                domain=domain,
                client=self.client,
                model=self.model,
                budget=self.cfg.critic_budget,
                timeout_s=self.cfg.loop_timeout_s,
            )
            # Apply confidence adjustment from critique
            if h.critique and h.critique.severity == "CRITICAL":
                h.confidence = min(h.confidence, 0.85)  # cap if critical flaw
            elif h.critique and h.critique.triggered_revision:
                h.confidence = min(0.97, h.confidence + 0.02)  # boost if revised

        return h
