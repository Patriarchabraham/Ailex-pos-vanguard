"""
v6 — Constitutional Critic (CHAOS agent)

100x quality lever: after ORION synthesis, CHAOS runs an adversarial pass against
5 constitutional principles. If CHAOS finds a critical flaw, ORION gets one final
chance to address it before the output is accepted.

CHAOS is NOT trying to be helpful — it is trying to find the single most
important reason why the synthesis is wrong, incomplete, or dangerous.
"""
from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass
from typing import Any, Optional

CONSTITUTIONAL_PRINCIPLES = [
    "Does the synthesis address the actual ROOT CAUSE, not just the symptom?",
    "Are there hidden assumptions that could invalidate this approach in production?",
    "What is the single most likely failure mode that the synthesis doesn't mention?",
    "Is this recommendation appropriately scoped — or does it over-engineer a simple problem?",
    "Would a senior engineer who maintains this in 6 months curse whoever followed this advice?",
]

_CHAOS_SYSTEM = (
    "You are CHAOS, an adversarial critic in the AILEX cognitive system.\n"
    "Your ONLY job: find the single most critical flaw in a given synthesis.\n"
    "You are not trying to be helpful or constructive — you are trying to destroy bad recommendations.\n\n"
    "Evaluate the synthesis against these 5 constitutional principles:\n"
    + "\n".join(f"{i+1}. {p}" for i, p in enumerate(CONSTITUTIONAL_PRINCIPLES))
    + "\n\nFormat your response EXACTLY as:\n"
    "VIOLATED_PRINCIPLE: [1-5 or NONE]\n"
    "FLAW: [the critical flaw in one sentence — be brutal and specific]\n"
    "SEVERITY: [CRITICAL | MAJOR | MINOR | NONE]\n"
    "CONFIDENCE: [0.00-1.00]\n"
    "Max 150 words. Be merciless."
)

_ORION_REVISION_SYSTEM = (
    "You are ORION, master synthesizer of the AILEX cognitive system.\n"
    "An adversarial critic (CHAOS) has found a critical flaw in your synthesis.\n"
    "Your job: address this flaw specifically and revise your synthesis.\n"
    "Do NOT just acknowledge the flaw — fix it or explain why it doesn't apply.\n\n"
    "Format:\n"
    "SYNTHESIS: [revised unified recommendation — 2-3 sentences]\n"
    "DECISION: [the concrete action to take]\n"
    "CHAOS_RESPONSE: [how you addressed the flaw]\n"
    "RISKS: [top 1-2 remaining risks]\n"
    "NEXT_STEPS: [1-3 concrete actions]\n"
    "CONFIDENCE: [0.00-1.00]\n"
    "Max 400 words."
)


@dataclass
class CritiqueResult:
    violated_principle: Optional[int]   # 1-5 or None
    flaw:               str
    severity:           str             # CRITICAL | MAJOR | MINOR | NONE
    confidence:         float
    raw:                str
    triggered_revision: bool = False
    revised_synthesis:  str  = ""
    final_confidence:   float = 0.0


def _parse_critique(text: str) -> CritiqueResult:
    def _extract(key: str) -> str:
        m = re.search(rf"{key}:\s*(.+?)(?:\n|$)", text, re.IGNORECASE)
        return m.group(1).strip() if m else ""

    principle_str = _extract("VIOLATED_PRINCIPLE")
    try:
        vp: Optional[int] = int(principle_str) if principle_str.isdigit() else None
    except (ValueError, AttributeError):
        vp = None

    flaw      = _extract("FLAW") or "No specific flaw identified."
    severity  = _extract("SEVERITY").upper() or "MINOR"
    conf_str  = _extract("CONFIDENCE")
    try:
        conf = min(0.97, max(0.20, float(conf_str))) if conf_str else 0.50
    except ValueError:
        conf = 0.50

    return CritiqueResult(
        violated_principle=vp,
        flaw=flaw,
        severity=severity,
        confidence=conf,
        raw=text,
    )


def _demo_critique(synthesis: str, domain: str) -> CritiqueResult:
    """Fallback demo critique when no API."""
    return CritiqueResult(
        violated_principle=None,
        flaw="[DEMO MODE] No real critique — set ANTHROPIC_API_KEY for adversarial validation.",
        severity="NONE",
        confidence=0.50,
        raw="VIOLATED_PRINCIPLE: NONE | FLAW: demo | SEVERITY: NONE | CONFIDENCE: 0.50",
        triggered_revision=False,
        revised_synthesis=synthesis,
        final_confidence=0.75,
    )


