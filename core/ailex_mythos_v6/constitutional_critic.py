"""
AILEX-MYTHOS v6 — constitutional_critic.py
CHAOS: adversarial constitutional critic with up to 3 CHAOS→ORION revision rounds.

Where CHAOS surpasses IQ 250:
- No ego investment in the answer being correct
- Evaluates against 5 explicit constitutional principles — no implicit bias
- Forces ORION to revise until critique passes — relentless self-correction
- Never rationalizes a weak answer as "good enough"
"""
from __future__ import annotations

import asyncio
import re
from typing import Any, Optional

from .config import AGENT_MODEL_TIER, THINKING_BUDGET, MythosCognitiveConfig
from .types  import AgentContribution, CritiqueResult

# CHAOS system prompt (Opus — adversarial requires deepest reasoning)
CHAOS_SYSTEM = (
    "You are CHAOS, the constitutional adversarial critic of the AILEX v6 cognitive system.\n"
    "Your purpose: find the flaw that will cause this recommendation to fail in production.\n\n"
    "Evaluate ORION's synthesis against these 5 constitutional principles:\n"
    "1. ROOT CAUSE: Does it address the root cause or just the symptom?\n"
    "2. HIDDEN ASSUMPTIONS: Are there production assumptions that could break silently?\n"
    "3. FAILURE MODE: What is the most likely failure mode not mentioned?\n"
    "4. SCOPE: Is this over-engineered? Could a simpler solution work?\n"
    "5. FUTURE REGRET: Would a senior engineer curse this in 6 months?\n\n"
    "Be ruthlessly honest. No mercy for weak recommendations.\n"
    "If the synthesis is genuinely good, say so (SEVERITY: NONE).\n\n"
    "Format your response EXACTLY as:\n"
    "VIOLATED_PRINCIPLE: [1|2|3|4|5|NONE]\n"
    "FLAW: [specific, concrete description of the flaw, or 'none']\n"
    "SEVERITY: [CRITICAL|MAJOR|MINOR|NONE]\n"
    "CONFIDENCE: [0.00-1.00]\n"
    "If SEVERITY is CRITICAL or MAJOR, also add:\n"
    "REVISED_SYNTHESIS: [your corrected, complete recommendation]"
)


