"""v4 — Debate Engine: genuine argument/counter-argument between conflicting agents"""
from __future__ import annotations
import asyncio
import os
import re

from .types  import AgentContribution, DebateExchange
from .config import MythosCognitiveConfig

try:
    import anthropic
    _CLIENT = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT  = None
    _HAS_API = False

# Known conflict semantics
_CONFLICT_SEMANTICS: dict[tuple[str, str], dict] = {
    ("DEX",   "ARIA"):  {"tension": "implementation pragmatism vs. architectural purity",
                          "dex_bias": "ship now, clean later",
                          "aria_bias": "correct architecture prevents future debt"},
    ("NOVA",  "KAI"):   {"tension": "feature scope vs. delivery timeline",
                          "nova_bias": "maximise user value in this iteration",
                          "kai_bias": "protect timeline, defer non-critical scope"},
    ("FELIX", "QUINN"): {"tension": "deploy velocity vs. test coverage",
                          "felix_bias": "deploy fast with rollback capability",
                          "quinn_bias": "test coverage prevents production incidents"},
    ("UMA",   "DEX"):   {"tension": "ideal UX vs. implementation cost",
                          "uma_bias": "UX quality directly affects retention",
                          "dex_bias": "simpler implementation ships sooner"},
    ("DARA",  "DEX"):   {"tension": "data model purity vs. frontend convenience",
                          "dara_bias": "correct data model prevents migration debt",
                          "dex_bias": "frontend needs flexible data shapes"},
}

_SIM_DEBATES: dict[tuple[str, str], dict[str, str]] = {
    ("DEX", "ARIA"): {
        "a_arg":   "We should use a simple useState hook here for quick delivery",
        "b_rebut": "useState will cause prop drilling in 3 levels — useContext or useReducer is correct",
        "a_counter": "Agreed on context, but useReducer is over-engineering for 2 state transitions",
        "synthesis": "Use useContext with a focused state object; avoid useReducer unless actions exceed 4",
        "resolution": "useContext with typed state — satisfies ARIA's architecture concern without DEX's over-engineering risk",
    },
    ("NOVA", "KAI"): {
        "a_arg":   "We should include the advanced filter UI in this sprint for full feature completeness",
        "b_rebut": "Advanced filters add 3 days — this risks the release date and core feature delivery",
        "a_counter": "Without filters, users won't use the feature — it's not viable without search",
        "synthesis": "Ship basic search now, advanced filters as P1 in next sprint with a feature flag",
        "resolution": "Basic search in this sprint, filters behind feature flag — delivers value without timeline risk",
    },
    ("FELIX", "QUINN"): {
        "a_arg":   "Deploy immediately with current 60% coverage, monitor in production",
        "b_rebut": "60% coverage leaves critical payment paths untested — one incident costs more than delay",
        "a_counter": "We have Datadog alerts and rollback in < 2min — risk is acceptable",
        "synthesis": "Deploy to staging for 24h with synthetic monitoring, then production with canary",
        "resolution": "Staged rollout: staging → canary 5% → full production with Datadog alert on error rate",
    },
}