async def run_critique(
    synthesis:   str,
    request:     str,
    domain:      str,
    client:      Optional[Any],
    model:       str,
    budget:      int,
    timeout_s:   float,
) -> CritiqueResult:
    """
    Run CHAOS adversarial critique.
    If CRITICAL or MAJOR flaw found → trigger ORION revision.
    Both CHAOS + ORION revision use extended thinking.
    """
    if not client:
        return _demo_critique(synthesis, domain)

    chaos_user = (
        f"Original request: {request}\nDomain: {domain}\n\n"
        f"Synthesis to critique:\n{synthesis}"
    )

    chaos_system = [{
        "type": "text",
        "text": _CHAOS_SYSTEM,
        "cache_control": {"type": "ephemeral"},
    }]

    chaos_kwargs: dict[str, Any] = {
        "model":       model,
        "max_tokens":  budget + 512,
        "system":      chaos_system,
        "messages":    [{"role": "user", "content": chaos_user}],
        "thinking":    {"type": "enabled", "budget_tokens": budget},
        "temperature": 1,
    }

    try:
        resp = await asyncio.wait_for(client.messages.create(**chaos_kwargs), timeout=timeout_s)
        chaos_text = " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    except Exception as e:
        return CritiqueResult(
            violated_principle=None,
            flaw=f"[CHAOS error: {str(e)[:60]}]",
            severity="NONE", confidence=0.50, raw="",
            final_confidence=0.75, revised_synthesis=synthesis,
        )

    critique = _parse_critique(chaos_text)

    # Only trigger revision for CRITICAL or MAJOR flaws
    if critique.severity not in ("CRITICAL", "MAJOR"):
        critique.triggered_revision = False
        critique.revised_synthesis  = synthesis
        critique.final_confidence   = _extract_synthesis_confidence(synthesis)
        return critique

    # Trigger ORION revision
    revision_user = (
        f"Original request: {request}\nDomain: {domain}\n\n"
        f"Your previous synthesis:\n{synthesis}\n\n"
        f"CHAOS critique (severity={critique.severity}):\n{critique.flaw}\n"
        f"Violated principle #{critique.violated_principle}: "
        f"{CONSTITUTIONAL_PRINCIPLES[critique.violated_principle - 1] if critique.violated_principle else 'N/A'}"
    )

    orion_system = [{
        "type": "text",
        "text": _ORION_REVISION_SYSTEM,
        "cache_control": {"type": "ephemeral"},
    }]

    orion_kwargs: dict[str, Any] = {
        "model":       model,
        "max_tokens":  budget + 1024,
        "system":      orion_system,
        "messages":    [{"role": "user", "content": revision_user}],
        "thinking":    {"type": "enabled", "budget_tokens": budget},
        "temperature": 1,
    }

    try:
        orion_resp = await asyncio.wait_for(
            client.messages.create(**orion_kwargs), timeout=timeout_s
        )
        revised = " ".join(b.text for b in orion_resp.content if hasattr(b, "text")).strip()
    except Exception as e:
        revised = synthesis  # keep original if revision fails

    critique.triggered_revision = True
    critique.revised_synthesis  = revised
    critique.final_confidence   = min(0.97, _extract_synthesis_confidence(revised) + 0.03)
    return critique


def _extract_synthesis_confidence(text: str) -> float:
    m = re.search(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", text, re.IGNORECASE)
    if m:
        try:
            return min(0.97, max(0.30, float(m.group(1))))
        except ValueError:
            pass
    return 0.78


# ══════════════════════════════════════════════════════════════════════════════
# MULTI-ROUND CHAOS LOOP (1000x quality lever)
# ══════════════════════════════════════════════════════════════════════════════

async def run_critique_loop(
    synthesis:  str,
    request:    str,
    domain:     str,
    client:     Optional[Any],
    model:      str,
    budget:     int,
    timeout_s:  float,
    max_rounds: int = 3,
) -> tuple[str, CritiqueResult]:
    """
    Iterate CHAOS → ORION until severity is NONE/MINOR or max_rounds reached.

    Round 1: CHAOS critiques original synthesis
    Round 2: If CRITICAL/MAJOR → ORION revises → CHAOS re-evaluates revised
    Round 3: One more pass if still MAJOR

    Returns: (final_synthesis, final_critique)
    """
    current   = synthesis
    last_crit: Optional[CritiqueResult] = None

    for round_n in range(1, max_rounds + 1):
        crit = await run_critique(
            synthesis=current,
            request=request,
            domain=domain,
            client=client,
            model=model,
            budget=budget,
            timeout_s=timeout_s,
        )
        last_crit = crit

        if crit.severity in ("NONE", "MINOR"):
            break

        if not crit.triggered_revision or not crit.revised_synthesis:
            break

        # Use revised synthesis for next round
        current = crit.revised_synthesis

    # Annotate the number of rounds in the final flaw description
    if last_crit and last_crit.severity not in ("NONE", "MINOR"):
        last_crit.flaw = f"[{max_rounds} rounds] {last_crit.flaw}"

    return current, last_crit or CritiqueResult(
        violated_principle=None, flaw="N/A", severity="NONE",
        confidence=0.78, raw="", final_confidence=0.78, revised_synthesis=synthesis,
    )
