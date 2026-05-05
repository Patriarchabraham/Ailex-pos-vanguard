"""v6 — Configuration"""
from __future__ import annotations
from dataclasses import dataclass, field

@dataclass
class V6Config:
    # ACT / loop control
    max_loops:           int   = 12
    act_threshold:       float = 0.992
    min_loops:           int   = 1
    n_experts:           int   = 3
    loop_timeout_s:      float = 90.0
    token_budget:        int   = 120_000

    # Hierarchical teams
    enable_teams:        bool  = True
    specialists_per_lead: int  = 2   # each lead spawns N specialists in parallel

    # Extended thinking budgets (tokens) per domain
    thinking_budget: dict = field(default_factory=lambda: {
        "architecture": 16000,
        "security":     14000,
        "strategy":     12000,
        "vague":        10000,
        "data":         10000,
        "feature":       8000,
        "performance":   7000,
        "refactor":      6000,
        "code":          5000,
        "bug":           4000,
        "deploy":        4000,
        "design":        4000,
        "testing":       4000,
        "mobile":        3000,
        "documentation": 2000,
    })

    # Domains that use extended thinking
    thinking_domains: set = field(default_factory=lambda: {
        "architecture", "security", "strategy", "data",
        "vague", "feature", "performance",
    })

    # Constitutional critic
    enable_critic:       bool  = True
    critic_budget:       int   = 8000   # tokens for CHAOS critique

    # Sigmoid halt curves per domain: (midpoint, steepness)
    domain_curves: dict = field(default_factory=lambda: {
        "code":          (3.0, 1.4),
        "bug":           (2.0, 1.8),
        "feature":       (4.5, 1.1),
        "architecture":  (7.0, 0.8),
        "design":        (3.5, 1.2),
        "deploy":        (2.5, 1.6),
        "data":          (4.0, 1.1),
        "strategy":      (6.0, 0.9),
        "performance":   (4.0, 1.2),
        "security":      (5.5, 1.0),
        "testing":       (3.0, 1.4),
        "refactor":      (4.5, 1.1),
        "documentation": (1.8, 2.2),
        "mobile":        (3.5, 1.2),
        "vague":         (9.0, 0.6),
    })
