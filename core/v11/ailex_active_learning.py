"""
AILEX v11 — Active Learning Loop
Implements feedback-driven improvement: user outcomes → model recalibration.

Key improvements:
- User feedback collection (thumbs up/down, ratings)
- Automatic quality tracking per domain
- Failure analysis and pattern detection
- Dynamic threshold adjustment
- Retraining triggers
"""
from __future__ import annotations

import json
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import statistics

from .ailex_memory import get_memory_db, TaskMemory, cosine_similarity
from .ailex_confidence import get_quality_tracker, get_historical_quality
from .ailex_domain import detect_domain_neural, DOMAIN_EXAMPLES

_ROOT = os.path.dirname(os.path.abspath(__file__))

# ── Feedback Types ───────────────────────────────────────────────────────────

class FeedbackType(Enum):
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    RATING_1_10 = "rating_1_10"
    CORRECTION = "correction"
    REFACTOR = "refactor"
    DEPLOY_SUCCESS = "deploy_success"
    DEPLOY_FAILURE = "deploy_failure"


class Outcome(Enum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILURE = "failure"


@dataclass
class FeedbackEvent:
    """Single feedback event from user or system."""
    task_id: int
    task: str
    domain: str
    predicted_quality: float
    predicted_confidence: float
    feedback_type: FeedbackType
    rating: Optional[float]  # 0-10 for rating type
    user_correction: Optional[str]
    timestamp: str
    outcome: Outcome
    execution_time: float

    def to_dict(self) -> Dict:
        return {
            "task_id": self.task_id,
            "task": self.task,
            "domain": self.domain,
            "predicted_quality": self.predicted_quality,
            "predicted_confidence": self.predicted_confidence,
            "feedback_type": self.feedback_type.value,
            "rating": self.rating,
            "user_correction": self.user_correction,
            "timestamp": self.timestamp,
            "outcome": self.outcome.value,
            "execution_time": self.execution_time
        }


# ── Failure Analysis ─────────────────────────────────────────────────────────

@dataclass
class FailurePattern:
    """Pattern detected in failures."""
    pattern_id: str
    description: str
    affected_domains: List[str]
    frequency: int
    last_seen: str
    avg_confidence_when_failed: float
    suggested_fix: str


class FailureAnalyzer:
    """Analyzes failures to detect patterns."""

    def __init__(self):
        self.patterns: List[FailurePattern] = []
        self.failure_history: List[FeedbackEvent] = []

    def record_failure(self, event: FeedbackEvent):
        """Record a failure for analysis."""
        if event.outcome != Outcome.SUCCESS:
            self.failure_history.append(event)

    def detect_patterns(self) -> List[FailurePattern]:
        """
        Detect recurring failure patterns.

        Returns:
            List of FailurePattern objects
        """
        if not self.failure_history:
            return []

        patterns = []

        # Pattern 1: Overconfidence in low-quality domains
        by_domain: Dict[str, List[FeedbackEvent]] = {}
        for event in self.failure_history:
            if event.domain not in by_domain:
                by_domain[event.domain] = []
            by_domain[event.domain].append(event)

        for domain, events in by_domain.items():
            if len(events) >= 3:  # Only report if 3+ failures
                avg_conf = statistics.mean(e.predicted_confidence for e in events)
                avg_qual = statistics.mean(e.predicted_quality for e in events)

                if avg_conf > 0.8 and avg_qual < 0.5:
                    patterns.append(FailurePattern(
                        pattern_id=f"overconfidence_{domain}",
                        description=f"System consistently overconfident in {domain} domain",
                        affected_domains=[domain],
                        frequency=len(events),
                        last_seen=max(e.timestamp for e in events),
                        avg_confidence_when_failed=avg_conf,
                        suggested_fix=f"Reduce base confidence for {domain} by 20-30%"
                    ))

        # Pattern 2: Vague task failures
        vague_failures = [e for e in self.failure_history if e.domain == "vague"]
        if len(vague_failures) >= 5:
            patterns.append(FailurePattern(
                pattern_id="vague_task_detection",
                description="Too many vague tasks passing initial filters",
                affected_domains=["vague"],
                frequency=len(vague_failures),
                last_seen=max(e.timestamp for e in vague_failures),
                avg_confidence_when_failed=statistics.mean(e.predicted_confidence for e in vague_failures),
                suggested_fix="Lower threshold for asking clarification, add 'vague' domain examples"
            ))

        # Pattern 3: High execution time with low quality
        slow_failures = [e for e in self.failure_history if e.execution_time > 30 and e.predicted_quality < 0.5]
        if len(slow_failures) >= 3:
            patterns.append(FailurePattern(
                pattern_id="slow_low_quality",
                description="Tasks taking >30s but producing low quality",
                affected_domains=list(set(e.domain for e in slow_failures)),
                frequency=len(slow_failures),
                last_seen=max(e.timestamp for e in slow_failures),
                avg_confidence_when_failed=statistics.mean(e.predicted_confidence for e in slow_failures),
                suggested_fix="Implement early halt when quality plateau detected, add timeout"
            ))

        self.patterns = patterns
        return patterns


# ── Active Learning Loop ─────────────────────────────────────────────────────

class ActiveLearningLoop:
    """
    Main active learning system.

    Collects feedback → detects patterns → recalibrates → triggers retraining
    """

    def __init__(self):
        self.memory_db = get_memory_db()
        self.quality_tracker = get_quality_tracker()
        self.failure_analyzer = FailureAnalyzer()
        self.recalibration_triggers: Dict[str, int] = {}

    def record_feedback(
        self,
        task: str,
        domain: str,
        predicted_quality: float,
        predicted_confidence: float,
        feedback_type: FeedbackType,
        rating: Optional[float] = None,
        user_correction: Optional[str] = None,
        execution_time: float = 0.0
    ) -> int:
        """
        Record user feedback for a task.

        Returns:
            Task ID in memory database
        """
        # Determine outcome
        if feedback_type == FeedbackType.THUMBS_UP or feedback_type == FeedbackType.DEPLOY_SUCCESS:
            outcome = Outcome.SUCCESS
            actual_quality = predicted_quality * 1.1  # Boost if confirmed good
        elif feedback_type == FeedbackType.THUMBS_DOWN or feedback_type == FeedbackType.DEPLOY_FAILURE:
            outcome = Outcome.FAILURE
            actual_quality = predicted_quality * 0.5  # Reduce if confirmed bad
        elif rating is not None:
            if rating >= 7:
                outcome = Outcome.SUCCESS
                actual_quality = rating / 10.0
            elif rating >= 4:
                outcome = Outcome.PARTIAL
                actual_quality = rating / 10.0
            else:
                outcome = Outcome.FAILURE
                actual_quality = rating / 10.0
        else:
            outcome = Outcome.PARTIAL
            actual_quality = predicted_quality

        # Create feedback event
        event = FeedbackEvent(
            task_id=0,  # Will be set after save
            task=task,
            domain=domain,
            predicted_quality=predicted_quality,
            predicted_confidence=predicted_confidence,
            feedback_type=feedback_type,
            rating=rating,
            user_correction=user_correction,
            timestamp=datetime.now().isoformat(),
            outcome=outcome,
            execution_time=execution_time
        )

        # Save to memory
        from .ailex_memory import embed_task
        memory = TaskMemory(
            task=task,
            task_vector=embed_task(task),
            domain=domain,
            confidence=predicted_confidence,
            quality=actual_quality,
            outcome=outcome.value,
            user_rating=rating,
            timestamp=datetime.now().isoformat(),
            solution=user_correction
        )
        task_id = self.memory_db.save_task(memory)
        event.task_id = task_id

        # Record in quality tracker
        self.quality_tracker.record_prediction(domain, predicted_quality, predicted_confidence)
        self.quality_tracker.record_actual(domain, actual_quality, rating)

        # Record failure if applicable
        if outcome != Outcome.SUCCESS:
            self.failure_analyzer.record_failure(event)

        # Update domain quality
        self.memory_db.update_domain_quality(domain, actual_quality)

        return task_id

    def check_recalibration_needed(self) -> List[str]:
        """
        Check which domains need recalibration.

        Returns:
            List of domain names that need recalibration
        """
        need_recal = []

        # Get all domains from memory
        cursor = self.memory_db.conn.cursor()
        cursor.execute("SELECT DISTINCT domain FROM task_memory")
        domains = [row[0] for row in cursor.fetchall()]

        for domain in domains:
            if self.quality_tracker.should_recalibrate(domain):
                need_recal.append(domain)

        return need_recal

    def get_recalibration_recommendations(self) -> Dict[str, str]:
        """
        Get recommendations for recalibration.

        Returns:
            Dict mapping domain → recommendation
        """
        recommendations = {}

        # Get failure patterns
        patterns = self.failure_analyzer.detect_patterns()
        for pattern in patterns:
            for domain in pattern.affected_domains:
                recommendations[domain] = pattern.suggested_fix

        # Get quality tracker recommendations
        need_recal = self.check_recalibration_needed()
        for domain in need_recal:
            if domain not in recommendations:
                adjustment = self.quality_tracker.get_recommended_adjustment(domain)
                if adjustment != 1.0:
                    recommendations[domain] = f"Adjust quality by {adjustment:.2f}"

        return recommendations

    def compute_statistics(self, days: int = 7) -> Dict:
        """
        Compute learning statistics over time window.

        Args:
            days: Number of days to look back

        Returns:
            Statistics dictionary
        """
        cursor = self.memory_db.conn.cursor()
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()

        # Total tasks
        cursor.execute("""
            SELECT COUNT(*) FROM task_memory
            WHERE timestamp > ?
        """, (cutoff,))
        total_tasks = cursor.fetchone()[0]

        # By domain
        cursor.execute("""
            SELECT domain, COUNT(*), AVG(quality)
            FROM task_memory
            WHERE timestamp > ?
            GROUP BY domain
        """, (cutoff,))
        by_domain = {}
        for row in cursor.fetchall():
            by_domain[row[0]] = {
                "count": row[1],
                "avg_quality": row[2]
            }

        # By outcome
        cursor.execute("""
            SELECT outcome, COUNT(*)
            FROM task_memory
            WHERE timestamp > ?
            GROUP BY outcome
        """, (cutoff,))
        by_outcome = {row[0]: row[1] for row in cursor.fetchall()}

        # Confidence calibration error
        cursor.execute("""
            SELECT AVG(ABS(confidence - quality))
            FROM task_memory
            WHERE timestamp > ?
        """, (cutoff,))
        calibration_error = cursor.fetchone()[0] or 0.0

        return {
            "period_days": days,
            "total_tasks": total_tasks,
            "by_domain": by_domain,
            "by_outcome": by_outcome,
            "calibration_error": calibration_error,
            "failure_patterns": len(self.failure_analyzer.detect_patterns())
        }

    def suggest_retraining(self) -> Optional[str]:
        """
        Check if retraining is needed and suggest what to retrain.

        Returns:
            Retraining suggestion or None
        """
        stats = self.compute_statistics(days=7)

        # Condition 1: High calibration error
        if stats["calibration_error"] > 0.3:
            return f"High calibration error ({stats['calibration_error']:.2f}). Retrain confidence calibration."

        # Condition 2: Many failure patterns
        if stats["failure_patterns"] > 5:
            return f"Too many failure patterns ({stats['failure_patterns']}). Review domain examples and thresholds."

        # Condition 3: Low success rate
        success_rate = stats["by_outcome"].get("success", 0) / max(stats["total_tasks"], 1)
        if success_rate < 0.6:
            return f"Low success rate ({success_rate:.1%}). Review system behavior across domains."

        # Condition 4: Domain-specific issues
        recommendations = self.get_recalibration_recommendations()
        if len(recommendations) > 3:
            return f"Multiple domains need recalibration: {', '.join(recommendations.keys())}"

        return None

    def export_training_data(self, domain: Optional[str] = None) -> List[Dict]:
        """
        Export data for retraining.

        Args:
            domain: Filter by domain (None = all)

        Returns:
            List of training examples
        """
        cursor = self.memory_db.conn.cursor()

        if domain:
            cursor.execute("""
                SELECT task, domain, quality, confidence, outcome, solution
                FROM task_memory
                WHERE domain = ?
                ORDER BY timestamp DESC
            """, (domain,))
        else:
            cursor.execute("""
                SELECT task, domain, quality, confidence, outcome, solution
                FROM task_memory
                ORDER BY timestamp DESC
            """)

        training_data = []
        for row in cursor.fetchall():
            training_data.append({
                "task": row[0],
                "domain": row[1],
                "quality": row[2],
                "confidence": row[3],
                "outcome": row[4],
                "solution": row[5]
            })

        return training_data


# ── Singleton ────────────────────────────────────────────────────────────────

_active_learning_loop: Optional[ActiveLearningLoop] = None

def get_active_learning_loop() -> ActiveLearningLoop:
    """Get singleton active learning loop."""
    global _active_learning_loop
    if _active_learning_loop is None:
        _active_learning_loop = ActiveLearningLoop()
    return _active_learning_loop


# ── Convenience Functions ───────────────────────────────────────────────────

def record_simple_feedback(
    task: str,
    domain: str,
    quality: float,
    confidence: float,
    success: bool
) -> int:
    """
    Simple feedback recording (success/failure).

    Returns:
        Task ID
    """
    loop = get_active_learning_loop()
    feedback_type = FeedbackType.THUMBS_UP if success else FeedbackType.THUMBS_DOWN
    return loop.record_feedback(
        task=task,
        domain=domain,
        predicted_quality=quality,
        predicted_confidence=confidence,
        feedback_type=feedback_type
    )


def get_learning_summary() -> str:
    """
    Get human-readable summary of learning progress.

    Returns:
        Formatted summary string
    """
    loop = get_active_learning_loop()
    stats = loop.compute_statistics(days=7)

    lines = [
        "📊 AILEX v11 — Learning Summary (Last 7 Days)",
        "",
        f"Total Tasks: {stats['total_tasks']}",
        f"Calibration Error: {stats['calibration_error']:.3f}",
        f"Failure Patterns: {stats['failure_patterns']}",
        "",
        "By Domain:"
    ]

    for domain, data in sorted(stats["by_domain"].items(), key=lambda x: x[1]["count"], reverse=True):
        lines.append(f"  {domain}: {data['count']} tasks, avg quality {data['avg_quality']:.2f}")

    lines.append("")
    lines.append("By Outcome:")
    for outcome, count in stats["by_outcome"].items():
        lines.append(f"  {outcome}: {count}")

    retrain_suggestion = loop.suggest_retraining()
    if retrain_suggestion:
        lines.append("")
        lines.append(f"⚠️ Retraining Suggested: {retrain_suggestion}")
    else:
        lines.append("")
        lines.append("✅ No retraining needed")

    return "\n".join(lines)
