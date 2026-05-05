"""
AILEX v11 — Neural Intelligence System
Integrates all v11 improvements over v10.

Architecture:
- LAYER_0: RDT (Recurrent Depth Transformer) — v10 foundation
- LAYER_1-8: Neural decoding layers — v10 BCI architecture
- LAYER_9-15: Deep analysis — v10 critique & synthesis
- LAYER_16: v11 Cross-domain synthesis

v11 Additions:
1. Neural domain detection (semantic similarity vs keywords)
2. Persistent memory (SQLite vs volatile state)
3. Confidence calibration (historical alignment)
4. Active learning loop (feedback-driven improvement)
5. Cross-domain synthesis (3-engine voting system)

Usage:
    from aiox.v11 import ailex_v11

    result = ailex_v11("fix the player bug")
    print(result.synthesis)
    print(result.quality)
    print(result.confidence)
"""
from __future__ import annotations

from typing import Optional, Dict, Any
import asyncio

from .ailex_memory import (
    PersistentHiddenState,
    get_memory_db,
    embed_task,
    cosine_similarity
)
from .ailex_domain import (
    detect_domain_neural,
    get_depth_for_domain,
    DomainPrediction
)
from .ailex_confidence import (
    compute_confidence_calibrated,
    get_quality_tracker,
    get_historical_quality,
    QualityTracker
)
from .ailex_synthesis import (
    ailex_unified,
    ailex_unified_sync,
    SynthesizedResult,
    EngineResult
)
from .ailex_active_learning import (
    ActiveLearningLoop,
    FeedbackType,
    Outcome,
    get_active_learning_loop,
    record_simple_feedback,
    get_learning_summary
)

# Version info
__version__ = "11.0.0"
__all__ = [
    # Main entry points
    "ailex_v11",
    "ailex_v11_sync",

    # Domain detection
    "detect_domain_neural",
    "get_depth_for_domain",
    "DomainPrediction",

    # Memory
    "PersistentHiddenState",
    "get_memory_db",
    "embed_task",
    "cosine_similarity",

    # Confidence
    "compute_confidence_calibrated",
    "get_quality_tracker",
    "get_historical_quality",
    "QualityTracker",

    # Synthesis
    "ailex_unified",
    "ailex_unified_sync",
    "SynthesizedResult",
    "EngineResult",

    # Active learning
    "ActiveLearningLoop",
    "FeedbackType",
    "Outcome",
    "get_active_learning_loop",
    "record_simple_feedback",
    "get_learning_summary",
]


# ── Main Entry Point ─────────────────────────────────────────────────────────

async def ailex_v11(
    task: str,
    domain: Optional[str] = None,
    use_v11_features: bool = True,
    verbose: bool = False
) -> SynthesizedResult:
    """
    Main entry point for AILEX v11.

    Args:
        task: User input
        domain: Pre-detected domain (or None for auto-detection)
        use_v11_features: Enable v11 features (memory, calibration, etc.)
        verbose: Print progress information

    Returns:
        SynthesizedResult with quality, confidence, and synthesis

    Example:
        result = await ailex_v11("fix the broken player")
        if result.quality > 0.8:
            print(f"High quality solution: {result.synthesis}")
        else:
            print(f"Moderate quality (Q={result.quality:.2f}): {result.synthesis}")
    """
    if verbose:
        print(f"[AILEX v11] Processing: {task[:60]}...")

    # Run unified synthesis
    result = await ailex_unified(
        task=task,
        domain=domain,
        use_v11_features=use_v11_features
    )

    if verbose:
        print(f"[AILEX v11] Domain: {result.domain}")
        print(f"[AILEX v11] Quality: {result.quality:.3f}")
        print(f"[AILEX v11] Confidence: {result.confidence:.3f}")
        print(f"[AILEX v11] Agreement: {result.engine_agreement:.3f}")
        if result.conflicts:
            print(f"[AILEX v11] Conflicts: {len(result.conflicts)}")

    return result


def ailex_v11_sync(
    task: str,
    domain: Optional[str] = None,
    use_v11_features: bool = True,
    verbose: bool = False
) -> SynthesizedResult:
    """
    Synchronous wrapper for ailex_v11.

    Same as ailex_v11 but runs synchronously (no await needed).
    """
    return asyncio.run(ailex_v11(task, domain, use_v11_features, verbose))


# ── Quick Feedback Recording ───────────────────────────────────────────────────

def record_success(
    task: str,
    domain: str,
    quality: float,
    confidence: float
) -> int:
    """Record a successful outcome for learning."""
    return record_simple_feedback(task, domain, quality, confidence, success=True)


def record_failure(
    task: str,
    domain: str,
    quality: float,
    confidence: float
) -> int:
    """Record a failed outcome for learning."""
    return record_simple_feedback(task, domain, quality, confidence, success=False)


# ── System Status ─────────────────────────────────────────────────────────────

def get_system_status() -> Dict[str, Any]:
    """
    Get current AILEX v11 system status.

    Returns:
        Status dictionary with metrics
    """
    memory_db = get_memory_db()
    quality_tracker = get_quality_tracker()
    active_learning = get_active_learning_loop()

    # Get task count
    cursor = memory_db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM task_memory")
    total_tasks = cursor.fetchone()[0]

    # Get domain quality stats
    cursor.execute("SELECT domain, avg_quality, call_count FROM domain_quality")
    domain_stats = {}
    for row in cursor.fetchall():
        domain_stats[row[0]] = {
            "avg_quality": row[1],
            "call_count": row[2]
        }

    # Recent learning stats
    learning_stats = active_learning.compute_statistics(days=7)

    return {
        "version": __version__,
        "total_tasks_stored": total_tasks,
        "domains_tracked": len(domain_stats),
        "domain_stats": domain_stats,
        "recent_learning": learning_stats,
        "needs_retraining": active_learning.suggest_retraining() is not None
    }


def print_system_status():
    """Print human-readable system status."""
    status = get_system_status()

    print(f"\n{'='*60}")
    print(f"AILEX v{status['version']} — System Status")
    print(f"{'='*60}")
    print(f"\n📊 Total Tasks Stored: {status['total_tasks_stored']}")
    print(f"🎯 Domains Tracked: {status['domains_tracked']}")

    if status['domain_stats']:
        print(f"\n📈 Domain Performance:")
        for domain, stats in sorted(
            status['domain_stats'].items(),
            key=lambda x: x[1]['call_count'],
            reverse=True
        )[:5]:  # Top 5
            print(f"  {domain}: Q={stats['avg_quality']:.2f}, n={stats['call_count']}")

    recent = status['recent_learning']
    print(f"\n⏱️  Last 7 Days:")
    print(f"  Tasks: {recent['total_tasks']}")
    print(f"  Calibration Error: {recent['calibration_error']:.3f}")

    if status['needs_retraining']:
        print(f"\n⚠️  Retraining recommended")
    else:
        print(f"\n✅ System healthy")

    print(f"{'='*60}\n")


__all__ += ["ailex_v11", "ailex_v11_sync", "record_success", "record_failure",
            "get_system_status", "print_system_status"]
