"""AILEX-MYTHOS v6 — coda.py"""
from __future__ import annotations
from typing import Any, List, Optional
from .config  import VERSION, MythosCognitiveConfig
from .routing import HiddenState
from .types   import CodaOutput, CritiqueResult, PreludeOutput


class Coda:
    def synthesize(self, h: HiddenState, prelude: PreludeOutput,
                   cfg: MythosCognitiveConfig, real_api: bool = False,
                   critique: Optional[CritiqueResult] = None) -> CodaOutput:
        domain  = prelude.domain
        passes  = cfg.domain_validation.get(domain, ["integration","semantic"])
        all_ags = sorted({c.agent for lp in h.loop_history for c in lp.contributions
                          if "circuit_open" not in c.flags})
        all_conflicts: List[Any] = []
        for lp in h.loop_history:
            for pair in lp.conflicts:
                if pair not in all_conflicts:
                    all_conflicts.append(pair)
        arbitrations = [lp.arbitration for lp in h.loop_history if lp.arbitration]
        risks = self._risks(domain, all_conflicts, h, prelude, critique)
        wer   = max(0.0, (1.0 - h.confidence) * 0.25 + (1.0 - h.avg_quality) * 0.10)

        # Count specialists
        specialists_run = sum(
            len(c.specialists) for lp in h.loop_history for c in lp.contributions
        )
        # Neural layers used
        neural_layers: List[str] = []
        for lp in h.loop_history:
            neural_layers.extend(lp.neural_insights.get("active_layers", []))
        neural_layers = sorted(set(neural_layers))

        return CodaOutput(
            status="validated" if h.confidence >= 0.95 else "partial" if h.confidence >= 0.70 else "low_confidence",
            loops_run=h.loop_depth, final_confidence=round(h.confidence, 4),
            avg_quality=round(h.avg_quality, 4), agents_activated=all_ags,
            domain=domain, secondary_domains=prelude.secondary_domains,
            validation_passes=passes, conflicts_resolved=all_conflicts,
            arbitrations=arbitrations, impact_simulated=True,
            digital_twin_risks=risks, response_error_rate=round(wer, 4),
            tokens_used=h.token_budget_used, early_exit=h.loop_depth == 0,
            real_api=real_api, version=VERSION, critique=critique,
            specialists_run=specialists_run, neural_layers_used=neural_layers,
        )

    def _risks(self, domain: str, conflicts: List[Any], h: HiddenState,
               prelude: PreludeOutput, critique: Optional[CritiqueResult]) -> List[str]:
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
            risks.append(f"low avg loop quality ({h.avg_quality:.2f})")
        if h.loop_depth >= 10:
            risks.append(f"deep reasoning T={h.loop_depth} — test thoroughly")
        if prelude.ambiguity > 0.5:
            risks.append(f"ambiguity {prelude.ambiguity:.0%} — spec may be incomplete")
        if critique and critique.severity in ("CRITICAL","MAJOR"):
            risks.append(f"CHAOS flagged {critique.severity}: {critique.flaw[:80]}")
        # Neural cascade risks
        pre = h.neural_context.get("pre", {})
        for cr in pre.get("cascade_risks", [])[:2]:
            risks.append(f"Neural L11: {cr}")
        return risks if risks else ["no critical risks detected"]
