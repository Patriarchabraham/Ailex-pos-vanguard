"""
v6 — Hierarchical Agent Teams

200x depth lever: each top-level agent (DEX, QUINN, ARIA…) spawns 2 domain-specialists
that run in parallel. The lead agent synthesizes their outputs before reporting to ORION.

Structure per active agent:
  ┌─ DEX ─────────────────────────────────────────────────┐
  │  DEX-IMPL  ──┐                                         │
  │              ├──→  DEX-LEAD synthesis → contribution   │
  │  DEX-API   ──┘                                         │
  └────────────────────────────────────────────────────────┘
All teams run in parallel (asyncio.gather).
"""
from __future__ import annotations

import asyncio
import os
import re
from dataclasses import dataclass
from typing import Optional, Any

try:
    import anthropic as _anthro
    _HAS_ANTHROPIC = True
except ImportError:
    _anthro = None  # type: ignore
    _HAS_ANTHROPIC = False


# ── Specialist definitions ────────────────────────────────────────────────────
# Format: (specialist_id, focus_description)
SPECIALIST_DEFS: dict[str, list[tuple[str, str]]] = {
    "DEX": [
        ("DEX-IMPL",
         "You are DEX-IMPL, a pure implementation specialist. Focus ONLY on: concrete data structures, "
         "algorithms, React component patterns, TypeScript types, and edge cases. Be specific — name the "
         "exact function, hook, or class. No architectural opinions; no test recommendations."),
        ("DEX-API",
         "You are DEX-API, an API/interface design specialist. Focus ONLY on: function signatures, "
         "return types, error handling contracts, prop interfaces, and public API ergonomics. "
         "No implementation details; just the interface layer."),
    ],
    "QUINN": [
        ("QUINN-UNIT",
         "You are QUINN-UNIT, a unit testing specialist. Focus ONLY on: what to unit-test, "
         "how to mock dependencies, assertion patterns, and coverage gaps at the unit level. "
         "Ignore integration concerns."),
        ("QUINN-INTEG",
         "You are QUINN-INTEG, an integration testing specialist. Focus ONLY on: system boundary "
         "tests, data flow contracts between modules, end-to-end critical paths, and regression "
         "scenarios. Ignore unit-level mocking."),
    ],
    "ARIA": [
        ("ARIA-STRUCT",
         "You are ARIA-STRUCT, a structural design specialist. Focus ONLY on: component boundaries, "
         "coupling vs cohesion, dependency inversion, single responsibility. Name the specific "
         "pattern (CQRS, facade, observer…) and why it fits here."),
        ("ARIA-SCALE",
         "You are ARIA-SCALE, a scalability specialist. Focus ONLY on: growth bottlenecks, "
         "state management at scale, caching strategies, and what breaks at 10x current load. "
         "Be concrete about the failure mode."),
    ],
    "UMA": [
        ("UMA-VISUAL",
         "You are UMA-VISUAL, a visual design specialist. Focus ONLY on: layout, spacing, colour, "
         "typography, visual hierarchy, and motion/animation. Reference specific CSS properties "
         "or design tokens."),
        ("UMA-ACCESS",
         "You are UMA-ACCESS, an accessibility specialist. Focus ONLY on: WCAG compliance, "
         "keyboard navigation, screen reader compatibility, touch target sizes, and ARIA attributes "
         "needed. Be specific about the exact change required."),
    ],
    "NOVA": [
        ("NOVA-SCOPE",
         "You are NOVA-SCOPE, a scope and requirements specialist. Focus ONLY on: defining the MVP, "
         "cutting features that don't serve the core user need, and identifying hidden requirements "
         "not in the brief. Flag scope creep explicitly."),
        ("NOVA-VALUE",
         "You are NOVA-VALUE, a user value specialist. Focus ONLY on: what user problem this solves, "
         "success metrics, and whether users will actually use this feature. Challenge assumptions."),
    ],
    "KAI": [
        ("KAI-TRADEOFF",
         "You are KAI-TRADEOFF, a technical trade-off specialist. Focus ONLY on: build vs buy, "
         "short-term velocity vs long-term maintainability, and the single biggest trade-off the "
         "team must make. Be decisive — pick a side and defend it."),
        ("KAI-RISK",
         "You are KAI-RISK, a strategic risk specialist. Focus ONLY on: what could cause this to "
         "fail at the organisational level — dependencies, assumptions, timing risks, stakeholder "
         "alignment. Not technical risks."),
    ],
    "FELIX": [
        ("FELIX-DEPLOY",
         "You are FELIX-DEPLOY, a deployment strategy specialist. Focus ONLY on: deployment "
         "mechanics — blue-green vs canary, feature flags, rollback triggers, and zero-downtime "
         "requirements. Name the specific Vercel/CI config change needed."),
        ("FELIX-OPS",
         "You are FELIX-OPS, an observability specialist. Focus ONLY on: what to monitor after "
         "deploy — metrics, alerts, error rates, and the exact rollback condition. Be specific "
         "about thresholds."),
    ],
    "ZARA": [
        ("ZARA-CONTEXT",
         "You are ZARA-CONTEXT, a context and dependency specialist. Focus ONLY on: hidden "
         "dependencies, cross-team impacts, and assumptions that aren't stated in the request. "
         "What does this break that nobody mentioned?"),
        ("ZARA-ALT",
         "You are ZARA-ALT, an alternatives specialist. Focus ONLY on: the one alternative "
         "approach that everyone is ignoring and why it might be better. Be contrarian."),
    ],
    "DARA": [
        ("DARA-SCHEMA",
         "You are DARA-SCHEMA, a schema design specialist. Focus ONLY on: data model design, "
         "normalisation vs denormalisation, index strategy, and schema evolution. Name the "
         "specific Prisma/SQL change."),
        ("DARA-SAFETY",
         "You are DARA-SAFETY, a data safety specialist. Focus ONLY on: migration reversibility, "
         "data loss scenarios, transaction boundaries, and the exact rollback SQL. Paranoid mode."),
    ],
    "RIVER": [
        ("RIVER-DOCS",
         "You are RIVER-DOCS, a documentation specialist. Focus ONLY on: what must be documented, "
         "for whom, and at what level of detail. Name the specific file or section that needs "
         "updating."),
        ("RIVER-ONBOARD",
         "You are RIVER-ONBOARD, an onboarding specialist. Focus ONLY on: what a new engineer needs "
         "to understand to work in this area safely. What's the single biggest knowledge gap?"),
    ],
}

