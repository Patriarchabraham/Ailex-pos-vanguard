"""v5 — Meta-Cognition with real-time curve update (FIX-19)"""
from __future__ import annotations
import asyncio, math, os, re
from collections import Counter
from .types  import MetaCognitionReport, HiddenState
from .config import MythosCognitiveConfig

try:
    import anthropic
    _CLIENT  = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY",""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT = None; _HAS_API = False


def _circular(history: list, threshold: int) -> bool:
    if len(history) < threshold: return False
    insights = [c.key_insight[:50].lower()
                for loop in history[-threshold:]
                for c in loop.contributions if c.key_insight]
    return Counter(insights).most_common(1)[0][1] >= threshold - 1 if insights else False


def _drift(h: HiddenState, domain: str) -> bool:
    if len(h.loop_history) < 4: return False
    off = sum(1 for loop in h.loop_history[-3:]
              for c in loop.contributions
              if c.agent in ("RIVER","ZARA") and domain not in ("strategy","vague"))
    return off >= 3


def _inconsistencies(history: list) -> list[str]:
    agent_ins: dict[str,list[str]] = {}
    for loop in history:
        for c in loop.contributions:
            if c.key_insight:
                agent_ins.setdefault(c.agent,[]).append(c.key_insight.lower())
    flags: list[str] = []
    for agent, ins in agent_ins.items():
        if len(ins) < 2: continue
        first, last = ins[0], ins[-1]
        for neg, pos in [("avoid","use"),("don't","should"),("remove","add"),("simple","complex")]:
            if neg in first and pos in last:
                flags.append(f"{agent} reversed: '{first[:50]}' → '{last[:50]}'")
                break
    return flags[:3]


def _unexplored(h: HiddenState, domain: str) -> list[str]:
    covered = {c.agent for loop in h.loop_history for c in loop.contributions}
    must = {"bug":["QUINN"],"feature":["UMA","NOVA"],"architecture":["DARA"],"deploy":["FELIX","QUINN"]}
    missing = [a for a in must.get(domain,[]) if a not in covered]
    aspects: list[str] = []
    if missing: aspects.append(f"Agents {missing} not yet consulted")
    if "QUINN" not in covered and domain in ("bug","feature"):
        aspects.append("test coverage not assessed")
    if "UMA" not in covered and domain in ("feature","design"):
        aspects.append("UX/accessibility not considered")
    return aspects[:3]


async def run_meta_cognition(
    h: HiddenState, request: str, domain: str,
    loop: int, cfg: MythosCognitiveConfig,
) -> MetaCognitionReport:
    circular = _circular(h.loop_history, cfg.circular_threshold)
    drift    = _drift(h, domain)
    incons   = _inconsistencies(h.loop_history)
    unexp    = _unexplored(h, domain)
    trend    = ("rising" if len(h.loop_history) >= 3 and
                h.loop_history[-1].quality_score > h.loop_history[-3].quality_score + 0.05
                else "falling" if len(h.loop_history) >= 3 and
                h.loop_history[-1].quality_score < h.loop_history[-3].quality_score - 0.05
                else "stable")

    if circular:     rec = "reframe";      nudge = -1.5  # FIX-19: halt sooner
    elif drift:      rec = "reframe";      nudge = -0.5
    elif incons and len(incons) >= 2: rec = "expand_scope"; nudge = +0.5
    elif trend == "falling" and loop > 5: rec = "halt";   nudge = -1.0
    else:            rec = "continue";     nudge = 0.0

    # FIX-19: apply nudge immediately
    if nudge != 0.0:
        cfg.nudge_curve(domain, nudge)

    if _HAS_API and _CLIENT and (circular or incons or len(unexp) > 1):
        trace = "\n".join(
            f"T={l.loop}[{l.abstraction}]: "
            + "; ".join(c.key_insight[:40] for c in l.contributions[:2])
            for l in h.loop_history[-4:]
        )
        prompt = (
            f"TASK: {request} | Domain: {domain} | Loop: {loop}\n"
            f"Trace:\n{trace}\nIssues: circular={circular}, drift={drift}, "
            f"inconsistencies={incons}\n"
            f"DIAGNOSIS: (1 sentence) | RECOMMENDATION: [continue|reframe|halt|expand_scope]"
        )
        try:
            resp = await asyncio.to_thread(
                _CLIENT.messages.create, model=cfg.meta_model, max_tokens=150,
                system="You are ORION meta-cognitive monitor. Be terse.",
                messages=[{"role":"user","content":prompt}],
            )
            text = resp.content[0].text
            for part in text.split("|"):
                p = part.strip()
                if p.upper().startswith("RECOMMENDATION:"):
                    for r in ("reframe","halt","expand_scope","continue"):
                        if r in p.lower(): rec = r; break
            return MetaCognitionReport(loop=loop, circular=circular, drift=drift,
                                       inconsistencies=incons, unexplored=unexp,
                                       recommendation=rec, confidence_trend=trend,
                                       curve_nudge=nudge, llm_generated=True)
        except Exception:
            pass

    return MetaCognitionReport(loop=loop, circular=circular, drift=drift,
                               inconsistencies=incons, unexplored=unexp,
                               recommendation=rec, confidence_trend=trend,
                               curve_nudge=nudge, llm_generated=False)
