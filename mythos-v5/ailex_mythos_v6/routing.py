"""
AILEX-MYTHOS v6 — routing.py
MoERouter (full parallel mode), ConflictDetector, HaltingUnit, LoRADepthAdapter, HiddenState.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from .agents import CONFLICT_PAIRS, DOMAIN_AFFINITY
from .config import MythosCognitiveConfig

SHARED_EXPERTS: List[str] = ["ORION"]
ROUTED_EXPERTS = [
    "DEX", "QUINN", "ARIA", "UMA", "NOVA", "KAI", "RIVER", "ZARA",
    "DARA", "FELIX", "TESLA", "NEWTON", "TITAN", "MINERVA", "ATLAS",
    "NEXUS", "VEGA", "SAGE", "PROMETHEUS", "MUSE", "AURORA", "ECHO",
    "DARWIN", "PYTHIA", "CAESAR", "MERCURY", "GAIA", "LOGOS",
    "SOCRATES", "SPINOZA", "HEGEL",
]

CONFLICT_DOMAIN_PREFERENCE: Dict[Tuple[str, str], Dict[str, str]] = {
    ("DEX",       "ARIA"):     {"architecture": "ARIA", "refactor": "ARIA",   "default": "DEX"},
    ("NOVA",      "KAI"):      {"strategy": "KAI",      "feature": "NOVA",    "default": "NOVA"},
    ("FELIX",     "QUINN"):    {"deploy": "FELIX",       "testing": "QUINN",   "default": "QUINN"},
    ("UMA",       "DEX"):      {"design": "UMA",         "mobile": "UMA",      "default": "DEX"},
    ("DARA",      "DEX"):      {"data": "DARA",                                "default": "DEX"},
    ("TESLA",     "NEWTON"):   {"feature": "TESLA",      "security": "NEWTON", "default": "TESLA"},
    ("PROMETHEUS","LOGOS"):    {"feature": "PROMETHEUS",  "security": "LOGOS",  "default": "LOGOS"},
    ("MERCURY",   "ATLAS"):    {"deploy": "MERCURY",      "architecture": "ATLAS","default": "ATLAS"},
    ("MINERVA",   "TITAN"):    {"strategy": "MINERVA",    "architecture": "TITAN","default": "TITAN"},
}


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
    neural_context:    dict  = field(default_factory=dict)  # v6: neural layer outputs

    @staticmethod
    def rms_norm(values: List[float], eps: float = 1e-6) -> List[float]:
        rms = math.sqrt(sum(v * v for v in values) / len(values) + eps)
        return [v / rms for v in values]

    def update(self, result: Any, remainder: float, tokens: int = 0) -> None:
        for c in result.contributions:
            self.knowledge[c.agent] = {
                "signal": c.signal[:200], "confidence": c.confidence,
                "weight": c.weight, "loop": result.loop,
            }
        raw = [c.confidence for c in result.contributions]
        if raw:
            normed = HiddenState.rms_norm(raw)
            lconf  = sum(normed) / len(normed)
        else:
            lconf = 0.0

        boost = (lconf - 0.5) * 0.08
        eff   = max(0.0, min(0.95, result.halt_prob + boost))

        self.confidence = self.confidence + remainder * eff
        self.remainder  = remainder * (1.0 - eff)
        self.loop_depth = result.loop
        self.loop_history.append(result)
        self.token_budget_used += tokens

        if self.loop_depth == 1:
            self._ema_quality = result.quality_score
        else:
            self._ema_quality = self._ema_alpha * result.quality_score + (1 - self._ema_alpha) * self._ema_quality

    @property
    def avg_quality(self) -> float:
        return self._ema_quality

    @property
    def quality_regressing(self) -> bool:
        if len(self.loop_history) < 2:
            return False
        return self.loop_history[-1].quality_score < self.loop_history[-2].quality_score - 0.05

    def record_circuit_failure(self, agent: str) -> None:
        self.circuit_failures[agent] = self.circuit_failures.get(agent, 0) + 1

    def is_circuit_open(self, agent: str, threshold: int = 3) -> bool:
        return self.circuit_failures.get(agent, 0) >= threshold


class LoRADepthAdapter:
    def __init__(self, rank: int = 16, max_loops: int = 16, decay_rate: float = 3.0):
        self.rank, self.max_loops, self.decay_rate = rank, max_loops, decay_rate

    def adapt(self, loop: int, h: HiddenState, cfg: MythosCognitiveConfig) -> dict:
        progress = loop / self.max_loops
        if h.quality_regressing and loop > 1:
            mode, top_k_boost, bt = "exploration", 2, True
        elif progress < 0.33:
            mode, top_k_boost, bt = "exploration", 1, False
        elif progress < 0.67:
            mode, top_k_boost, bt = "refinement", 0, False
        else:
            mode, top_k_boost, bt = "precision", -1, False
        inj_w = math.exp(-cfg.injection_decay_rate * h.confidence)
        return {"mode": mode, "top_k_adj": top_k_boost, "injection_w": round(inj_w, 4),
                "backtracking": bt, "loop_progress": round(progress, 3)}


class MoERouter:
    def __init__(self, top_k: int = 5):
        self.base_top_k = top_k

    def route(
        self,
        domain:            str,
        secondary_domains: List[str],
        adapter_out:       dict,
        h:                 HiddenState,
        cfg:               MythosCognitiveConfig,
        neural_boosts:     Dict[str, float] = {},
    ) -> Tuple[List[str], List[float]]:
        if cfg.full_parallel:
            # v6: ALL domain-relevant agents, not capped
            candidates = list(dict.fromkeys(
                DOMAIN_AFFINITY.get(domain, ROUTED_EXPERTS[:6])
                + sum([DOMAIN_AFFINITY.get(d, []) for d in secondary_domains], [])
            ))
        else:
            k = max(1, min(self.base_top_k + adapter_out.get("top_k_adj", 0), len(ROUTED_EXPERTS)))
            candidates = list(DOMAIN_AFFINITY.get(domain, ROUTED_EXPERTS))[:k]

        def priority(agent: str) -> float:
            if h.is_circuit_open(agent): return -999.0
            last_conf  = h.knowledge.get(agent, {}).get("confidence", 0.5)
            rank_bonus = 1.0 / (candidates.index(agent) + 1) if agent in candidates else 0.1
            neural_b   = neural_boosts.get(agent, 1.0)
            return last_conf * rank_bonus * neural_b

        candidates = [a for a in candidates if not h.is_circuit_open(a)]
        candidates.sort(key=priority, reverse=True)

        total_w = sum(1.0 / (i + 1) for i in range(len(candidates)))
        weights = [(1.0 / (i + 1)) / total_w for i in range(len(candidates))]
        return candidates, weights


class ConflictDetector:
    def detect(self, active: List[str]) -> List[Tuple[str, str]]:
        return [(a, b) for a, b, _ in CONFLICT_PAIRS if a in active and b in active]

    def resolve_weight(self, agent: str, conflicts: List[Tuple[str, str]], domain: str) -> float:
        for a, b, penalty in CONFLICT_PAIRS:
            if (a, b) in conflicts or (b, a) in conflicts:
                if agent in (a, b):
                    prefs     = CONFLICT_DOMAIN_PREFERENCE.get((a, b), {})
                    preferred = prefs.get(domain, prefs.get("default", a))
                    return 1.0 if agent == preferred else penalty
        return 1.0


class HaltingUnit:
    def compute(self, loop: int, domain: str, h: HiddenState,
                cfg: MythosCognitiveConfig, dynamic_threshold: float = 0.99) -> float:
        midpoint, steepness = cfg.domain_curves.get(domain, (5.0, 1.0))
        base  = 1.0 / (1.0 + math.exp(-steepness * (loop - midpoint)))
        kb    = (sum(v["confidence"] for v in h.knowledge.values()) / len(h.knowledge) * 0.12) if h.knowledge else 0.0
        qb    = h.avg_quality * 0.08
        return min(0.92, base + kb + qb)


class LoopQualityScorer:
    def score(self, contribs: List[Any], conflicts: List[Any]) -> float:
        if not contribs: return 0.0
        tw = sum(c.weight for c in contribs)
        if tw == 0: return 0.0
        wc = sum(c.confidence * c.weight for c in contribs) / tw
        cp = len(conflicts) * 0.04   # v6: smaller penalty, more conflicts expected
        fs = sum(0.05 if "high_impact" in c.flags else (-0.03 if "needs_clarification" in c.flags else 0.0) for c in contribs)
        return max(0.0, min(1.0, wc - cp + fs))


class OmegaMediator:
    def arbitrate(self, conflicts: List[Any], contribs: List[Any], domain: str) -> Optional[str]:
        if not conflicts: return None
        synths = []
        for a, b in conflicts:
            as_ = next((c.signal for c in contribs if c.agent == a), None)
            bs_ = next((c.signal for c in contribs if c.agent == b), None)
            if as_ and bs_:
                synths.append(f"ORION arbitrates {a}↔{b}: bias toward " +
                    ("quality" if domain in ("architecture","security","data") else "pragmatism"))
        return " | ".join(synths) if synths else None
