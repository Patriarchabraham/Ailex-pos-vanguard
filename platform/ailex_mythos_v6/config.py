"""
AILEX-MYTHOS v6.0.0 — config.py
33 agents · 3-tier routing · 8 neural layers · CHAOS critic · hierarchical teams.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, FrozenSet

VERSION = "6.0.0"

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_DB   = os.path.join(BASE_DIR, "session_memory_v5.db")   # reuse v5 DB
MEMORY_JSON = os.path.join(BASE_DIR, "session_memory.json")

# ── 33 Agent Model Tiers ──────────────────────────────────────────────────────
# Each agent routed to the model best suited for its role and cost/speed trade-off

AGENT_MODEL_TIER: Dict[str, str] = {
    # Tier 1 — Opus: complex reasoning, architecture, adversarial
    "DEX":        "claude-opus-4-7",
    "ARIA":       "claude-opus-4-7",
    "TESLA":      "claude-opus-4-7",   # Engineering depth
    "NEWTON":     "claude-opus-4-7",   # Scientific precision
    "CHAOS":      "claude-opus-4-7",   # Constitutional adversary
    # Tier 2 — Sonnet: synthesis, strategy, data, product, cross-domain
    "ORION":      "claude-sonnet-4-6",
    "NOVA":       "claude-sonnet-4-6",
    "DARA":       "claude-sonnet-4-6",
    "FELIX":      "claude-sonnet-4-6",
    "TITAN":      "claude-sonnet-4-6",  # Systems strategy
    "MINERVA":    "claude-sonnet-4-6",  # Strategic intelligence
    "ATLAS":      "claude-sonnet-4-6",  # Infrastructure scale
    "NEXUS":      "claude-sonnet-4-6",  # Integration & coupling
    "VEGA":       "claude-sonnet-4-6",  # Scientific data
    "SAGE":       "claude-sonnet-4-6",  # Philosophical grounding
    "PROMETHEUS": "claude-sonnet-4-6",  # Creative breakthrough
    # Tier 3 — Haiku: fast review, UX, planning, process, risk, comms
    "QUINN":      "claude-haiku-4-5-20251001",
    "UMA":        "claude-haiku-4-5-20251001",
    "KAI":        "claude-haiku-4-5-20251001",
    "RIVER":      "claude-haiku-4-5-20251001",
    "ZARA":       "claude-haiku-4-5-20251001",
    "MUSE":       "claude-haiku-4-5-20251001",  # Creative/UX
    "AURORA":     "claude-haiku-4-5-20251001",  # Visual design
    "ECHO":       "claude-haiku-4-5-20251001",  # Communication clarity
    "DARWIN":     "claude-haiku-4-5-20251001",  # Evolutionary/iterative
    "PYTHIA":     "claude-haiku-4-5-20251001",  # Predictive analysis
    "CAESAR":     "claude-haiku-4-5-20251001",  # Execution & delivery
    "MERCURY":    "claude-haiku-4-5-20251001",  # Speed & agility
    "GAIA":       "claude-haiku-4-5-20251001",  # System health/ecology
    "LOGOS":      "claude-haiku-4-5-20251001",  # Logic & correctness
    "SOCRATES":   "claude-haiku-4-5-20251001",  # Critical questioning
    "SPINOZA":    "claude-haiku-4-5-20251001",  # First principles
    "HEGEL":      "claude-haiku-4-5-20251001",  # Dialectical synthesis
}

# Dynamic model routing — downgrade for simple tasks
SIMPLE_DOMAIN_TIERS: Dict[str, str] = {
    "documentation": "haiku",
    "refactor":      "sonnet",
}

def get_model_for_agent(agent: str, domain: str = "", complexity: float = 0.5) -> str:
    """Downgrade model tier for simple/fast tasks to reduce cost."""
    base = AGENT_MODEL_TIER.get(agent, "claude-sonnet-4-6")
    if complexity < 0.3 and domain in SIMPLE_DOMAIN_TIERS:
        tier = SIMPLE_DOMAIN_TIERS[domain]
        if "opus" in base and tier == "sonnet":
            return "claude-sonnet-4-6"
        if tier == "haiku":
            return "claude-haiku-4-5-20251001"
    return base


USE_THINKING_DOMAINS: FrozenSet[str] = frozenset({
    "architecture", "security", "strategy", "data", "vague", "feature",
})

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

# ── Hierarchical specialist definitions ──────────────────────────────────────
# Each lead agent spawns 2 ultra-focused specialists — run in parallel
SPECIALIST_DEFS: Dict[str, list] = {
    "DEX":   [
        ("DEX-IMPL",  "Focus ONLY on concrete implementation. Exact code patterns, TypeScript types, React hooks. Ignore architecture."),
        ("DEX-PERF",  "Focus ONLY on performance: bundle size, render cycles, memory, caching. Ignore correctness."),
    ],
    "ARIA":  [
        ("ARIA-STRUCT",  "Focus ONLY on structural design: module boundaries, coupling, interfaces. Ignore implementation."),
        ("ARIA-SCALE",   "Focus ONLY on scalability: load, concurrency, data volume, future growth. Ignore current state."),
    ],
    "QUINN": [
        ("QUINN-UNIT",   "Focus ONLY on unit tests: edge cases, boundaries, mocks, coverage gaps."),
        ("QUINN-INTEG",  "Focus ONLY on integration tests: contract violations, API mismatches, regression risk."),
    ],
    "UMA":   [
        ("UMA-VISUAL",   "Focus ONLY on visual design: spacing, contrast, typography, animation, polish."),
        ("UMA-ACCESS",   "Focus ONLY on accessibility: WCAG, keyboard, screen reader, color blindness."),
    ],
    "NOVA":  [
        ("NOVA-SCOPE",   "Focus ONLY on scope: what MUST ship, what MUST NOT ship, MVP boundary."),
        ("NOVA-VALUE",   "Focus ONLY on user value: pain removed, delight added, business impact."),
    ],
    "KAI":   [
        ("KAI-RISK",     "Focus ONLY on risks: what can go wrong, probability, mitigation cost."),
        ("KAI-TRADE",    "Focus ONLY on trade-offs: build vs buy, now vs later, depth vs breadth."),
    ],
    "FELIX": [
        ("FELIX-DEPLOY", "Focus ONLY on deployment: CI/CD, rollout strategy, zero-downtime, env vars."),
        ("FELIX-OBS",    "Focus ONLY on observability: logs, metrics, alerts, dashboards, tracing."),
    ],
    "DARA":  [
        ("DARA-SCHEMA",  "Focus ONLY on schema design: normalization, indexes, constraints, migrations."),
        ("DARA-QUERY",   "Focus ONLY on query performance: N+1, indexes, explain plans, caching."),
    ],
    "ZARA":  [
        ("ZARA-BLIND",   "Focus ONLY on blind spots: what is everyone assuming that might be wrong?"),
        ("ZARA-DEPEND",  "Focus ONLY on hidden dependencies: what breaks downstream if this changes?"),
    ],
    "TESLA": [
        ("TESLA-INNOV",  "Focus ONLY on engineering innovation: better patterns, newer approaches, paradigm shifts."),
        ("TESLA-OPTIM",  "Focus ONLY on radical optimization: 10x improvements, not 10%."),
    ],
    "CHAOS": [],  # Chaos runs after ORION — no specialists
}


@dataclass
class MythosCognitiveConfig:
    max_loop_iters:          int   = 16
    act_threshold:           float = 0.99
    n_experts_per_tok:       int   = 5      # v6: more agents per loop
    full_parallel:           bool  = True   # v6: ALL relevant agents, not top-K cap
    use_hierarchical_teams:  bool  = True   # v6: lead + 2 specialists per agent
    use_neural_layers:       bool  = True   # v6: 8 neuroscience layers
    use_constitutional:      bool  = True   # v6: CHAOS critic post-synthesis
    constitutional_rounds:   int   = 3      # Max CHAOS→ORION revision rounds
    lora_rank:               int   = 16
    injection_decay_rate:    float = 3.0
    backtrack_on_regression: bool  = True
    min_loops:               int   = 1
    extreme_ambiguity_exit:  float = 0.95
    token_budget:            int   = 200_000  # v6: much larger budget
    loop_timeout_s:          float = 90.0
    use_tool_use:            bool  = True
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
        "code":          ["typescript", "integration", "style", "semantic", "performance"],
        "bug":           ["typescript", "regression", "root_cause", "semantic"],
        "feature":       ["typescript", "integration", "style", "mobile", "semantic", "scope"],
        "architecture":  ["integration", "semantic", "scalability", "security", "coupling"],
        "design":        ["style", "mobile", "accessibility", "semantic", "consistency"],
        "deploy":        ["integration", "security", "rollback", "observability"],
        "data":          ["integration", "semantic", "migration_safety", "query_perf"],
        "strategy":      ["semantic", "scope", "feasibility", "trade_offs"],
        "performance":   ["integration", "bundle_size", "semantic", "measurement"],
        "security":      ["security", "semantic", "integration", "threat_model"],
        "testing":       ["typescript", "regression", "coverage", "contract"],
        "refactor":      ["typescript", "integration", "regression", "coupling"],
        "documentation": ["semantic", "completeness", "accuracy"],
        "mobile":        ["mobile", "style", "accessibility", "touch"],
        "vague":         ["typescript", "integration", "style", "semantic", "scope"],
    })
