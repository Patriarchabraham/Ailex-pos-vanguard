"""
AILEX v6 — attentional_gate.py
Attentional bottleneck (Broadbent, Treisman, Kahneman).
Attention is the biggest cognitive bottleneck — limits simultaneous processing.

High-IQ brains are better at:
1. SELECTIVE attention: suppress irrelevant signals
2. SUSTAINED attention: maintain focus over time
3. DIVIDED attention: efficiently share focus when needed
4. EXECUTIVE attention: override automatic responses

Applied to AILEX:
- Gate 1: Relevance filter (is this agent's output on-topic?)
- Gate 2: Novelty filter (does this add NEW information?)
- Gate 3: Confidence gate (is this above noise floor?)
- Gate 4: Redundancy gate (has another agent said this already?)

Only signals that pass ALL 4 gates reach ORION synthesis.
This reduces ORION's cognitive load — it sees only the essentials.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple


@dataclass
class GateResult:
    passed:     bool
    gate:       str    # which gate made the decision
    reason:     str
    confidence: float


class AttentionalGate:
    """
    Four-stage attention filter for agent contributions.
    Inspired by Kahneman's attention as a limited resource.
    Only the most relevant, novel, confident, and non-redundant
    signals pass through to ORION.
    """

    RELEVANCE_THRESHOLD  = 0.15   # min keyword overlap with request
    CONFIDENCE_FLOOR     = 0.40   # absolute minimum confidence
    NOVELTY_THRESHOLD    = 0.70   # max similarity to existing signals (>= = redundant)

    def filter(
        self,
        contribs: List[Any],
        request:  str,
        domain:   str,
    ) -> Tuple[List[Any], List[GateResult]]:
        """
        Filter contributions through all 4 attention gates.
        Returns (passed_contributions, gate_results).
        """
        passed:  List[Any]         = []
        results: List[GateResult]  = []
        seen_signals: List[str]    = []

        # ORION always passes all gates
        for c in contribs:
            if c.agent == "ORION":
                passed.append(c)
                results.append(GateResult(True, "exempt", "ORION always passes", c.confidence))
                continue

            # Gate 1: Relevance
            g1 = self._gate_relevance(c, request, domain)
            if not g1.passed:
                results.append(g1)
                continue

            # Gate 2: Confidence
            g2 = self._gate_confidence(c)
            if not g2.passed:
                results.append(g2)
                continue

            # Gate 3: Novelty (not redundant with existing passed signals)
            g3 = self._gate_novelty(c, seen_signals)
            if not g3.passed:
                results.append(g3)
                continue

            # Gate 4: Error/noise check
            g4 = self._gate_signal_quality(c)
            if not g4.passed:
                results.append(g4)
                continue

            # Passed all gates
            passed.append(c)
            seen_signals.append(c.signal[:300])
            results.append(GateResult(True, "all_passed", "passed 4 gates", c.confidence))

        return passed, results

    def _gate_relevance(self, contrib: Any, request: str, domain: str) -> GateResult:
        """Gate 1: Is this output relevant to the request?"""
        req_words = set(re.findall(r"\w+", request.lower()))
        out_words = set(re.findall(r"\w+", contrib.signal.lower()))
        # Remove stop words
        stops = {"the", "a", "is", "it", "this", "that", "and", "or",
                 "but", "in", "on", "at", "to", "for", "of", "with"}
        req_words -= stops
        overlap = len(req_words & out_words) / max(len(req_words), 1)
        # Domain keyword bonus
        if domain.lower() in contrib.signal.lower():
            overlap = min(1.0, overlap + 0.2)
        passed = overlap >= self.RELEVANCE_THRESHOLD
        return GateResult(
            passed=passed,
            gate="relevance",
            reason=f"relevance={overlap:.2f} (threshold={self.RELEVANCE_THRESHOLD})",
            confidence=overlap,
        )

    def _gate_confidence(self, contrib: Any) -> GateResult:
        """Gate 2: Is this above the noise floor?"""
        # Circuit-open or error signals never pass
        if any(f in contrib.flags for f in ("circuit_open", "timeout", "api_error")):
            return GateResult(False, "confidence", "error flag", 0.0)
        passed = contrib.confidence >= self.CONFIDENCE_FLOOR
        return GateResult(
            passed=passed,
            gate="confidence",
            reason=f"confidence={contrib.confidence:.2f} (floor={self.CONFIDENCE_FLOOR})",
            confidence=contrib.confidence,
        )

    def _gate_novelty(self, contrib: Any, seen: List[str]) -> GateResult:
        """Gate 3: Does this add NEW information?"""
        if not seen:
            return GateResult(True, "novelty", "first signal", contrib.confidence)
        signal_words = set(re.findall(r"\w+", contrib.signal.lower()))
        for prev in seen:
            prev_words = set(re.findall(r"\w+", prev.lower()))
            overlap = len(signal_words & prev_words) / max(len(signal_words | prev_words), 1)
            if overlap >= self.NOVELTY_THRESHOLD:
                return GateResult(
                    False, "novelty",
                    f"too similar to previous signal (overlap={overlap:.2f})",
                    contrib.confidence,
                )
        return GateResult(True, "novelty", f"novel (checked {len(seen)} prior)", contrib.confidence)

    def _gate_signal_quality(self, contrib: Any) -> GateResult:
        """Gate 4: Is this signal coherent, not just noise?"""
        signal = contrib.signal.strip()
        # Reject very short outputs
        if len(signal) < 30:
            return GateResult(False, "quality", "signal too short", 0.0)
        # Reject outputs that are mostly error markers
        error_markers = ["[error", "[timeout", "[circuit", "[failed", "[api error"]
        if any(m in signal.lower() for m in error_markers):
            return GateResult(False, "quality", "error marker in signal", 0.0)
        return GateResult(True, "quality", "signal is coherent", contrib.confidence)

    def attention_report(self, results: List[GateResult]) -> str:
        passed  = sum(1 for r in results if r.passed)
        blocked = sum(1 for r in results if not r.passed)
        lines   = [f"Attention Gate: {passed} passed / {blocked} blocked"]
        by_gate: Dict[str, int] = {}
        for r in results:
            if not r.passed:
                by_gate[r.gate] = by_gate.get(r.gate, 0) + 1
        for gate, count in by_gate.items():
            lines.append(f"  {gate:12s}: blocked {count}")
        return "\n".join(lines)