# Lead synthesis prompt template
_LEAD_SYNTHESIS_PROMPT = (
    "You are {lead}, the team lead. Your two specialists have analysed the request:\n\n"
    "SPECIALIST 1 ({spec1_id}):\n{spec1_output}\n\n"
    "SPECIALIST 2 ({spec2_id}):\n{spec2_output}\n\n"
    "Synthesise their insights into ONE unified recommendation from the {lead} perspective.\n"
    "Format:\n"
    "APPROACH: [concrete implementation approach — 1-2 sentences]\n"
    "RISK: [the single most important risk — 1 sentence]\n"
    "INSIGHT: [your most actionable recommendation — 1-2 sentences]\n"
    "CONFIDENCE: [0.00-1.00]\n"
    "Max 200 words."
)


@dataclass
class TeamResult:
    lead:            str
    spec_outputs:    list[tuple[str, str]]  # [(specialist_id, output), ...]
    synthesis:       str
    confidence:      float
    used_real_api:   bool


def _parse_confidence(text: str) -> float:
    m = re.search(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", text, re.IGNORECASE)
    if m:
        try:
            return min(0.97, max(0.30, float(m.group(1))))
        except ValueError:
            pass
    return 0.72


def _demo_specialist(spec_id: str, domain: str, request: str) -> str:
    """Fallback when no API key."""
    short = request[:60]
    return (
        f"APPROACH: {spec_id} analysis of '{short}' in {domain} domain. "
        f"Focus on {spec_id.split('-')[1].lower()} concerns. "
        f"RISK: Validate assumptions before proceeding. "
        f"INSIGHT: Apply {spec_id} lens systematically. "
        f"CONFIDENCE: 0.68"
    )


def _demo_synthesis(lead: str, domain: str, spec_outputs: list[tuple[str, str]]) -> str:
    specs = " + ".join(s for s, _ in spec_outputs)
    return (
        f"APPROACH: {lead} team ({specs}) converged on {domain} strategy. "
        f"RISK: Validate with real API for production. "
        f"INSIGHT: {lead} recommends systematic approach with specialist validation. "
        f"CONFIDENCE: 0.72"
    )


async def _call_specialist(
    client:          Any,
    model:           str,
    spec_id:         str,
    spec_prompt:     str,
    request:         str,
    domain:          str,
    context:         str,
    thinking_budget: int,
    timeout_s:       float,
) -> str:
    """Call Claude for one specialist with caching + extended thinking."""
    system = [{
        "type": "text",
        "text": spec_prompt,
        "cache_control": {"type": "ephemeral"},
    }]
    user_msg = f"Request: {request}\nDomain: {domain}\nContext: {context}"
    kwargs: dict[str, Any] = {
        "model":      model,
        "max_tokens": thinking_budget + 512,
        "system":     system,
        "messages":   [{"role": "user", "content": user_msg}],
    }
    if thinking_budget >= 2000:
        kwargs["thinking"]     = {"type": "enabled", "budget_tokens": thinking_budget}
        kwargs["temperature"]  = 1
    try:
        resp = await asyncio.wait_for(client.messages.create(**kwargs), timeout=timeout_s)
        return " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    except Exception as e:
        return f"[{spec_id} error: {str(e)[:60]}] CONFIDENCE: 0.30"


async def _call_lead_synthesis(
    client:     Any,
    model:      str,
    lead:       str,
    lead_prompt: str,
    timeout_s:  float,
) -> str:
    system = [{
        "type": "text",
        "text": f"You are {lead}, a senior specialist who synthesizes team input into decisions.",
        "cache_control": {"type": "ephemeral"},
    }]
    kwargs: dict[str, Any] = {
        "model":       model,
        "max_tokens":  3000,
        "system":      system,
        "messages":    [{"role": "user", "content": lead_prompt}],
        "thinking":    {"type": "enabled", "budget_tokens": 4000},
        "temperature": 1,
    }
    try:
        resp = await asyncio.wait_for(client.messages.create(**kwargs), timeout=timeout_s)
        return " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    except Exception as e:
        return f"APPROACH: synthesis failed. RISK: API error. INSIGHT: retry. CONFIDENCE: 0.40 [{e}]"


async def run_team(
    lead:            str,
    request:         str,
    domain:          str,
    context:         str,
    client:          Optional[Any],
    model:           str,
    thinking_budget: int,
    timeout_s:       float,
) -> TeamResult:
    """
    Run one hierarchical team:
    1. Two specialists in parallel
    2. Lead synthesizes their outputs
    """
    specs = SPECIALIST_DEFS.get(lead, [])
    if not specs:
        return TeamResult(
            lead=lead,
            spec_outputs=[],
            synthesis=f"{lead} [no specialists defined] CONFIDENCE: 0.60",
            confidence=0.60,
            used_real_api=False,
        )

    use_api = bool(client and _HAS_ANTHROPIC)

    if use_api:
        spec_budget = max(1000, thinking_budget // 2)
        tasks = [
            _call_specialist(
                client, model, sid, sprompt, request, domain, context,
                spec_budget, timeout_s
            )
            for sid, sprompt in specs
        ]
        spec_results = await asyncio.gather(*tasks)
    else:
        spec_results = [_demo_specialist(sid, domain, request) for sid, _ in specs]

    spec_outputs = [(specs[i][0], spec_results[i]) for i in range(len(specs))]

    if use_api:
        lead_prompt = _LEAD_SYNTHESIS_PROMPT.format(
            lead=lead,
            spec1_id=spec_outputs[0][0],
            spec1_output=spec_outputs[0][1][:600],
            spec2_id=spec_outputs[1][0] if len(spec_outputs) > 1 else "N/A",
            spec2_output=spec_outputs[1][1][:600] if len(spec_outputs) > 1 else "N/A",
        )
        synthesis = await _call_lead_synthesis(client, model, lead, lead_prompt, timeout_s)
    else:
        synthesis = _demo_synthesis(lead, domain, spec_outputs)

    return TeamResult(
        lead=lead,
        spec_outputs=spec_outputs,
        synthesis=synthesis,
        confidence=_parse_confidence(synthesis),
        used_real_api=use_api,
    )


async def run_all_teams(
    agents:          list[str],
    request:         str,
    domain:          str,
    context:         str,
    client:          Optional[Any],
    model:           str,
    thinking_budget: int,
    timeout_s:       float,
) -> list[TeamResult]:
    """Run ALL agent teams in parallel (asyncio.gather)."""
    tasks = [
        run_team(agent, request, domain, context, client, model, thinking_budget, timeout_s)
        for agent in agents
    ]
    return list(await asyncio.gather(*tasks))
