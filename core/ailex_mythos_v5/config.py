"""
AILEX-MYTHOS v5 — config.py
Configuration + tiered model routing per agent.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict

VERSION = "5.0.0"

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_DB   = os.path.join(BASE_DIR, "session_memory_v5.db")
MEMORY_JSON = os.path.join(BASE_DIR, "session_memory.json")

# ── Tiered model routing ─────────────────────────────────────────────────────
# Agents routed to the model best suited for their role and speed/cost tradeoff
AGENT_MODEL_TIER: Dict[str, str] = {
    # Tier 1 — Opus: complex implementation + architecture decisions
    "DEX":   "claude-opus-4-7",
    "ARIA":  "claude-opus-4-7",
    # Tier 2 — Sonnet: synthesis + strategic thinking + data + devops
    "ORION": "claude-sonnet-4-6",
    "NOVA":  "claude-sonnet-4-6",
    "DARA":  "claude-sonnet-4-6",
    "FELIX": "claude-sonnet-4-6",
    # Tier 3 — Haiku: fast review, UX, planning, process, research
    "QUINN": "claude-haiku-4-5-20251001",
    "UMA":   "claude-haiku-4-5-20251001",
    "KAI":   "claude-haiku-4-5-20251001",
    "RIVER": "claude-haiku-4-5-20251001",
    "ZARA":  "claude-haiku-4-5-20251001",
}

# Domains that use extended thinking for deeper reasoning
USE_THINKING_DOMAINS = frozenset({
    "architecture", "security", "strategy", "data", "vague", "feature",
})

# Extended thinking token budgets per domain
THINKING_BUDGET: Dict[str, int] = {
    "architecture":  15000,
    "security":      12000,
    "strategy":      10000,
    "vague":          8000,
    "data":           8000,
    "feature":        6000,
    "performance":    6000,
    "refactor":       5000,
    "code":           4000,
    "bug":            3000,
    "deploy":         3000,
    "design":         3000,
    "testing":        3000,
    "mobile":         3000,
    "documentation":  2000,
}


@dataclass
class MythosCognitiveConfig:
    max_loop_iters:          int   = 16
    act_threshold:           float = 0.99
    n_experts_per_tok:       int   = 3
    lora_rank:               int   = 16
    injection_decay_rate:    float = 3.0
    backtrack_on_regression: bool  = True
    min_loops:               int   = 1
    extreme_ambiguity_exit:  float = 0.95
    token_budget:            int   = 50_000
    loop_timeout_s:          float = 60.0
    use_tool_use:            bool  = True   # v5: structured JSON output from agents
    output_format:           str   = "full"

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
