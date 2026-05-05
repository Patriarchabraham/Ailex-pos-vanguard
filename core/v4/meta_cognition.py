"""v4 — Meta-Cognition: ORION monitors reasoning quality, detects pathologies"""
from __future__ import annotations
import asyncio
import os
import re
from collections import Counter

from .types  import MetaCognitionReport, LoopResult, HiddenState
from .config import MythosCognitiveConfig

try:
    import anthropic
    _CLIENT = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT  = None
    _HAS_API = False


def _detect_circular(loop_history: list[LoopResult], threshold: int = 3) -> bool:
    """Detect if the same key insights are repeating (circular reasoning)."""
    if len(loop_history) < threshold:
        return False
    recent = loop_history[-threshold:]
    all_insights: list[str] = []
    for loop in recent:
        for c in loop.contributions:
            if c.key_insight:
                all_insights.append(c.key_insight[:50].lower())
    if not all_insights:
        return False
    most_common_count = Counter(all_insights).most_common(1)[0][1]
    return most_common_count >= threshold - 1


def _detect_drift(h: HiddenState, original_domain: str) -> bool:
    """Detect if reasoning has drifted from the original domain."""
    if len(h.loop_history) < 4:
        return False
    # Count how many recent loops are spending time on non-primary agents
    recent = h.loop_history[-3:]
    off_domain = sum(
        1 for loop in recent
        for c in loop.contributions
        if c.agent in ("RIVER", "ZARA", "KAI")  # strategy/process agents suggest drift
        and original_domain not in ("strategy", "vague")
    )
    return off_domain >= 3


def _detect_inconsistencies(loop_history: list[LoopResult]) -> list[str]:
    """Detect contradictions between loop conclusions."""
    if len(loop_history) < 2:
        return []
    inconsistencies: list[str] = []
    # Collect all key insights by agent
    agent_insights: dict[str, list[str]] = {}
    for loop in loop_history:
        for c in loop.contributions:
            if c.key_insight:
                agent_insights.setdefault(c.agent, []).append(c.key_insight)
    # Simple heuristic: if an agent reversed their recommendation
    reversal_signals = [
        ("avoid", "use"), ("don't", "should"), ("remove", "add"),
        ("complex", "simple"), ("simple", "complex"),
    ]
    for agent, insights in agent_insights.items():
        if len(insights) >= 2:
            first, last = insights[0].lower(), insights[-1].lower()
            for neg, pos in reversal_signals:
                if neg in first and pos in last:
                    inconsistencies.append(
                        f"{agent} reversed: '{first[:60]}' → '{last[:60]}'"
                    )
                    break
    return inconsistencies[:3]


def _find_unexplored(h: HiddenState, domain: str) -> list[str]:
    """Identify aspects of the problem not yet addressed."""
    covered_agents = {c.agent for loop in h.loop_history for c in loop.contributions}
    all_relevant = {
        "bug":          ["DEX", "QUINN", "ARIA"],
        "feature":      ["NOVA", "KAI", "UMA", "DEX"],
        "architecture": ["ARIA", "KAI", "DARA"],
        "deploy":       ["FELIX", "QUINN"],
        "security":     ["ARIA", "FELIX", "QUINN"],
    }.get(domain, [])
    missing = [a for a in all_relevant if a not in covered_agents]
    aspects = []
    if "QUINN" not in covered_agents and domain in ("bug", "feature"):
        aspects.append("test coverage not yet addressed")
    if "UMA" not in covered_agents and domain in ("feature", "design"):
        aspects.append("UX/accessibility not yet considered")
    if "FELIX" not in covered_agents and domain in ("feature", "architecture"):
        aspects.append("deployment impact not assessed")
    if missing:
        aspects.append(f"agents {missing} not yet activated for this domain")
    return aspects[:3]


def _confidence_trend(h: HiddenState) -> str:
    if len(h.loop_history) < 3:
        return "insufficient data"
    recent = [l.quality_score for l in h.loop_history[-3:]]
    if recent[-1] > recent[0] + 0.05:  return "rising"
    if recent[-1] < recent[0] - 0.05:  return "falling"
    return "stable"


async def run_meta_cognition(
    h:       HiddenState,
    request: str,
    domain:  str,
    loop:    int,
    cfg:     MythosCognitiveConfig,
) -> MetaCognitionReport:
    """
    ORION meta-cognitive check: detect pathologies and recommend action.
    Runs every N loops (cfg.meta_cognition_every_n).
    """
    circular       = _detect_circular(h.loop_history, cfg.circular_threshold)
    drift          = _detect_drift(h, domain)
    inconsistencies = _detect_inconsistencies(h.loop_history)
    unexplored     = _find_unexplored(h, domain)
    trend          = _confidence_trend(h)

    # Rule-based recommendation (no LLM needed for structural checks)
    if circular:
        recommendation = "reframe"
    elif drift and len(h.loop_history) > 4:
        recommendation = "reframe"
    elif inconsistencies and len(inconsistencies) >= 2:
        recommendation = "expand_scope"
    elif trend == "falling" and loop > 5:
        recommendation = "halt"  # quality dropping, force Coda
    else:
        recommendation = "continue"

    if _HAS_API and _CLIENT is not None and (circular or inconsistencies or len(unexplored) > 1):
        # Only call LLM when there's a real pathology to diagnose
        trace_summary = "\n".join(
            f"T={l.loop} [{l.abstraction}]: "
            + "; ".join(c.key_insight[:50] for c in l.contributions[:3])
            for l in h.loop_history[-5:]
        )
        prompt = (
            f"TASK: {request} | Domain: {domain} | Loop: {loop}\n\n"
            f"Recent reasoning trace:\n{trace_summary}\n\n"
            f"Issues detected:\n"
            f"- Circular: {circular}\n"
            f"- Drift: {drift}\n"
            f"- Inconsistencies: {inconsistencies}\n"
            f"- Unexplored: {unexplored}\n\n"
            f"As ORION meta-cognitive monitor:\n"
            f"1. DIAGNOSIS: brief diagnosis (1 sentence)\n"
            f"2. RECOMMENDATION: one of [continue|reframe|halt|expand_scope] with reason\n"
            f"Format: DIAGNOSIS: ... | RECOMMENDATION: ..."
        )
        try:
            response = await asyncio.to_thread(
                _CLIENT.messages.create,
                model=cfg.meta_model,
                max_tokens=200,
                system="You are ORION, the meta-cognitive monitor of AILEX-MYTHOS. Be terse and precise.",
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text
            for part in text.split("|"):
                p = part.strip()
                if p.upper().startswith("RECOMMENDATION:"):
                    rec_text = p[15:].strip().lower()
                    for r in ("reframe", "halt", "expand_scope", "continue"):
                        if r in rec_text:
                            recommendation = r
                            break
            return MetaCognitionReport(
                loop=loop, circular_detected=circular, drift_detected=drift,
                inconsistencies=inconsistencies, unexplored_aspects=unexplored,
                recommendation=recommendation, confidence_trend=trend,
                llm_generated=True,
            )
        except Exception:
            pass

    return MetaCognitionReport(
        loop=loop, circular_detected=circular, drift_detected=drift,
        inconsistencies=inconsistencies, unexplored_aspects=unexplored,
        recommendation=recommendation, confidence_trend=trend,
        llm_generated=False,
    )
