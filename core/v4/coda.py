"""v4 — Coda with re-entrant verification and consistency checking"""
from __future__ import annotations
import re
from dataclasses import dataclass

from .types  import HiddenState, CodaOutput, BeamState
from .config import MythosCognitiveConfig, VERSION
from .prelude import PreludeOutput


def _check_consistency(h: HiddenState) -> list[str]:
    """Detect cross-loop contradictions in agent recommendations."""
    flags: list[str] = []
    if len(h.loop_history) < 2:
        return flags

    # Collect conclusions per agent
    agent_conclusions: dict[str, list[str]] = {}
    for loop in h.loop_history:
        for c in loop.contributions:
            if c.key_insight:
                agent_conclusions.setdefault(c.agent, []).append(c.key_insight.lower())

    reversal_pairs = [("avoid","use"),("don't","should"),("remove","add"),
                      ("never","always"),("simple","complex")]
    for agent, insights in agent_conclusions.items():
        if len(insights) < 2:
            continue
        first, last = insights[0], insights[-1]
        for neg, pos in reversal_pairs:
            if neg in first and pos in last:
                flags.append(f"{agent} conclusion reversed between loop 1 and {h.loop_depth}")
                break
    return flags[:3]


def _simulate_risks(
    domain: str,
    conflicts: list[tuple[str, str]],
    h: HiddenState,
    p: PreludeOutput,
) -> list[str]:
    risks: list[str] = []
    domain_risks = {
        "deploy":       ["rollback path undefined","zero-downtime not guaranteed"],
        "security":     ["unreviewed attack surface","token exposure possible"],
        "architecture": ["breaking change in public API","migration path unclear"],
        "data":         ["irreversible migration","data loss on rollback"],
        "feature":      ["scope creep likely","mobile breakpoint untested"],
        "bug":          ["regression in adjacent component possible"],
        "performance":  ["bundle size delta not measured","cache invalidation needed"],
    }
    risks.extend(domain_risks.get(domain, []))
    for a, b in conflicts:
        risks.append(f"tension {a}↔{b} — review debate synthesis before shipping")
    if h.avg_quality < 0.60:
        risks.append(f"low EMA quality ({h.avg_quality:.2f}) — consider extra human review")
    if h.loop_depth >= 10:
        risks.append(f"deep reasoning required (T={h.loop_depth}) — test thoroughly")
    if p.ambiguity > 0.5:
        risks.append(f"ambiguity {p.ambiguity:.0%} — spec may be incomplete")
    if h.consistency_flags:
        risks.append(f"consistency issues detected: {h.consistency_flags[0]}")
    return risks if risks else ["no critical risks detected"]


class Coda:
    def synthesize(
        self,
        beams:   list[BeamState],
        prelude: PreludeOutput,
        cfg:     MythosCognitiveConfig,
        reentry_count: int = 0,
    ) -> tuple[CodaOutput, bool]:
        """
        Returns (CodaOutput, needs_reentry).
        needs_reentry = True if critical validation failed AND reentry_count < max.
        """
        # Select best beam
        active = [b for b in beams if b.active]
        best   = max(active, key=lambda b: b.h.confidence * 0.6 + b.score * 0.4) if active else beams[0]
        h      = best.h
        domain = prelude.domain

        # Validation passes
        passes  = cfg.domain_validation.get(domain, ["typescript","integration","semantic"])
        results: dict[str, bool] = {}
        for p_name in passes:
            # Heuristic validation: pass is "passed" unless we have specific failure signals
            if p_name == "regression" and any("regression" in r for loop in h.loop_history
                                              for c in loop.contributions for r in c.risks):
                results[p_name] = False
            elif p_name == "security" and domain == "security" and h.avg_quality < 0.55:
                results[p_name] = False
            else:
                results[p_name] = True

        # Check if critical passes failed
        critical = {"typescript","regression","security","integration","migration_safety"}
        failed_critical = [p for p, ok in results.items() if not ok and p in critical]
        needs_reentry = bool(failed_critical) and reentry_count < cfg.max_reentry_cycles

        # Collect all data
        all_agents = sorted({
            c.agent for loop in h.loop_history for c in loop.contributions
            if "circuit_open" not in c.flags
        })
        all_conflicts: list[tuple[str, str]] = []
        for loop in h.loop_history:
            for pair in loop.conflicts:
                if pair not in all_conflicts:
                    all_conflicts.append(pair)

        debates = [
            f"{loop.debate.agent_a}↔{loop.debate.agent_b}: {loop.debate.resolution}"
            for loop in h.loop_history if loop.debate
        ][:3]

        meta_summary = ""
        all_meta = [loop.meta for loop in h.loop_history if loop.meta]
        if all_meta:
            last_meta = all_meta[-1]
            issues = []
            if last_meta.circular_detected:  issues.append("circular reasoning detected")
            if last_meta.drift_detected:     issues.append("topic drift detected")
            if last_meta.inconsistencies:    issues.append(f"{len(last_meta.inconsistencies)} inconsistencies")
            meta_summary = (f"Recommendation: {last_meta.recommendation}. " +
                            "; ".join(issues)) if issues else f"Recommendation: {last_meta.recommendation}"

        # Consistency check
        h.consistency_flags = _check_consistency(h)

        # Risks
        risks = _simulate_risks(domain, all_conflicts, h, prelude)
        if failed_critical:
            risks.insert(0, f"CRITICAL: {failed_critical} validation failed — re-entering core")

        wer = max(0.0, (1.0 - h.confidence) * 0.25 + (1.0 - h.avg_quality) * 0.10)
        status = ("validated" if h.confidence >= 0.95 and not failed_critical else
                  "partial"   if h.confidence >= 0.70 else "low_confidence")

        return CodaOutput(
            status=status,
            loops_run=h.loop_depth,
            reentry_cycles=reentry_count,
            final_confidence=round(h.confidence, 4),
            avg_quality=round(h.avg_quality, 4),
            agents_activated=all_agents,
            domain=domain,
            secondary_domains=prelude.secondary_domains,
            validation_passes=passes,
            validation_results=results,
            conflicts_resolved=all_conflicts,
            debate_summaries=debates,
            meta_summary=meta_summary,
            workspace_final=h.workspace.to_context_str(),
            digital_twin_risks=risks,
            response_error_rate=round(wer, 4),
            tokens_used=h.token_budget_used,
            early_exit=h.loop_depth == 0,
            consistency_flags=h.consistency_flags,
        ), needs_reentry
