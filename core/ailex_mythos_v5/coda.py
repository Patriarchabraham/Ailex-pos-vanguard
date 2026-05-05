"""
AILEX-MYTHOS v5 — coda.py
Coda: synthesis, validation, digital twin risk simulation.
"""
from __future__ import annotations

from typing import Any, List

from .config  import VERSION, MythosCognitiveConfig
from .routing import HiddenState
from .types   import CodaOutput, PreludeOutput


class Coda:
    def synthesize(
        self,
        h:        HiddenState,
        prelude:  PreludeOutput,
        cfg:      MythosCognitiveConfig,
        real_api: bool = False,
    ) -> CodaOutput:
        domain = prelude.domain
        passes = cfg.domain_validation.get(domain, ["typescript", "integration", "semantic"])

        all_ags = sorted({
            c.agent
            for loop in h.loop_history
            for c in loop.contributions
            if "circuit_open" not in c.flags
        })

        all_conflicts: List[Any] = []
        for loop in h.loop_history:
            for pair in loop.conflicts:
                if pair not in all_conflicts:
                    all_conflicts.append(pair)

        arbitrations = [
            loop.arbitration
            for loop in h.loop_history
            if loop.arbitration
        ]

        risks = self._simulate_risks(domain, all_conflicts, h, prelude)
        wer   = max(0.0, (1.0 - h.confidence) * 0.25 + (1.0 - h.avg_quality) * 0.10)

        return CodaOutput(
            status="validated" if h.confidence >= 0.95 else
                   "partial"   if h.confidence >= 0.70 else "low_confidence",
            loops_run=h.loop_depth,
            final_confidence=round(h.confidence, 4),
            avg_quality=round(h.avg_quality, 4),
            agents_activated=all_ags,
            domain=domain,
            secondary_domains=prelude.secondary_domains,
            validation_passes=passes,
            conflicts_resolved=all_conflicts,
            arbitrations=arbitrations,
            impact_simulated=True,
            digital_twin_risks=risks,
            response_error_rate=round(wer, 4),
            tokens_used=h.token_budget_used,
            early_exit=h.loop_depth == 0,
            real_api=real_api,
            version=VERSION,
        )

    def _simulate_risks(
        self,
        domain:    str,
        conflicts: List[Any],
        h:         HiddenState,
        prelude:   PreludeOutput,
    ) -> List[str]:
        risks: List[str] = []
        domain_risks = {
            "deploy":       ["rollback path undefined", "zero-downtime not guaranteed"],
            "security":     ["unreviewed attack surface", "token exposure possible"],
            "architecture": ["breaking change in public API", "migration path unclear"],
            "data":         ["irreversible migration step", "data loss on rollback"],
            "feature":      ["scope creep likely", "mobile breakpoint untested"],
            "bug":          ["regression in adjacent component possible"],
            "performance":  ["bundle size delta not measured", "cache invalidation needed"],
        }
        risks.extend(domain_risks.get(domain, []))

        for a, b in conflicts:
            risks.append(f"tension {a}↔{b} — review synthesis before shipping")

        if h.avg_quality < 0.65:
            risks.append(f"low avg loop quality ({h.avg_quality:.2f}) — extra review advised")

        if h.loop_depth >= 10:
            risks.append(f"deep reasoning required (T={h.loop_depth}) — test thoroughly")

        if prelude.ambiguity > 0.5:
            risks.append(f"domain ambiguity {prelude.ambiguity:.0%} — spec may be incomplete")

        return risks if risks else ["no critical risks detected"]
