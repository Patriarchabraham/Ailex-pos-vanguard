"""
AILEX-MYTHOS v5 — routing.py
MoERouter, ConflictDetector, HaltingUnit, LoRADepthAdapter.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

from .config import MythosCognitiveConfig
from .types  import AgentContribution


# ── Agent definitions ─────────────────────────────────────────────────────────

SHARED_EXPERTS: List[str] = ["ORION"]

ROUTED_EXPERTS: List[str] = [
    "DEX", "QUINN", "ARIA", "UMA", "NOVA",
    "KAI", "RIVER", "ZARA", "DARA", "FELIX",
]

DOMAIN_AFFINITY: Dict[str, List[str]] = {
    "code":          ["DEX", "QUINN", "ARIA", "FELIX"],
    "bug":           ["DEX", "QUINN", "ARIA"],
    "feature":       ["NOVA", "KAI", "DEX", "ARIA", "UMA", "QUINN"],
    "architecture":  ["ARIA", "KAI", "DEX", "NOVA", "FELIX"],
    "design":        ["UMA", "DEX", "QUINN", "NOVA"],
    "deploy":        ["FELIX", "QUINN", "DEX", "ARIA"],
    "data":          ["DARA", "DEX", "QUINN", "ARIA"],
    "strategy":      ["NOVA", "KAI", "ZARA", "RIVER"],
    "performance":   ["DEX", "FELIX", "ARIA", "QUINN"],
    "security":      ["ARIA", "FELIX", "QUINN", "DEX"],
    "testing":       ["QUINN", "DEX", "ARIA"],
    "refactor":      ["ARIA", "DEX", "QUINN", "KAI"],
    "documentation": ["ZARA", "NOVA", "RIVER"],
    "mobile":        ["UMA", "DEX", "QUINN", "FELIX"],
    "vague":         ["ARIA", "NOVA", "ZARA", "KAI", "DEX"],
}

CONFLICT_PAIRS: List[Tuple[str, str, float]] = [
    ("DEX",  "ARIA",  0.60),
    ("NOVA", "KAI",   0.80),
    ("FELIX","QUINN", 0.65),
    ("UMA",  "DEX",   0.70),
    ("DARA", "DEX",   0.72),
]

CONFLICT_DOMAIN_PREFERENCE: Dict[Tuple[str, str], Dict[str, str]] = {
    ("DEX",  "ARIA"):  {"architecture": "ARIA", "refactor": "ARIA",  "default": "DEX"},
    ("NOVA", "KAI"):   {"strategy": "KAI",      "feature": "NOVA",   "default": "NOVA"},
    ("FELIX","QUINN"): {"deploy": "FELIX",       "testing": "QUINN",  "default": "QUINN"},
    ("UMA",  "DEX"):   {"design": "UMA",         "mobile": "UMA",     "default": "DEX"},
    ("DARA", "DEX"):   {"data": "DARA",                               "default": "DEX"},
}


# ── HiddenState (dataclass, not Pydantic — mutable state) ────────────────────

import math as _math
from dataclasses import dataclass, field
from typing import Any


@dataclass
class HiddenState:
    embedding:         dict
    prelude_ambiguity: float = 0.0
    knowledge:         dict  = field(default_factory=dict)
    confidence:        float = 0.0
    remainder:         float = 1.0
    loop_depth:        int   = 0
    loop_history:      list  = field(default_factory=list)
    _ema_quality:      float = 0.0
    _ema_alpha:        float = 0.4
    token_budget_used: int   = 0
    circuit_failures:  dict  = field(default_factory=dict)

    @staticmethod
    def rms_norm(values: List[float], eps: float = 1e-6) -> List[float]:
        rms = _math.sqrt(sum(v * v for v in values) / len(values) + eps)
        return [v / rms for v in values]

    def update(self, result: Any, remainder: float, tokens_this_loop: int = 0) -> None:
        for c in result.contributions:
            self.knowledge[c.agent] = {
                "signal":     c.signal[:200],
                "confidence": c.confidence,
                "weight":     c.weight,
                "loop":       result.loop,
            }

        raw_confs = [c.confidence for c in result.contributions]
        if raw_confs:
            normed    = HiddenState.rms_norm(raw_confs)
            loop_conf = sum(normed) / len(normed)
        else:
            loop_conf = 0.0

        quality_boost  = (loop_conf - 0.5) * 0.08
        effective_halt = max(0.0, min(0.95, result.halt_prob + quality_boost))

        self.confidence = self.confidence + remainder * effective_halt
        self.remainder  = remainder * (1.0 - effective_halt)
        self.loop_depth = result.loop
        self.loop_history.append(result)
        self.token_budget_used += tokens_this_loop

        if self.loop_depth == 1:
            self._ema_quality = result.quality_score
        else:
            self._ema_quality = (
                self._ema_alpha * result.quality_score
                + (1 - self._ema_alpha) * self._ema_quality
            )

    @property
    def avg_quality(self) -> float:
        return self._ema_quality

    @property
    def quality_regressing(self) -> bool:
        if len(self.loop_history) < 2:
            return False
        last = self.loop_history[-1].quality_score
        prev = self.loop_history[-2].quality_score
        return last < prev - 0.05

    def record_circuit_failure(self, agent: str) -> None:
        self.circuit_failures[agent] = self.circuit_failures.get(agent, 0) + 1

    def is_circuit_open(self, agent: str, threshold: int = 3) -> bool:
        return self.circuit_failures.get(agent, 0) >= threshold


# ── LoRADepthAdapter ──────────────────────────────────────────────────────────

class LoRADepthAdapter:
    def __init__(self, rank: int = 16, max_loops: int = 16, decay_rate: float = 3.0):
        self.rank       = rank
        self.max_loops  = max_loops
        self.decay_rate = decay_rate

    def adapt(self, loop: int, h: HiddenState, cfg: MythosCognitiveConfig) -> dict:
        progress = loop / self.max_loops

        if h.quality_regressing and loop > 1:
            mode        = "exploration"
            top_k_boost = 2
            backtracking = True
        elif progress < 0.33:
            mode, top_k_boost, backtracking = "exploration", 1, False
        elif progress < 0.67:
            mode, top_k_boost, backtracking = "refinement", 0, False
        else:
            mode, top_k_boost, backtracking = "precision", -1, False

        injection_weight = math.exp(-cfg.injection_decay_rate * h.confidence)

        return {
            "mode":          mode,
            "top_k_adj":     top_k_boost,
            "injection_w":   round(injection_weight, 4),
            "backtracking":  backtracking,
            "loop_progress": round(progress, 3),
        }


# ── MoERouter ─────────────────────────────────────────────────────────────────

class MoERouter:
    def __init__(self, top_k: int = 3):
        self.base_top_k = top_k

    def route(
        self,
        domain:            str,
        secondary_domains: List[str],
        adapter_out:       dict,
        h:                 HiddenState,
        cfg:               MythosCognitiveConfig,
    ) -> Tuple[List[str], List[float]]:
        k = self.base_top_k + adapter_out.get("top_k_adj", 0)
        k = max(1, min(k, len(ROUTED_EXPERTS)))

        candidates = list(DOMAIN_AFFINITY.get(domain, ROUTED_EXPERTS))

        for sec_dom in secondary_domains:
            for agent in DOMAIN_AFFINITY.get(sec_dom, []):
                if agent not in candidates:
                    candidates.append(agent)

        def priority(agent: str) -> float:
            if h.is_circuit_open(agent):
                return -999.0
            last_conf  = h.knowledge.get(agent, {}).get("confidence", 0.5)
            rank_bonus = 1.0 / (candidates.index(agent) + 1) if agent in candidates else 0.1
            return last_conf * rank_bonus

        candidates.sort(key=priority, reverse=True)
        k        = min(k, len(candidates))
        selected = candidates[:k]

        total_w = sum(1.0 / (i + 1) for i in range(len(selected)))
        weights = [(1.0 / (i + 1)) / total_w for i in range(len(selected))]

        return selected, weights


# ── ConflictDetector ──────────────────────────────────────────────────────────

class ConflictDetector:
    def detect(self, active: List[str]) -> List[Tuple[str, str]]:
        return [
            (a, b) for a, b, _ in CONFLICT_PAIRS
            if a in active and b in active
        ]

    def resolve_weight(self, agent: str, conflicts: List[Tuple[str, str]], domain: str) -> float:
        for a, b, penalty in CONFLICT_PAIRS:
            if (a, b) in conflicts or (b, a) in conflicts:
                if agent in (a, b):
                    prefs     = CONFLICT_DOMAIN_PREFERENCE.get((a, b), {})
                    preferred = prefs.get(domain, prefs.get("default", a))
                    return 1.0 if agent == preferred else penalty
        return 1.0


# ── HaltingUnit ───────────────────────────────────────────────────────────────

class HaltingUnit:
    def compute(
        self,
        loop:   int,
        domain: str,
        h:      HiddenState,
        cfg:    MythosCognitiveConfig,
    ) -> float:
        midpoint, steepness = cfg.domain_curves.get(domain, (5.0, 1.0))
        base = 1.0 / (1.0 + math.exp(-steepness * (loop - midpoint)))

        knowledge_bonus = 0.0
        if h.knowledge:
            avg_conf        = sum(v["confidence"] for v in h.knowledge.values()) / len(h.knowledge)
            knowledge_bonus = avg_conf * 0.12

        quality_bonus = h.avg_quality * 0.08

        return min(0.92, base + knowledge_bonus + quality_bonus)


# ── LoopQualityScorer ─────────────────────────────────────────────────────────

class LoopQualityScorer:
    def score(self, contribs: List[Any], conflicts: List[Tuple[str, str]]) -> float:
        if not contribs:
            return 0.0
        total_w = sum(c.weight for c in contribs)
        if total_w == 0:
            return 0.0
        w_conf    = sum(c.confidence * c.weight for c in contribs) / total_w
        c_penalty = len(conflicts) * 0.06
        f_score   = sum(
            0.05 if "high_impact" in c.flags else
            (-0.04 if "needs_clarification" in c.flags else 0.0)
            for c in contribs
        )
        return max(0.0, min(1.0, w_conf - c_penalty + f_score))


# ── OmegaMediator (demo mode fallback) ───────────────────────────────────────

class OmegaMediator:
    def arbitrate(
        self,
        conflicts:     List[Tuple[str, str]],
        contributions: List[Any],
        domain:        str,
    ) -> Optional[str]:
        if not conflicts:
            return None
        synths: List[str] = []
        for a, b in conflicts:
            a_sig = next((c.signal for c in contributions if c.agent == a), None)
            b_sig = next((c.signal for c in contributions if c.agent == b), None)
            if a_sig and b_sig:
                synths.append(
                    f"ORION arbitrates {a}↔{b}: in {domain} context, bias toward "
                    + ("quality" if domain in ("architecture", "security", "data") else "pragmatism")
                )
        return " | ".join(synths) if synths else None


