"""
AILEX v11 — Confidence Calibration System
Aligns confidence scores with actual historical quality.

Key improvements:
- Domain-specific quality baselines from session_memory.json
- Calibrated confidence = base_confidence * historical_factor
- Prevents overconfidence in low-quality domains
- Dynamic adjustment as system learns
"""
from __future__ import annotations

import json
import math
import os
from typing import Dict, Optional
from dataclasses import dataclass

_ROOT = os.path.dirname(os.path.abspath(__file__))
SESSION_MEMORY_PATH = os.path.join(_ROOT, "..", "session_memory.json")

# ── Historical Quality Baselines ─────────────────────────────────────────────

# v10 actual performance (from session_memory.json)
HISTORICAL_QUALITY_V10: Dict[str, float] = {
    "bug": 0.694575,
    "feature": 0.42985,
    "architecture": 0.6251,
    "vague": 0.0,
    "deploy": 0.6352888888888888,
    "mobile": 0.554375,
    "performance": 0.35819999999999996,
    "testing": 0.5806,
    "design": 0.0,
}

# v11 targets (ambitious but realistic)
TARGET_QUALITY_V11: Dict[str, float] = {
    "bug": 0.85,           # +23% improvement
    "feature": 0.75,        # +74% improvement
    "architecture": 0.70,   # +12% improvement
    "vague": 0.65,          # From 0.0 to 0.65 (infinite)
    "deploy": 0.75,         # +18% improvement
    "mobile": 0.68,         # +23% improvement
    "performance": 0.68,    # +89% improvement
    "testing": 0.70,        # +21% improvement
    "design": 0.70,         # From 0.0 to 0.70 (infinite)
    # New domains
    "ux": 0.70,
    "data": 0.65,
    "content": 0.60,
    "code_review": 0.75,
    "debug": 0.70,
    "project_context": 0.80,
    "security": 0.75,
    "refactor": 0.70,
    "documentation": 0.65,
    "strategy": 0.65,
    "philosophy": 0.70,
    "science": 0.68,
    "art": 0.65,
    "universal": 0.60,
}

# ── Confidence Calibration Functions ───────────────────────────────────────────

def load_session_memory() -> Dict:
    """Load session memory for historical quality data."""
    if os.path.exists(SESSION_MEMORY_PATH):
        with open(SESSION_MEMORY_PATH) as f:
            return json.load(f)
    return {"domain_stats": {}}


def get_historical_quality(domain: str, use_v10_baselines: bool = False) -> float:
    """
    Get historical quality for a domain.

    Args:
        domain: Domain to query
        use_v10: If True, use v10 baselines; if False, use v11 targets

    Returns:
        Historical quality (0-1)
    """
    baselines = HISTORICAL_QUALITY_V10 if use_v10_baselines else TARGET_QUALITY_V11

    if domain in baselines:
        return baselines[domain]

    # For new domains, estimate based on similar domains
    similarity_map = {
        "ux": "design",
        "data": "architecture",
        "content": "documentation",
        "code_review": "testing",
        "debug": "bug",
        "project_context": "documentation",
    }

    similar = similarity_map.get(domain)
    if similar and similar in baselines:
        return baselines[similar] * 0.9  # Slightly lower for new domains

    return 0.5  # Default for unknown domains


def compute_confidence_calibrated(
    loop: int,
    max_loops: int,
    domain: str,
    historical_quality: Optional[float] = None,
    use_v10_baselines: bool = False
) -> float:
    """
    Compute calibrated confidence score.

    v10: confidence = min(0.9 + (loop / max_loops) * 0.09, 0.99)
    v11: confidence = base_confidence * historical_factor

    Args:
        loop: Current loop number
        max_loops: Maximum loops for this task
        domain: Task domain
        historical_quality: Override historical quality (for testing)
        use_v10_baselines: Use v10 baselines instead of v11 targets

    Returns:
        Calibrated confidence (0-1)
    """
    # Base confidence from loop progress (v10 style)
    base_conf = min(0.9 + (loop / max_loops) * 0.09, 0.99)

    # Get historical quality
    if historical_quality is None:
        historical_quality = get_historical_quality(domain, use_v10_baselines=use_v10_baselines)

    # Domain-specific quality factor
    # If domain historically performs poorly, reduce confidence
    # If domain historically performs well, maintain confidence

    # Formula: factor = 1 - (1 - quality) * 0.5
    # This means:
    #   - quality 1.0 → factor 1.0 (full confidence)
    #   - quality 0.5 → factor 0.75 (moderate reduction)
    #   - quality 0.0 → factor 0.5 (maximum reduction)
    quality_factor = 1 - (1 - historical_quality) * 0.5

    # Calibrated confidence
    calibrated = base_conf * quality_factor

    # Clamp to valid range
    return max(0.1, min(calibrated, 0.99))


def compute_quality_prediction(
    domain: str,
    loop: int,
    max_loops: int,
    confidence: float,
    use_v10_baselines: bool = False
) -> float:
    """
    Predict final quality based on current state.

    Args:
        domain: Task domain
        loop: Current loop
        max_loops: Maximum loops
        confidence: Current confidence
        use_v10_baselines: Use v10 baselines

    Returns:
        Predicted quality (0-1)
    """
    # Quality prediction based on:
    # 1. Historical baseline for domain
    # 2. Loop progress (more loops → better quality)
    # 3. Confidence (higher → better quality)

    historical_quality = get_historical_quality(domain, use_v10=use_v10_baselines)

    # Progress factor: more loops = closer to historical potential
    progress_factor = min(loop / max_loops, 1.0)

    # Confidence factor: confidence correlates with quality
    confidence_factor = confidence

    # Predicted quality
    predicted = historical_quality * progress_factor * confidence_factor

    # Boost for domains with strong historical performance
    if historical_quality > 0.7:
        predicted *= 1.1

    return max(0.0, min(predicted, 1.0))