async def run_debate(
    agent_a:   str,
    agent_b:   str,
    contrib_a: AgentContribution,
    contrib_b: AgentContribution,
    request:   str,
    domain:    str,
    round_n:   int,
    cfg:       MythosCognitiveConfig,
) -> DebateExchange:
    """Run one full debate round between two conflicting agents."""
    semantics = _CONFLICT_SEMANTICS.get(
        (agent_a, agent_b),
        _CONFLICT_SEMANTICS.get((agent_b, agent_a), {})
    )
    tension = semantics.get("tension", f"{agent_a} vs {agent_b} perspective conflict")

    if not _HAS_API or _CLIENT is None:
        sim_key = (agent_a, agent_b) if (agent_a, agent_b) in _SIM_DEBATES else (agent_b, agent_a)
        sim = _SIM_DEBATES.get(sim_key, {
            "a_arg":    f"{agent_a}: {contrib_a.key_insight}",
            "b_rebut":  f"{agent_b} challenges: {contrib_b.key_insight} raises concerns",
            "a_counter":f"{agent_a} acknowledges concern but prioritises practical delivery",
            "synthesis":f"Balanced synthesis: combine {agent_a} efficiency with {agent_b} quality",
            "resolution":f"Proceed with {agent_a} approach, apply {agent_b} safeguards",
        })
        return DebateExchange(
            round_n=round_n, agent_a=agent_a, agent_b=agent_b,
            a_argument=sim["a_arg"], b_rebuttal=sim["b_rebut"],
            a_counter=sim["a_counter"], orion_synthesis=sim["synthesis"],
            resolution=sim["resolution"],
        )

    # Real LLM debate
    prompt = (
        f"TASK: {request} | Domain: {domain}\n"
        f"Tension: {tension}\n\n"
        f"{agent_a} proposed: {contrib_a.key_insight}\n"
        f"{agent_b} proposed: {contrib_b.key_insight}\n\n"
        f"Run a structured debate:\n"
        f"1. {agent_a}_ARGUMENT: {agent_a}'s position (1 sentence)\n"
        f"2. {agent_b}_REBUTTAL: {agent_b}'s strongest counter (1 sentence)\n"
        f"3. {agent_a}_COUNTER: {agent_a}'s response (1 sentence)\n"
        f"4. ORION_SYNTHESIS: integrated resolution (1-2 sentences)\n"
        f"5. RESOLUTION: the agreed path forward (1 sentence)\n"
        f"Format: {agent_a}_ARGUMENT: ... | {agent_b}_REBUTTAL: ... | "
        f"{agent_a}_COUNTER: ... | ORION_SYNTHESIS: ... | RESOLUTION: ..."
    )

    try:
        response = await asyncio.to_thread(
            _CLIENT.messages.create,
            model=cfg.meta_model,
            max_tokens=cfg.max_tokens_meta + 100,
            system="You are AILEX-MYTHOS debate moderator. Run precise, structured debates between AI agents.",
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text

        a_arg = b_reb = a_ctr = synthesis = resolution = ""
        for part in text.split("|"):
            p = part.strip()
            up = p.upper()
            if up.startswith(f"{agent_a}_ARGUMENT:"):
                a_arg = p[len(f"{agent_a}_ARGUMENT:"):].strip()
            elif up.startswith(f"{agent_b}_REBUTTAL:"):
                b_reb = p[len(f"{agent_b}_REBUTTAL:"):].strip()
            elif up.startswith(f"{agent_a}_COUNTER:"):
                a_ctr = p[len(f"{agent_a}_COUNTER:"):].strip()
            elif up.startswith("ORION_SYNTHESIS:"):
                synthesis = p[16:].strip()
            elif up.startswith("RESOLUTION:"):
                resolution = p[11:].strip()

        if not resolution:
            resolution = synthesis or text[:150]

        return DebateExchange(
            round_n=round_n, agent_a=agent_a, agent_b=agent_b,
            a_argument=a_arg or contrib_a.key_insight,
            b_rebuttal=b_reb or contrib_b.key_insight,
            a_counter=a_ctr or "Acknowledged, will apply safeguards",
            orion_synthesis=synthesis or resolution,
            resolution=resolution,
        )
    except Exception:
        return DebateExchange(
            round_n=round_n, agent_a=agent_a, agent_b=agent_b,
            a_argument=contrib_a.key_insight,
            b_rebuttal=contrib_b.key_insight,
            a_counter="Acknowledged tension, seeking middle ground",
            orion_synthesis=f"Balanced approach integrating {agent_a} and {agent_b} perspectives",
            resolution=f"Proceed with pragmatic synthesis: apply {agent_b} guardrails to {agent_a} implementation",
        )
