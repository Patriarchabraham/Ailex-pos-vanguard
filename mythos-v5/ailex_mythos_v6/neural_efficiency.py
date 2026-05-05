"""
AILEX v6 — neural_efficiency.py
Neural Efficiency Principle (Haier et al.): smarter systems do LESS, not more.
High-intelligence brains show REDUCED activation during complex tasks.

Applied to AILEX:
- Actively prune low-confidence agents mid-loop
- Abort early when signal-to-noise is poor
- Concentrate compute on high-value signals only
- Measure and optimise efficiency ratio (output quality / compute used)

This is the opposite of "add more agents" — it's strategic reduction.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class EfficiencyMetrics:
    quality_per_token:  float    # output quality / tokens consumed
    active_agents:      int      # agents that contributed meaningfully
    pruned_agents:      int      # agents cut for low signal
    compute_ratio:      float    # actual / theoretical max compute
    efficiency_grade:   str      # A-F (A = most efficient)
    signal_noise:       float    # signal strength vs noise level


class NeuralEfficiencyOptimiser:
    """
    Implements neural efficiency: cut weak signals, concentrate on strong ones.
    A AILEX that uses 60% of compute with 95% confidence is SMARTER than
    one that uses 100% compute for 95% confidence.
    """

    # Agent contributions below this threshold are pruned
    PRUNE_THRESHOLD   = 0.35
    # If top-3 agents agree above this, skip remaining
    EARLY_CONSENSUS   = 0.92
    # Signal-to-noise: ratio of meaningful to total output chars
    SNR_KEYWORDS = ["because", "therefore", "specifically", "the root", "evidence",
                    "however", "critical", "recommend", "implement", "avoid",
                    "risk", "solution", "fix", "pattern", "approach"]

    def prune_contributions(
        self,
        contribs: List[Any],
        domain:   str,
    ) -> Tuple[List[Any], List[str]]:
        """
        Remove low-value agent contributions.
        Returns (kept, pruned_names).
        Biology: lateral inhibition — strong signals suppress weak ones.
        """
        if not contribs:
            return contribs, []

        pruned: List[str] = []
        kept:   List[Any] = []

        # Always keep ORION and lead agents
        protected = {"ORION"}
        from ailex_mythos_v6.agents import DOMAIN_AFFINITY
        primary = set(DOMAIN_AFFINITY.get(domain, [])[:2])
        protected |= primary

        for c in contribs:
            if c.agent in protected:
                kept.append(c)
                continue
            snr = self._signal_noise_ratio(c.signal)
            if c.confidence < self.PRUNE_THRESHOLD or snr < 0.1:
                pruned.append(c.agent)
            else:
                kept.append(c)

        return kept, pruned

    def check_early_consensus(self, contribs: List[Any]) -> bool:
        """
        If top agents strongly agree, skip remaining computation.
        Biology: efficient brains halt processing early when confident.
        """
        if len(contribs) < 3:
            return False
        top3_conf = sorted([c.confidence for c in contribs], reverse=True)[:3]
        avg_conf  = sum(top3_conf) / 3
        variance  = sum((c - avg_conf) ** 2 for c in top3_conf) / 3
        # High confidence + low variance = strong consensus
        return avg_conf >= self.EARLY_CONSENSUS and variance < 0.01

    def compute_efficiency(
        self,
        contribs:     List[Any],
        tokens_used:  int,
        quality:      float,
        pruned_count: int,
    ) -> EfficiencyMetrics:
        """Measure how efficiently AILEX used its compute budget."""
        qpt = quality / max(1, tokens_used / 1000)   # quality per K tokens
        snr = sum(self._signal_noise_ratio(c.signal) for c in contribs) / max(1, len(contribs))

        # Efficiency grade: A if high quality with few tokens
        if qpt > 0.5 and pruned_count > 0:     grade = "A"
        elif qpt > 0.3:                          grade = "B"
        elif qpt > 0.2:                          grade = "C"
        elif qpt > 0.1:                          grade = "D"
        else:                                    grade = "F"

        max_agents = len(contribs) + pruned_count
        compute_ratio = len(contribs) / max(1, max_agents)

        return EfficiencyMetrics(
            quality_per_token=round(qpt, 4),
            active_agents=len(contribs),
            pruned_agents=pruned_count,
            compute_ratio=round(compute_ratio, 3),
            efficiency_grade=grade,
            signal_noise=round(snr, 3),
        )

    def optimise_token_budget(self, domain: str, h: Any, base: int) -> int:
        """
        Reduce token budget for agents when confidence is already high.
        Biology: efficient brain reduces activation as task becomes familiar.
        """
        familiarity = min(1.0, getattr(h, "_ema_quality", 0.5) / 0.7)
        confidence  = getattr(h, "confidence", 0.0)
        # If already confident, reduce budget for specialists
        reduction = familiarity * confidence * 0.4   # up to 40% reduction
        return max(1000, int(base * (1 - reduction)))

    def _signal_noise_ratio(self, text: str) -> float:
        """Estimate meaningful content ratio in agent output."""
        if not text or len(text) < 10:
            return 0.0
        words     = text.lower().split()
        signal    = sum(1 for w in words if any(kw in w for kw in self.SNR_KEYWORDS))
        filler    = sum(1 for w in words if w in
                        {"the", "a", "is", "it", "this", "that", "and", "or", "but"})
        total     = max(1, len(words))
        return min(1.0, (signal * 3 + (total - filler)) / (total * 2))
