"""AILEX-MYTHOS v5 — config"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal

VERSION = "5.0.0"
OutputFmt = Literal["full","concise","json","trace_only","debate_only","plan_only"]

@dataclass
class MythosCognitiveConfig:
    # Core
    max_loop_iters:           int   = 16
    act_threshold:            float = 0.99
    n_experts_per_tok:        int   = 3
    lora_rank:                int   = 16
    injection_decay_rate:     float = 3.0
    min_loops:                int   = 1
    extreme_ambiguity_exit:   float = 0.95

    # Beam
    beam_width:               int   = 3
    beam_prune_after:         int   = 3
    beam_collapse_at_phase:   str   = "refinement"

    # Working Memory
    working_memory_capacity:  int   = 7

    # Debate
    debate_rounds:            int   = 2
    debate_min_gap:           float = 0.10   # only debate if |conf_a - conf_b| < this

    # Meta-cognition
    meta_every_n:             int   = 3
    circular_threshold:       int   = 3

    # Re-entry  (FIX-4: proper validation thresholds)
    max_reentry:              int   = 2
    reentry_quality_threshold: float = 0.50  # only re-enter if quality < this

    # LLM
    agent_model:              str   = "claude-haiku-4-5-20251001"
    meta_model:               str   = "claude-sonnet-4-6"
    max_tokens_agent:         int   = 250
    max_tokens_meta:          int   = 450
    token_budget:             int   = 150_000
    loop_timeout_s:           float = 60.0
    use_prompt_cache:         bool  = True   # FIX-6

    # Tools
    allow_file_read:          bool  = True   # FIX-14
    allow_command_exec:       bool  = False  # FIX-14: disabled by default, user enables
    max_file_read_lines:      int   = 80

    # Streaming  (FIX-11)
    enable_streaming:         bool  = True

    # Domain curves (sigmoid midpoint, steepness)
    domain_curves: dict = field(default_factory=lambda: {
        "code":          (3.5, 1.2),
        "bug":           (2.5, 1.5),
        "feature":       (5.0, 1.0),
        "architecture":  (7.0, 0.8),
        "design":        (4.0, 1.1),
        "deploy":        (3.0, 1.4),
        "data":          (4.5, 1.0),
        "strategy":      (6.0, 0.9),
        "performance":   (4.0, 1.2),
        "security":      (5.5, 1.0),
        "testing":       (3.5, 1.3),
        "refactor":      (5.0, 1.0),
        "documentation": (2.0, 2.0),
        "mobile":        (4.0, 1.1),
        "vague":         (9.0, 0.6),
    })

    domain_validation: dict = field(default_factory=lambda: {
        "code":          ["typescript", "integration", "style", "semantic"],
        "bug":           ["root_cause_identified", "fix_scoped", "regression_assessed"],
        "feature":       ["typescript", "integration", "style", "mobile", "semantic"],
        "architecture":  ["integration", "semantic", "scalability", "security"],
        "design":        ["style", "mobile", "accessibility", "semantic"],
        "deploy":        ["integration", "security", "rollback"],
        "data":          ["integration", "semantic", "migration_safety"],
        "strategy":      ["semantic", "scope", "feasibility"],
        "performance":   ["integration", "bundle_size", "semantic"],
        "security":      ["security", "semantic", "integration"],
        "testing":       ["typescript", "coverage", "isolation"],
        "refactor":      ["typescript", "integration", "behaviour_preserved"],
        "documentation": ["completeness", "accuracy"],
        "mobile":        ["mobile", "style", "accessibility"],
        "vague":         ["semantic", "scope"],
    })

    def nudge_curve(self, domain: str, delta: float) -> None:
        """FIX-19: real-time curve update from meta-cognition."""
        if domain in self.domain_curves:
            mid, stp = self.domain_curves[domain]
            self.domain_curves[domain] = (max(1.0, round(mid + delta, 2)), stp)