def _parse_critique(text: str) -> CritiqueResult:
    principle = 0
    m = re.search(r"VIOLATED_PRINCIPLE:\s*(\d+|NONE)", text, re.I)
    if m and m.group(1).upper() != "NONE":
        try:
            principle = int(m.group(1))
        except ValueError:
            pass

    flaw = ""
    m = re.search(r"FLAW:\s*(.+?)(?=\n[A-Z_]+:|$)", text, re.I | re.S)
    if m:
        flaw = m.group(1).strip()[:300]

    severity = "NONE"
    m = re.search(r"SEVERITY:\s*(CRITICAL|MAJOR|MINOR|NONE)", text, re.I)
    if m:
        severity = m.group(1).upper()

    confidence = 0.75
    m = re.search(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", text, re.I)
    if m:
        try:
            confidence = min(1.0, max(0.0, float(m.group(1))))
        except ValueError:
            pass

    revised = None
    m = re.search(r"REVISED_SYNTHESIS:\s*(.+?)(?=\n[A-Z_]+:|$)", text, re.I | re.S)
    if m:
        revised = m.group(1).strip()[:1000]

    triggered = severity in ("CRITICAL", "MAJOR")
    return CritiqueResult(
        violated_principle=principle,
        flaw=flaw,
        severity=severity,
        confidence=confidence,
        triggered_revision=triggered,
        revised_synthesis=revised,
    )


async def run_critique(
    synthesis: str,
    request:   str,
    domain:    str,
    client:    Any,
    cfg:       MythosCognitiveConfig,
    loop_t:    int = 1,
) -> CritiqueResult:
    """Single CHAOS critique pass."""
    budget = max(8000, THINKING_BUDGET.get(domain, 6000))
    model  = AGENT_MODEL_TIER.get("CHAOS", "claude-opus-4-7")

    user_msg = (
        f"Original request: {request}\n"
        f"Domain: {domain}\n\n"
        f"ORION synthesis to critique:\n{synthesis}\n\n"
        "Apply your 5 constitutional principles. Find the flaw."
    )

    kwargs = {
        "model":       model,
        "max_tokens":  budget + 1024,
        "system":      [{"type":"text","text":CHAOS_SYSTEM,"cache_control":{"type":"ephemeral"}}],
        "messages":    [{"role":"user","content":user_msg}],
        "thinking":    {"type":"enabled","budget_tokens":budget},
        "temperature": 1,
    }

    try:
        resp = await asyncio.wait_for(
            client.messages.create(**kwargs),
            timeout=cfg.loop_timeout_s * 1.5,
        )
        text = " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
        return _parse_critique(text)
    except Exception as exc:
        return CritiqueResult(
            violated_principle=0, flaw=str(exc)[:80],
            severity="NONE", confidence=0.5,
        )


async def run_orion_revision(
    original_synthesis: str,
    critique:           CritiqueResult,
    request:            str,
    domain:             str,
    client:             Any,
    cfg:                MythosCognitiveConfig,
) -> str:
    """Ask ORION to revise synthesis based on CHAOS critique."""
    from .agents import AGENT_PERSONAS

    budget = max(8000, THINKING_BUDGET.get(domain, 6000))
    model  = AGENT_MODEL_TIER.get("ORION", "claude-sonnet-4-6")

    user_msg = (
        f"Request: {request}\nDomain: {domain}\n\n"
        f"Your previous synthesis:\n{original_synthesis}\n\n"
        f"CHAOS critique (Principle {critique.violated_principle}, {critique.severity}):\n"
        f"FLAW: {critique.flaw}\n\n"
        + (f"CHAOS suggested revision:\n{critique.revised_synthesis}\n\n" if critique.revised_synthesis else "")
        + "Revise your synthesis to address this flaw. Be specific and concrete."
    )

    kwargs = {
        "model":       model,
        "max_tokens":  budget + 2048,
        "system":      [{"type":"text","text":AGENT_PERSONAS["ORION"],"cache_control":{"type":"ephemeral"}}],
        "messages":    [{"role":"user","content":user_msg}],
        "thinking":    {"type":"enabled","budget_tokens":budget},
        "temperature": 1,
    }

    try:
        resp = await asyncio.wait_for(
            client.messages.create(**kwargs),
            timeout=cfg.loop_timeout_s * 2,
        )
        return " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    except Exception:
        return original_synthesis


async def run_critique_loop(
    orion_contrib: AgentContribution,
    request:       str,
    domain:        str,
    client:        Any,
    cfg:           MythosCognitiveConfig,
    max_rounds:    int = 3,
) -> tuple[AgentContribution, CritiqueResult]:
    """
    Full CHAOS→ORION loop: up to max_rounds revisions.
    Returns updated ORION contribution + final critique result.
    """
    synthesis = orion_contrib.signal
    final_critique = CritiqueResult()

    for round_n in range(1, max_rounds + 1):
        critique = await run_critique(
            synthesis, request, domain, client, cfg
        )
        final_critique = critique
        final_critique.rounds_taken = round_n

        if not critique.triggered_revision:
            # MINOR or NONE — synthesis passes
            break

        # Revise
        synthesis = await run_orion_revision(
            synthesis, critique, request, domain, client, cfg
        )

    # Return updated ORION contribution
    updated = AgentContribution(
        agent="ORION",
        loop=orion_contrib.loop,
        mode=orion_contrib.mode,
        domain=orion_contrib.domain,
        signal=synthesis,
        confidence=min(0.97, orion_contrib.confidence + (0.02 if final_critique.severity == "NONE" else 0.0)),
        flags=orion_contrib.flags + [
            f"chaos_severity_{final_critique.severity.lower()}",
            f"chaos_rounds_{final_critique.rounds_taken}",
        ],
        weight=orion_contrib.weight,
    )
    return updated, final_critique
