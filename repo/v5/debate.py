"""v5 — Debate with contextual fallbacks (FIX-2)"""
from __future__ import annotations
import asyncio
import os
import re

from .types  import DebateExchange, AgentContribution
from .config import MythosCognitiveConfig

try:
    import anthropic
    _CLIENT  = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY",""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT  = None
    _HAS_API = False

_TENSIONS = {
    ("DEX","ARIA"):   "implementation pragmatism vs. architectural purity",
    ("NOVA","KAI"):   "feature scope vs. delivery timeline",
    ("FELIX","QUINN"):"deploy velocity vs. test coverage",
    ("UMA","DEX"):    "ideal UX vs. implementation cost",
    ("DARA","DEX"):   "data model purity vs. frontend convenience",
}
_DOMAIN_WINNER = {
    ("DEX","ARIA"):   {"architecture":"ARIA","refactor":"ARIA","default":"DEX"},
    ("NOVA","KAI"):   {"strategy":"KAI","feature":"NOVA","default":"NOVA"},
    ("FELIX","QUINN"):{"deploy":"FELIX","testing":"QUINN","default":"QUINN"},
    ("UMA","DEX"):    {"design":"UMA","mobile":"UMA","default":"DEX"},
    ("DARA","DEX"):   {"data":"DARA","default":"DEX"},
}


def _contextual_fallback(a: str, b: str, domain: str, request: str,
                          ca: AgentContribution, cb: AgentContribution) -> DebateExchange:
    """FIX-2: generate debate content contextualised to the actual request."""
    tension = _TENSIONS.get((a,b), _TENSIONS.get((b,a), f"{a} vs {b} perspective"))
    winners = _DOMAIN_WINNER.get((a,b), _DOMAIN_WINNER.get((b,a), {}))
    winner  = winners.get(domain, winners.get("default", a))

    # Use actual agent insights if available
    a_pos = ca.key_insight or f"{a} recommends pragmatic approach"
    b_pos = cb.key_insight or f"{b} recommends quality-first approach"

    resolution = (
        f"Adopt {winner}'s approach as primary. "
        + (f"Apply {b}'s safeguards to {a}'s implementation" if winner == a
           else f"Implement {a}'s specifics within {b}'s constraints")
    )

    return DebateExchange(
        round_n=1, agent_a=a, agent_b=b,
        a_argument=f"{a}: {a_pos[:100]}",
        b_rebuttal=f"{b} challenges: {b_pos[:100]} raises concern about {tension}",
        a_counter=f"{a} acknowledges {tension}, proposes compromise approach",
        orion_synthesis=f"Tension: {tension}. Resolution: {resolution}",
        resolution=resolution,
    )


async def run_debate(
    a: str, b: str,
    ca: AgentContribution, cb: AgentContribution,
    request: str, domain: str,
    round_n: int, cfg: MythosCognitiveConfig,
) -> DebateExchange:
    if not _HAS_API or _CLIENT is None:
        return _contextual_fallback(a, b, domain, request, ca, cb)

    tension = _TENSIONS.get((a,b), _TENSIONS.get((b,a), f"{a} vs {b} conflict"))
    prompt  = (
        f"TASK: {request} | Domain: {domain}\nTension: {tension}\n\n"
        f"{a} said: {ca.key_insight}\n{b} said: {cb.key_insight}\n\n"
        f"Run structured debate:\n"
        f"{a}_ARG: {a}'s position | {b}_REB: {b}'s counter | "
        f"{a}_CTR: {a}'s response | ORION: synthesis | RESOLUTION: agreed path"
    )
    try:
        response = await asyncio.to_thread(
            _CLIENT.messages.create,
            model=cfg.meta_model,
            max_tokens=cfg.max_tokens_meta,
            system="You are AILEX-MYTHOS debate moderator. Be concise and concrete.",
            messages=[{"role":"user","content":prompt}],
        )
        text   = response.content[0].text
        parts  = {p.split(":")[0].strip().upper(): ":".join(p.split(":")[1:]).strip()
                  for p in text.split("|") if ":" in p}
        return DebateExchange(
            round_n=round_n, agent_a=a, agent_b=b,
            a_argument  = parts.get(f"{a}_ARG",   ca.key_insight),
            b_rebuttal  = parts.get(f"{b}_REB",   cb.key_insight),
            a_counter   = parts.get(f"{a}_CTR",   "Acknowledged"),
            orion_synthesis = parts.get("ORION",  f"Balancing {tension}"),
            resolution  = parts.get("RESOLUTION", f"Proceed with contextual synthesis"),
        )
    except Exception:
        return _contextual_fallback(a, b, domain, request, ca, cb)
