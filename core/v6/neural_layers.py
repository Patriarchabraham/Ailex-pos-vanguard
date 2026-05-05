"""
v6 — Neural Layers L9-L16

Real neuroscience-based computational extensions to the AILEX pipeline.

L9:  Hippocampal Pattern Completion  — O'Keefe & Moser (Nobel 2014), Nakazawa et al. 2002
L10: ACC Conflict Monitor            — Botvinick, Braver, Barch, Carter & Cohen 2001
L11: Cerebellar Forward Model        — Wolpert & Kawato 1998, Imamizu et al. 2000
L12: Default Mode Network            — Raichle et al. 2001, Mason et al. 2007
L13: Dopaminergic Reward Learning    — Schultz, Dayan & Montague 1997
L14: Theory of Mind                  — Saxe & Kanwisher 2003, Frith & Frith 2006
L15: Predictive Coding               — Rao & Ballard 1999, Friston 2005
L16: Insular Uncertainty Monitor     — Craig 2009, Barrett 2017
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional

MEMORY_PATH    = os.path.join(os.path.dirname(__file__), "..", "session_memory.json")
WEIGHTS_PATH   = os.path.join(os.path.dirname(__file__), "..", "routing_weights.json")


# ══════════════════════════════════════════════════════════════════════════════
# L9 — HIPPOCAMPAL PATTERN COMPLETION
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class PatternMatch:
    request:    str
    domain:     str
    loops_run:  int
    confidence: float
    quality:    float
    similarity: float


class HippocampalLayer:
    """
    CA3 pattern completion: retrieve complete solutions from partial cues.
    When a new request resembles a past successful request, seed the current
    loop with the proven agent combination and loop budget.

    Academic basis: O'Keefe & Moser Nobel 2014 (place cells / grid cells);
    Nakazawa et al. 2002 Nature Neuroscience (CA3 pattern completion);
    McClelland et al. 1995 (complementary learning systems).
    """

    def __init__(self, memory_path: str = MEMORY_PATH):
        self.memory_path = os.path.abspath(memory_path)

    @staticmethod
    def _jaccard(a: str, b: str) -> float:
        wa = set(re.findall(r"\w+", a.lower()))
        wb = set(re.findall(r"\w+", b.lower()))
        if not wa or not wb:
            return 0.0
        return len(wa & wb) / len(wa | wb)

    def retrieve(self, request: str, top_k: int = 3) -> list[PatternMatch]:
        if not os.path.exists(self.memory_path):
            return []
        try:
            with open(self.memory_path) as f:
                data = json.load(f)
        except Exception:
            return []

        matches: list[PatternMatch] = []
        for r in data.get("records", []):
            sim = self._jaccard(request, r.get("request", ""))
            if sim >= 0.20:
                matches.append(PatternMatch(
                    request=r["request"],
                    domain=r.get("domain", "code"),
                    loops_run=r.get("loops_run", 4),
                    confidence=r.get("confidence", 0.7),
                    quality=r.get("quality", 0.7),
                    similarity=sim,
                ))
        return sorted(matches, key=lambda m: m.similarity, reverse=True)[:top_k]

    def seed_context(self, request: str) -> str:
        matches = self.retrieve(request)
        if not matches or matches[0].similarity < 0.28:
            return ""
        best = matches[0]
        return (
            f"[L9-HIPPOCAMPAL] Pattern match (sim={best.similarity:.0%}): "
            f"'{best.request[:60]}' → domain={best.domain}, T={best.loops_run}, "
            f"conf={best.confidence:.2f}, quality={best.quality:.2f}. "
            f"Bias routing toward patterns that worked for this request type."
        )

    def predict_loops(self, request: str, domain: str) -> int:
        """Predict optimal loop count from hippocampal retrieval."""
        matches = [m for m in self.retrieve(request) if m.domain == domain]
        if not matches:
            return 0
        return max(1, round(sum(m.loops_run for m in matches) / len(matches)))


# ══════════════════════════════════════════════════════════════════════════════
# L10 — ACC CONFLICT MONITOR
# ══════════════════════════════════════════════════════════════════════════════

_CONTRADICTION_PAIRS: list[tuple[str, str]] = [
    (r"\buse\b",        r"\bavoid\b|\bdon.t use\b|\bremove\b"),
    (r"\badd\b",        r"\bdelete\b|\bremove\b|\bcut\b"),
    (r"\bsimplif",      r"\bexpand\b|\badd more\b|\bextend\b"),
    (r"\bcache\b",      r"\bno.cache\b|\binvalidate\b"),
    (r"\brefactor\b",   r"\bdon.t.*change\b|\bleave.*alone\b"),
    (r"\bsync\b",       r"\basync\b"),
    (r"\bserver.side\b",r"\bclient.side\b"),
    (r"\bstateful\b",   r"\bstateless\b"),
    (r"\binline\b",     r"\bextract\b|\bseparate\b"),
    (r"\bmonolith\b",   r"\bmicroservice\b"),
]


@dataclass
class SemanticConflict:
    agent_a:     str
    agent_b:     str
    description: str
    severity:    str  # "hard_contradiction" | "tension"


class ACCLayer:
    """
    Anterior Cingulate Cortex conflict monitoring: detect when competing
    agent outputs contain semantically opposing recommendations, triggering
    escalation to ORION with explicit contradiction flags.

    Academic basis: Botvinick, Braver, Barch, Carter & Cohen (2001)
    Psychological Review — conflict monitoring and cognitive control theory.
    """

    def detect(self, contributions: list) -> list[SemanticConflict]:
        conflicts: list[SemanticConflict] = []
        contribs_with_text = [c for c in contributions if len(c.signal) > 20
                               and "circuit_open" not in c.flags]

        for i, ca in enumerate(contribs_with_text):
            for cb in contribs_with_text[i + 1:]:
                if ca.agent == cb.agent:
                    continue
                for pat_a, pat_b in _CONTRADICTION_PAIRS:
                    has_a = bool(re.search(pat_a, ca.signal, re.IGNORECASE))
                    has_b = bool(re.search(pat_b, cb.signal, re.IGNORECASE))
                    if has_a and has_b:
                        conflicts.append(SemanticConflict(
                            agent_a=ca.agent, agent_b=cb.agent,
                            description=f"{ca.agent} recommends '{pat_a}' while {cb.agent} recommends '{pat_b}'",
                            severity="hard_contradiction",
                        ))
        return conflicts

    def format_for_orion(self, conflicts: list[SemanticConflict]) -> str:
        if not conflicts:
            return ""
        lines = ["[L10-ACC] Semantic contradictions detected:"]
        for c in conflicts[:3]:
            lines.append(f"  ⚡ {c.agent_a} ↔ {c.agent_b}: {c.description}")
        lines.append("  → ORION must resolve these explicitly before synthesis.")
        return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════════════
# L11 — CEREBELLAR FORWARD MODEL
# ══════════════════════════════════════════════════════════════════════════════

_HIGH_RISK_TARGETS = {
    "Context", "Provider", "PlayerContext", "videos.ts",
    "App.tsx", "main.tsx", "index.ts", "constants",
}


@dataclass
class ForwardSimulation:
    affected_files:  list[str]
    risk_level:      str   # "low" | "medium" | "high"
    cascade_risk:    bool
    prediction:      str


class CerebellarLayer:
    """
    Cerebellar forward model: before executing, predict the sensory consequences.
    Simulates which files a change will affect and at what risk level.

    Academic basis: Wolpert & Kawato (1998) Journal of Cognitive Neuroscience
    — MOSAIC architecture of multiple paired forward-inverse models;
    Imamizu et al. (2000) Nature — cerebellar modules for motor learning.
    """

    def simulate(self, request: str, project_root: Optional[str] = None) -> ForwardSimulation:
        import glob as _glob

        affected: list[str] = []
        if project_root and os.path.isdir(project_root):
            src = os.path.join(project_root, "src")
            all_files = (
                _glob.glob(f"{src}/**/*.tsx", recursive=True) +
                _glob.glob(f"{src}/**/*.ts",  recursive=True)
            )
            words = re.findall(r"[A-Za-z][a-zA-Z]+", request)
            for word in words:
                for fpath in all_files:
                    if word.lower() in os.path.basename(fpath).lower():
                        affected.append(os.path.relpath(fpath, project_root))

        affected = list(dict.fromkeys(affected))[:6]  # dedupe, cap 6

        # Risk: high if any affected file is a known critical node
        is_high = any(
            any(h in f for h in _HIGH_RISK_TARGETS) for f in affected
        )
        risk = "high" if is_high else ("medium" if len(affected) > 3 else "low")

        prediction = (
            f"[L11-CEREBELLAR] Forward simulation: affects {len(affected)} file(s) "
            f"— risk={risk.upper()}. "
            + (f"Cascade risk: changes to {affected[0]} propagate to all consumers. " if is_high else "")
            + "Validate all consumers after change."
        ) if affected else (
            "[L11-CEREBELLAR] No specific files identified — general implementation risk."
        )

        return ForwardSimulation(
            affected_files=affected,
            risk_level=risk,
            cascade_risk=is_high,
            prediction=prediction,
        )


# ══════════════════════════════════════════════════════════════════════════════
# L12 — DEFAULT MODE NETWORK (INCUBATION)
# ══════════════════════════════════════════════════════════════════════════════

_DMN_ALTERNATIVE_ROUTING: dict[str, list[str]] = {
    "bug":           ["ARIA", "ZARA", "RIVER"],
    "feature":       ["DARA", "FELIX", "UMA"],
    "architecture":  ["DEX",  "QUINN", "RIVER"],
    "deploy":        ["NOVA", "KAI",   "ARIA"],
    "performance":   ["DARA", "UMA",   "NOVA"],
    "security":      ["ZARA", "RIVER", "KAI"],
    "data":          ["ARIA", "FELIX", "NOVA"],
    "strategy":      ["DEX",  "QUINN", "DARA"],
    "design":        ["KAI",  "ZARA",  "ARIA"],
    "code":          ["NOVA", "KAI",   "UMA"],
    "testing":       ["NOVA", "KAI",   "FELIX"],
    "refactor":      ["UMA",  "NOVA",  "RIVER"],
    "mobile":        ["ARIA", "NOVA",  "KAI"],
    "documentation": ["DEX",  "QUINN", "FELIX"],
    "vague":         ["DARA", "FELIX", "RIVER"],
}


@dataclass
class IncubationResult:
    triggered:          bool
    alternative_agents: list[str]
    new_framing:        str
    reason:             str


class DefaultModeLayer:
    """
    Default Mode Network incubation: when the primary reasoning loop is stuck
    (low confidence after multiple iterations), deactivate primary routing
    and activate background creative association using non-obvious agent combinations.

    Academic basis: Raichle et al. (2001) PNAS — default mode network;
    Mason et al. (2007) Science — mind wandering and creative association;
    Andrews-Hanna et al. (2010) — self-generated thought and creativity.
    """

    STUCK_CONF_THRESHOLD = 0.48
    STUCK_LOOP_MINIMUM   = 3

    def is_stuck(self, confidence: float, loop_depth: int) -> bool:
        return confidence < self.STUCK_CONF_THRESHOLD and loop_depth >= self.STUCK_LOOP_MINIMUM

    def incubate(self, domain: str, confidence: float, loop_depth: int) -> IncubationResult:
        if not self.is_stuck(confidence, loop_depth):
            return IncubationResult(triggered=False, alternative_agents=[],
                                    new_framing="", reason="")
        alt = _DMN_ALTERNATIVE_ROUTING.get(domain, ["ZARA", "RIVER", "NOVA"])
        return IncubationResult(
            triggered=True,
            alternative_agents=alt,
            new_framing=(
                f"[L12-DMN] Stuck at conf={confidence:.2f} after {loop_depth} loops. "
                f"Activating incubation: reframe '{domain}' from cross-functional perspective "
                f"using {alt}. Abandon primary approach — seek non-obvious solution."
            ),
            reason=f"confidence {confidence:.2f} < {self.STUCK_CONF_THRESHOLD} after {loop_depth} loops",
        )


# ══════════════════════════════════════════════════════════════════════════════
# L13 — DOPAMINERGIC REWARD LEARNING
# ══════════════════════════════════════════════════════════════════════════════

class DopamineLayer:
    """
    Dopaminergic TD learning: update agent routing weights based on prediction
    error signal (confidence). High confidence = positive reward signal.
    Weights persist across sessions, forming long-term routing habits.

    Academic basis: Schultz, Dayan & Montague (1997) Science
    — prediction error and dopamine; Graybiel (2008) Annual Review Neuroscience
    — habits and the striatum; Barto (1995) TD learning.
    """

    def __init__(self, weights_path: str = WEIGHTS_PATH):
        self.weights_path = os.path.abspath(weights_path)
        self._weights: dict[str, dict[str, float]] = self._load()

    def _load(self) -> dict[str, dict[str, float]]:
        if os.path.exists(self.weights_path):
            try:
                with open(self.weights_path) as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save(self) -> None:
        try:
            with open(self.weights_path, "w") as f:
                json.dump(self._weights, f, indent=2)
        except Exception:
            pass

    def update(self, domain: str, agents: list[str], confidence: float) -> None:
        """TD update: α=0.15, γ=0.85. Reward = final confidence."""
        if domain not in self._weights:
            self._weights[domain] = {}
        for agent in agents:
            old = self._weights[domain].get(agent, 0.50)
            self._weights[domain][agent] = round(0.85 * old + 0.15 * confidence, 4)
        self._save()

    def rank_agents(self, domain: str, candidates: list[str]) -> list[str]:
        """Re-rank candidates by learned reward weights for this domain."""
        domain_weights = self._weights.get(domain, {})
        return sorted(candidates, key=lambda a: domain_weights.get(a, 0.50), reverse=True)

    def top_agents(self, domain: str, n: int = 3) -> list[str]:
        """Return top-n agents for a domain by learned weights."""
        domain_weights = self._weights.get(domain, {})
        if not domain_weights:
            return []
        return sorted(domain_weights, key=domain_weights.get, reverse=True)[:n]  # type: ignore


# ══════════════════════════════════════════════════════════════════════════════
# L14 — THEORY OF MIND
# ══════════════════════════════════════════════════════════════════════════════

_INTENT_PATTERNS: list[tuple[str, str, str, str]] = [
    (r"\bbetter\b|\bimprove\b",
     "generic improvement", "specific pain point",
     "user knows exactly what 'better' means but didn't articulate it"),
    (r"\bprofessional\b",
     "visual polish", "credibility + trust signal",
     "user equates professionalism with how visitors perceive the band"),
    (r"\bfaster\b",
     "performance optimization", "perceived speed on their specific device",
     "user noticed slowness on their own device/connection"),
    (r"\bfix\b.*\b(login|auth|player)\b",
     "bug fix", "restore confidence in the system",
     "this worked before — regression is more likely than new bug"),
    (r"\bsimpl\w+\b",
     "code simplification", "reduce cognitive load for next developer",
     "current version confused someone real, not just hypothetically"),
    (r"\b(again|still|back)\b",
     "retry of prior request", "prior fix was incomplete or regressed",
     "AILEX did something before that didn't fully solve it"),
    (r"\ball\b|\beverywhere\b",
     "comprehensive fix", "zero exceptions anywhere in the codebase",
     "partial fixes are unacceptable — one miss = the fix failed"),
    (r"\bproperly\b|\bcorrectly\b",
     "correction", "current implementation violates an implicit contract",
     "user has a mental model of correct behaviour that was violated"),
    (r"\b100x\b|\b10x\b|\b1000x\b",
     "large improvement", "maximum possible improvement, not incremental",
     "user wants ambitious changes, not conservative patches"),
    (r"\bmobile\b|\bphone\b|\bresponsive\b",
     "mobile fix", "specific breakpoint on their physical device",
     "user tested on their own phone and something broke"),
]


@dataclass
class IntentModel:
    stated_request:   str
    actual_goals:     list[str]
    assumptions:      list[str]
    mental_model:     str
    confidence:       float


class TheoryOfMindLayer:
    """
    Mentalizing network: model what the user ACTUALLY wants vs what they said.
    Separates surface request from underlying goal and implicit assumptions.

    Academic basis: Saxe & Kanwisher (2003) Neuron — RTPJ for belief attribution;
    Frith & Frith (2006) Science — neural basis of mentalizing;
    Premack & Woodruff (1978) — theory of mind origin.
    """

    def model(self, request: str) -> IntentModel:
        text = request.lower()
        actual_goals: list[str] = []
        assumptions: list[str]  = []

        for pattern, stated, actual, assumption in _INTENT_PATTERNS:
            if re.search(pattern, text):
                actual_goals.append(actual)
                assumptions.append(assumption)

        if not actual_goals:
            mental_model = "Surface request matches literal intent."
            confidence   = 0.80
        else:
            mental_model = (
                f"User actually wants: {'; '.join(actual_goals[:2])}. "
                f"Key assumption: {assumptions[0]}."
            )
            confidence = min(0.95, 0.65 + len(actual_goals) * 0.08)

        return IntentModel(
            stated_request=request,
            actual_goals=actual_goals,
            assumptions=assumptions,
            mental_model=mental_model,
            confidence=confidence,
        )

    def enrich_prompt(self, request: str) -> str:
        m = self.model(request)
        if not m.actual_goals:
            return ""
        return (
            f"[L14-ToM] Intent model: stated='{request[:60]}' | "
            f"actual={m.actual_goals[:2]} | "
            f"key assumption: {m.assumptions[0] if m.assumptions else 'N/A'}. "
            f"Address the ACTUAL goal, not just the surface request."
        )


# ══════════════════════════════════════════════════════════════════════════════
# L15 — PREDICTIVE CODING
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class PredictionResult:
    predicted_domain:   str
    prediction_conf:    float
    prediction_error:   float   # 0=expected, 1=surprise
    recommended_loops:  int


class PredictiveCodingLayer:
    """
    Predictive coding / precision weighting: generate top-down prediction of
    likely domain from session history. High prediction error (surprise) = more
    compute needed. Low error (expected request) = fewer loops, faster.

    Academic basis: Rao & Ballard (1999) Nature Neuroscience — predictive
    coding in visual cortex; Friston (2005) Phil Trans — cortical responses;
    Clark (2013) Behavioral Brain Sciences — whatever next: predictive brains.
    """

    def __init__(self, memory_path: str = MEMORY_PATH):
        self.memory_path = os.path.abspath(memory_path)

    def predict(self, recent_n: int = 8) -> dict[str, float]:
        """Build domain probability distribution from recent session history."""
        if not os.path.exists(self.memory_path):
            return {}
        try:
            with open(self.memory_path) as f:
                data = json.load(f)
        except Exception:
            return {}
        records = data.get("records", [])[-recent_n:]
        if not records:
            return {}
        counts = Counter(r.get("domain", "code") for r in records)
        total  = sum(counts.values())
        return {d: c / total for d, c in counts.items()}

    def calibrate(self, actual_domain: str, base_loops: int) -> PredictionResult:
        dist = self.predict()
        predicted = max(dist, key=dist.get) if dist else "code"  # type: ignore
        pred_conf = dist.get(actual_domain, 0.0)

        # Prediction error: how unexpected is this domain?
        pred_error = max(0.0, 1.0 - pred_conf * 2)  # 0 if familiar, 1 if total surprise

        # More surprise → more loops
        extra_loops  = round(pred_error * 3)
        recommended  = max(base_loops, base_loops + extra_loops)

        return PredictionResult(
            predicted_domain=predicted,
            prediction_conf=round(pred_conf, 3),
            prediction_error=round(pred_error, 3),
            recommended_loops=recommended,
        )


# ══════════════════════════════════════════════════════════════════════════════
# L16 — INSULAR UNCERTAINTY MONITOR
# ══════════════════════════════════════════════════════════════════════════════

class InsularLayer:
    """
    Insular interoception: monitor internal uncertainty state and decide
    dynamically when to proceed autonomously vs surface options to the user.
    Threshold adapts based on session familiarity with this domain.

    Academic basis: Craig (2009) Nature Reviews Neuroscience — interoception
    and the insula; Barrett (2017) Neuron — predictive brain and uncertainty;
    Critchley et al. (2004) — insula and internal states.
    """

    BASE_THRESHOLD = 0.95

    def __init__(self, memory_path: str = MEMORY_PATH):
        self.memory_path = os.path.abspath(memory_path)

    def domain_familiarity(self, domain: str, last_n: int = 20) -> float:
        """How familiar is this domain from recent session history? 0-1."""
        if not os.path.exists(self.memory_path):
            return 0.0
        try:
            with open(self.memory_path) as f:
                data = json.load(f)
        except Exception:
            return 0.0
        records = data.get("records", [])[-last_n:]
        if not records:
            return 0.0
        count = sum(1 for r in records if r.get("domain") == domain)
        return min(1.0, count / 6)  # saturates at 6 past calls

    def calibrate_threshold(self, ambiguity: float, domain: str) -> float:
        """
        Dynamic ACT halt threshold.
        High familiarity + low ambiguity → lower threshold (halt sooner).
        Low familiarity + high ambiguity → higher threshold (more loops).
        """
        fam = self.domain_familiarity(domain)
        return round(self.BASE_THRESHOLD - (0.10 * fam) + (0.04 * ambiguity), 4)

    def should_surface_options(
        self,
        ambiguity: float,
        domain: str,
        loops_run: int,
    ) -> bool:
        """
        True when AILEX genuinely doesn't know enough to proceed confidently:
        high ambiguity + low domain familiarity + stuck in loops.
        """
        fam = self.domain_familiarity(domain)
        return ambiguity > 0.72 and fam < 0.25 and loops_run >= 3


# ══════════════════════════════════════════════════════════════════════════════
# NEURAL LAYER BUNDLE — single import point
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class NeuralLayerBundle:
    """All 8 new layers pre-wired and ready for the pipeline."""
    l9_hippocampal:  HippocampalLayer  = field(default_factory=HippocampalLayer)
    l10_acc:         ACCLayer          = field(default_factory=ACCLayer)
    l11_cerebellar:  CerebellarLayer   = field(default_factory=CerebellarLayer)
    l12_dmn:         DefaultModeLayer  = field(default_factory=DefaultModeLayer)
    l13_dopamine:    DopamineLayer     = field(default_factory=DopamineLayer)
    l14_tom:         TheoryOfMindLayer = field(default_factory=TheoryOfMindLayer)
    l15_predictive:  PredictiveCodingLayer = field(default_factory=PredictiveCodingLayer)
    l16_insula:      InsularLayer      = field(default_factory=InsularLayer)
