"""v4 — Configuration"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal

VERSION = "4.0.0"

OutputFmt = Literal["full", "concise", "json", "trace_only", "debate_only"]

@dataclass
class MythosCognitiveConfig:
    # ── Recurrent Core ─────────────────────────────────────────────
    max_loop_iters:           int   = 16
    act_threshold:            float = 0.99
    n_experts_per_tok:        int   = 3
    lora_rank:                int   = 16
    injection_decay_rate:     float = 3.0
    min_loops:                int   = 1
    extreme_ambiguity_exit:   float = 0.95

    # ── Beam Search ────────────────────────────────────────────────
    beam_width:               int   = 3      # K trajectories
    beam_prune_after:         int   = 3      # prune after this many loops
    beam_collapse_at_mode:    str   = "refinement"  # collapse beams here

    # ── Working Memory ─────────────────────────────────────────────
    working_memory_capacity:  int   = 7      # Miller's 7±2

    # ── Debate ─────────────────────────────────────────────────────
    debate_rounds:            int   = 2
    debate_min_confidence_gap: float = 0.15  # only debate if gap > this

    # ── Meta-Cognition ─────────────────────────────────────────────
    meta_cognition_every_n:   int   = 3      # run meta-check every N loops
    circular_threshold:       int   = 3      # loops with same conclusions = circular

    # ── Re-entrant Verification ────────────────────────────────────
    max_reentry_cycles:       int   = 2      # max times Coda can re-enter Core

    # ── LLM ────────────────────────────────────────────────────────
    agent_model:              str   = "claude-haiku-4-5-20251001"
    meta_model:               str   = "claude-sonnet-4-6"
    max_tokens_per_agent:     int   = 200
    max_tokens_meta:          int   = 400
    token_budget:             int   = 100_000
    loop_timeout_s:           float = 45.0

    # ── Domain curves (sigmoid midpoint, steepness) ────────────────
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

    # ── Domain validation passes ───────────────────────────────────
    domain_validation: dict = field(default_factory=lambda: {
        "code":          ["typescript", "integration", "style", "semantic"],
        "bug":           ["typescript", "regression", "semantic"],
        "feature":       ["typescript", "integration", "style", "mobile", "semantic"],
        "architecture":  ["integration", "semantic", "scalability", "security"],
        "design":        ["style", "mobile", "accessibility", "semantic"],
        "deploy":        ["integration", "security", "rollback"],
        "data":          ["integration", "semantic", "migration_safety"],
        "strategy":      ["semantic", "scope", "feasibility"],
        "performance":   ["integration", "bundle_size", "semantic"],
        "security":      ["security", "semantic", "integration"],
        "testing":       ["typescript", "regression", "coverage"],
        "refactor":      ["typescript", "integration", "regression"],
        "documentation": ["semantic"],
        "mobile":        ["mobile", "style", "accessibility"],
        "vague":         ["typescript", "integration", "style", "semantic"],
    })
