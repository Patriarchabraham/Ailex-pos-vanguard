"""
AILEX v6 — integration_layer.py
P-FIT: Parieto-Frontal Integration Theory (Jung & Haier, 2007).
Intelligence arises from INTEGRATION between regions, not individual performance.

Parietal = data/pattern recognition (what is the information?)
Frontal  = executive planning (what do we DO with it?)

Applied to AILEX:
- Parietal agents: DARA, VEGA, NEWTON, LOGOS (information analysis)
- Frontal agents: ARIA, TITAN, MINERVA, DEX (action/execution planning)
- Integration layer synthesises both streams explicitly before ORION

This is different from ORION synthesis: it's a structured two-stream merge
that forces explicit reconciliation of analysis vs action.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


# P-FIT stream assignments based on neuroscience roles
PARIETAL_AGENTS = {
    "NEWTON",  # data analysis, formal reasoning
    "VEGA",    # analytics, metrics, evidence
    "LOGOS",   # logical structure
    "QUINN",   # quality analysis (what's wrong)
    "DARA",    # data architecture
    "ZARA",    # risk identification
    "DARWIN",  # pattern observation
}

FRONTAL_AGENTS = {
    "ARIA",     # architecture decisions (executive planning)
    "DEX",      # implementation (execution)
    "TITAN",    # strategic direction
    "MINERVA",  # decision-making
    "FELIX",    # operational execution
    "CAESAR",   # delivery planning
    "NOVA",     # product direction
}


@dataclass
class IntegrationOutput:
    parietal_summary:  str      # what the data says
    frontal_summary:   str      # what to do about it
    tension_points:    List[str]  # where analysis conflicts with action
    synthesis:         str      # integrated understanding
    integration_score: float   # 0-1 how well the streams integrated


class PFITIntegrationLayer:
    """
    Explicit two-stream integration: analysis vs action.
    Forces AILEX to separate 'what is true' from 'what to do'
    before synthesising — mirrors how high-IQ brains actually process.
    """

    def integrate(
        self,
        contribs: List[Any],
        domain:   str,
        request:  str,
    ) -> IntegrationOutput:
        """Integrate parietal (analysis) and frontal (action) streams."""

        # Separate agents into streams
        parietal_contribs = [c for c in contribs if c.agent in PARIETAL_AGENTS]
        frontal_contribs  = [c for c in contribs if c.agent in FRONTAL_AGENTS]

        # If streams are imbalanced, redistribute by confidence
        if not parietal_contribs:
            # Use lower-confidence contribs as "analysis"
            sorted_c = sorted(contribs, key=lambda c: c.confidence)
            parietal_contribs = sorted_c[:len(contribs)//2]
        if not frontal_contribs:
            sorted_c = sorted(contribs, key=lambda c: c.confidence, reverse=True)
            frontal_contribs = sorted_c[:len(contribs)//2]

        parietal_summary = self._summarise_stream(parietal_contribs, "analysis")
        frontal_summary  = self._summarise_stream(frontal_contribs, "action")

        # Find tensions: where analysis contradicts action
        tensions = self._find_tensions(parietal_summary, frontal_summary)

        # Integration synthesis
        synthesis = self._synthesise(
            request, parietal_summary, frontal_summary, tensions, domain
        )

        score = self._integration_score(
            parietal_contribs, frontal_contribs, tensions
        )

        return IntegrationOutput(
            parietal_summary=parietal_summary,
            frontal_summary=frontal_summary,
            tension_points=tensions,
            synthesis=synthesis,
            integration_score=score,
        )

    def _summarise_stream(self, contribs: List[Any], stream_type: str) -> str:
        if not contribs:
            return f"[No {stream_type} agents active]"
        lines = [f"Stream: {stream_type.upper()}"]
        for c in contribs:
            # Extract key sentence from each contribution
            sentences = [s.strip() for s in c.signal.split(".")
                         if len(s.strip()) > 20][:2]
            if sentences:
                lines.append(f"  {c.agent}: {sentences[0]}")
        return "\n".join(lines)

    def _find_tensions(self, parietal: str, frontal: str) -> List[str]:
        """Identify where analysis and action streams disagree."""
        tensions: List[str] = []

        tension_patterns = [
            ("risk", "implement",     "Analysis flags risk but action plan proceeds"),
            ("complex", "simple",     "Analysis shows complexity, action assumes simplicity"),
            ("performance", "feature","Performance analysis may conflict with feature scope"),
            ("security", "speed",     "Security requirements may conflict with speed goals"),
            ("test", "deploy",        "Testing completeness vs deployment urgency"),
        ]

        p_low = parietal.lower()
        f_low = frontal.lower()

        for p_kw, f_kw, description in tension_patterns:
            if p_kw in p_low and f_kw in f_low:
                tensions.append(description)

        return tensions[:4]

    def _synthesise(
        self,
        request:  str,
        parietal: str,
        frontal:  str,
        tensions: List[str],
        domain:   str,
    ) -> str:
        tension_str = (
            "\nTensions to resolve:\n" + "\n".join(f"  - {t}" for t in tensions)
            if tensions else ""
        )
        return (
            f"P-FIT Integration [{domain}]\n"
            f"Request: {request[:80]}\n\n"
            f"{parietal}\n\n"
            f"{frontal}"
            f"{tension_str}"
        )

    def _integration_score(
        self,
        parietal: List[Any],
        frontal:  List[Any],
        tensions: List[str],
    ) -> float:
        """Higher score = better integration between streams."""
        balance = 1.0 - abs(len(parietal) - len(frontal)) / max(1, len(parietal) + len(frontal))
        tension_penalty = len(tensions) * 0.1
        return round(max(0.1, min(1.0, balance - tension_penalty)), 3)

    def format(self, out: IntegrationOutput) -> str:
        lines = [
            f"P-FIT Integration Score: {out.integration_score:.0%}",
            f"\nPARIETAL (analysis):\n{out.parietal_summary}",
            f"\nFRONTAL (action):\n{out.frontal_summary}",
        ]
        if out.tension_points:
            lines.append("\nTENSIONS:")
            for t in out.tension_points:
                lines.append(f"  ⚡ {t}")
        return "\n".join(lines)