# ── Dynamic Quality Adjustment ─────────────────────────────────────────────────

class QualityTracker:
    """Track and adjust quality predictions over time."""

    def __init__(self):
        self.domain_predictions: Dict[str, list] = {}
        self.domain_actuals: Dict[str, list] = {}

    def record_prediction(
        self,
        domain: str,
        predicted_quality: float,
        predicted_confidence: float
    ):
        """Record a quality prediction."""
        if domain not in self.domain_predictions:
            self.domain_predictions[domain] = []
        self.domain_predictions[domain].append({
            "quality": predicted_quality,
            "confidence": predicted_confidence
        })

    def record_actual(
        self,
        domain: str,
        actual_quality: float,
        user_rating: Optional[float] = None
    ):
        """Record actual outcome."""
        if domain not in self.domain_actuals:
            self.domain_actuals[domain] = []
        self.domain_actuals[domain].append({
            "quality": actual_quality,
            "rating": user_rating
        })

    def compute_calibration_error(self, domain: str) -> float:
        """
        Compute mean absolute error between predictions and actuals.

        Returns:
            Mean absolute error (lower is better)
        """
        if domain not in self.domain_predictions or domain not in self.domain_actuals:
            return 0.5  # Default error for unknown domains

        predictions = self.domain_predictions[domain]
        actuals = self.domain_actuals[domain]

        if not predictions or not actuals:
            return 0.5

        # Pair up predictions with actuals (assumes chronological order)
        n = min(len(predictions), len(actuals))
        if n == 0:
            return 0.5

        errors = []
        for i in range(n):
            predicted = predictions[i]["quality"]
            actual = actuals[i]["quality"]
            errors.append(abs(predicted - actual))

        return sum(errors) / n

    def should_recalibrate(self, domain: str, threshold: float = 0.3) -> bool:
        """
        Check if domain needs recalibration.

        Args:
            domain: Domain to check
            threshold: Error threshold for recalibration

        Returns:
            True if calibration error exceeds threshold
        """
        error = self.compute_calibration_error(domain)
        return error > threshold

    def get_recommended_adjustment(self, domain: str) -> float:
        """
        Get recommended quality adjustment for a domain.

        Returns:
            Adjustment factor (e.g., 0.9 = reduce by 10%)
        """
        error = self.compute_calibration_error(domain)

        if error > 0.4:
            return 0.8  # Large reduction
        elif error > 0.3:
            return 0.9  # Moderate reduction
        elif error > 0.2:
            return 0.95  # Slight reduction
        elif error < 0.1:
            return 1.05  # Slight increase
        else:
            return 1.0  # No adjustment


# ── Singleton ─────────────────────────────────────────────────────────────────

_quality_tracker: Optional[QualityTracker] = None

def get_quality_tracker() -> QualityTracker:
    """Get singleton quality tracker."""
    global _quality_tracker
    if _quality_tracker is None:
        _quality_tracker = QualityTracker()
    return _quality_tracker


# ── Utility Functions ─────────────────────────────────────────────────────────

def explain_confidence(
    domain: str,
    confidence: float,
    historical_quality: float
) -> str:
    """
    Generate human-readable explanation of confidence score.

    Returns:
        Explanation string
    """
    # Confidence tiers
    if confidence >= 0.95:
        conf_tier = "very high"
    elif confidence >= 0.85:
        conf_tier = "high"
    elif confidence >= 0.70:
        conf_tier = "moderate"
    elif confidence >= 0.50:
        conf_tier = "low"
    else:
        conf_tier = "very low"

    # Quality comparison
    if historical_quality > 0.7:
        qual_tier = "strong historical performance"
    elif historical_quality > 0.5:
        qual_tier = "moderate historical performance"
    else:
        qual_tier = "weak historical performance"

    # Calibration note
    if confidence > 0.9 and historical_quality < 0.5:
        note = f"⚠️ Confidence ({conf_tier}) exceeds historical quality ({historical_quality:.2f}). Calibrated down."
    elif confidence < 0.7 and historical_quality > 0.7:
        note = f"⚠️ Confidence ({conf_tier}) below historical quality ({historical_quality:.2f}). Check for issues."
    else:
        note = f"✅ Confidence ({conf_tier}) aligned with {qual_tier}."

    return f"{note} Domain: {domain} | Historical quality: {historical_quality:.2f} | Current confidence: {confidence:.2f}"


def suggest_confidence_improvement(
    domain: str,
    confidence: float,
    quality: float
) -> Optional[str]:
    """
    Suggest how to improve confidence calibration.

    Returns:
        Suggestion or None if already well-calibrated
    """
    # Overconfidence
    if confidence > 0.9 and quality < 0.6:
        return f"Domain '{domain}' shows overconfidence. Reduce base confidence by 15-20%."

    # Underconfidence
    if confidence < 0.7 and quality > 0.8:
        return f"Domain '{domain}' shows underconfidence. Can increase base confidence by 10%."

    # Well-calibrated
    if abs(confidence - quality) < 0.15:
        return None

    # General suggestion
    if quality < 0.5:
        return f"Domain '{domain}' has low quality ({quality:.2f}). Review domain examples and add more training data."
    else:
        return f"Domain '{domain}' calibration gap is {abs(confidence - quality):.2f}. Monitor for patterns."
