"""
AILEX v11 — Cross-Domain Synthesis Engine
Meta-orchestrator that runs RDT + Deep + Creative in parallel and synthesizes results.

Key improvements:
- Parallel execution of all 3 engines
- Voting system for quality/confidence
- Emergent synthesis (LAYER_16) combining insights
- Conflict resolution when engines disagree
- Unified response format
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Import v10 engines (we'll extend them)
try:
    from ..ailex_rdt import rdt_run, RDTResult
    from ..ailex_deep import run_deep_layers, DeepAnalysis
    from ..ailex_creative import run_deep_layers as run_creative_layers
except ImportError:
    # Fallback for standalone testing
    rdt_run = None
    run_deep_layers = None
    run_creative_layers = None

from .ailex_memory import PersistentHiddenState, get_memory_db
from .ailex_domain import detect_domain_neural, get_depth_for_domain
from .ailex_confidence import compute_confidence_calibrated

# ── Engine Result Types ───────────────────────────────────────────────────────

class EngineType(Enum):
    RDT = "rdt"
    DEEP = "deep"
    CREATIVE = "creative"


@dataclass
class EngineResult:
    """Standardized result from any engine."""
    engine: EngineType
    task: str
    domain: str
    quality: float
    confidence: float
    insight: str
    recommendations: List[str]
    raw_output: Dict[str, Any]
    tokens_used: int = 0
    execution_time: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "engine": self.engine.value,
            "task": self.task,
            "domain": self.domain,
            "quality": self.quality,
            "confidence": self.confidence,
            "insight": self.insight,
            "recommendations": self.recommendations,
            "tokens_used": self.tokens_used,
            "execution_time": self.execution_time
        }


@dataclass
class SynthesizedResult:
    """Final synthesized result from all engines."""
    task: str
    domain: str
    quality: float
    confidence: float
    synthesis: str
    insights: Dict[str, str]  # per-engine insights
    recommendations: List[str]
    engine_agreement: float  # 0-1, how much engines agree
    conflicts: List[str]  # descriptions of conflicts
    tokens_used: int
    execution_time: float
    voting_summary: Dict[str, float]


# ── Parallel Execution ───────────────────────────────────────────────────────

async def run_engine_rdt(
    task: str,
    domain: str,
    state: PersistentHiddenState
) -> EngineResult:
    """Run RDT engine (v10 compatible, v11 enhanced)."""
    import time
    start_time = time.time()

    if rdt_run is None:
        # Fallback if v10 not available
        return EngineResult(
            engine=EngineType.RDT,
            task=task,
            domain=domain,
            quality=0.5,
            confidence=0.7,
            insight="RDT engine not available (using fallback)",
            recommendations=["Install v10 RDT engine"],
            raw_output={}
        )

    # Run RDT with v11 enhanced state
    depth = get_depth_for_domain(domain, state.confidence)
    rdt_result: RDTResult = rdt_run(task, domain, force_depth=depth)

    # Convert to EngineResult
    return EngineResult(
        engine=EngineType.RDT,
        task=task,
        domain=domain,
        quality=rdt_result.quality,
        confidence=rdt_result.confidence,
        insight=rdt_result.synthesis,
        recommendations=rdt_result.recommendations,
        raw_output=rdt_result.__dict__,
        tokens_used=rdt_result.total_tokens,
        execution_time=time.time() - start_time
    )


async def run_engine_deep(
    task: str,
    domain: str,
    state: PersistentHiddenState
) -> EngineResult:
    """Run Deep engine (v10 16-layer analysis)."""
    import time
    start_time = time.time()

    if run_deep_layers is None:
        return EngineResult(
            engine=EngineType.DEEP,
            task=task,
            domain=domain,
            quality=0.5,
            confidence=0.7,
            insight="Deep engine not available (using fallback)",
            recommendations=["Install v10 Deep engine"],
            raw_output={}
        )

    # Run Deep analysis
    deep_result: DeepAnalysis = run_deep_layers(task, domain)

    # Compute quality from constitutional score
    quality = deep_result.critique.score if deep_result.critique else 0.5

    return EngineResult(
        engine=EngineType.DEEP,
        task=task,
        domain=domain,
        quality=quality,
        confidence=0.85,  # Deep typically has high confidence
        insight=deep_result.synthesis if hasattr(deep_result, 'synthesis') else "Deep analysis complete",
        recommendations=deep_result.fixes if hasattr(deep_result, 'fixes') else [],
        raw_output=deep_result.__dict__,
        execution_time=time.time() - start_time
    )


async def run_engine_creative(
    task: str,
    domain: str,
    state: PersistentHiddenState
) -> EngineResult:
    """Run Creative engine (v10 24-layer universal intelligence)."""
    import time
    start_time = time.time()

    if run_creative_layers is None:
        return EngineResult(
            engine=EngineType.CREATIVE,
            task=task,
            domain=domain,
            quality=0.5,
            confidence=0.7,
            insight="Creative engine not available (using fallback)",
            recommendations=["Install v10 Creative engine"],
            raw_output={}
        )

    # Run Creative analysis
    creative_result = run_creative_layers(task, domain)

    # Compute quality from aesthetic score
    quality = creative_result.get("aesthetic_score", 0.5)

    return EngineResult(
        engine=EngineType.CREATIVE,
        task=task,
        domain=domain,
        quality=quality,
        confidence=0.80,  # Creative typically has good confidence
        insight=creative_result.get("synthesis", "Creative analysis complete"),
        recommendations=creative_result.get("recommendations", []),
        raw_output=creative_result,
        execution_time=time.time() - start_time
    )


async def run_all_engines(
    task: str,
    domain: str,
    state: PersistentHiddenState
) -> List[EngineResult]:
    """Run all 3 engines in parallel."""
    results = await asyncio.gather(
        run_engine_rdt(task, domain, state),
        run_engine_deep(task, domain, state),
        run_engine_creative(task, domain, state),
        return_exceptions=True
    )

    # Filter out exceptions
    valid_results = []
    for result in results:
        if isinstance(result, Exception):
            # Log error but don't fail completely
            print(f"Engine error: {result}")
            continue
        valid_results.append(result)

    return valid_results


# ── Synthesis Logic ─────────────────────────────────────────────────────────

def compute_voting_weights(
    domain: str,
    results: List[EngineResult]
) -> Dict[EngineType, float]:
    """
    Compute voting weights for each engine based on domain and performance.

    Different engines excel at different domains:
    - RDT: Best for bug, code, testing (practical domains)
    - Deep: Best for architecture, security, review (critical domains)
    - Creative: Best for design, art, philosophy (creative domains)
    """
    # Base weights
    base_weights = {
        EngineType.RDT: 0.4,
        EngineType.DEEP: 0.3,
        EngineType.CREATIVE: 0.3
    }

    # Domain-specific adjustments
    domain_adjustments = {
        # Engineering domains → RDT priority
        "bug": {EngineType.RDT: 0.5, EngineType.DEEP: 0.3, EngineType.CREATIVE: 0.2},
        "code": {EngineType.RDT: 0.5, EngineType.DEEP: 0.3, EngineType.CREATIVE: 0.2},
        "testing": {EngineType.RDT: 0.5, EngineType.DEEP: 0.3, EngineType.CREATIVE: 0.2},

        # Critical domains → Deep priority
        "architecture": {EngineType.RDT: 0.3, EngineType.DEEP: 0.5, EngineType.CREATIVE: 0.2},
        "security": {EngineType.RDT: 0.2, EngineType.DEEP: 0.6, EngineType.CREATIVE: 0.2},
        "deploy": {EngineType.RDT: 0.3, EngineType.DEEP: 0.5, EngineType.CREATIVE: 0.2},

        # Creative domains → Creative priority
        "design": {EngineType.RDT: 0.2, EngineType.DEEP: 0.3, EngineType.CREATIVE: 0.5},
        "art": {EngineType.RDT: 0.1, EngineType.DEEP: 0.3, EngineType.CREATIVE: 0.6},
        "philosophy": {EngineType.RDT: 0.2, EngineType.DEEP: 0.3, EngineType.CREATIVE: 0.5},

        # Balanced domains → equal weights
        "feature": {EngineType.RDT: 0.35, EngineType.DEEP: 0.35, EngineType.CREATIVE: 0.3},
        "performance": {EngineType.RDT: 0.4, EngineType.DEEP: 0.4, EngineType.CREATIVE: 0.2},
        "strategy": {EngineType.RDT: 0.3, EngineType.DEEP: 0.4, EngineType.CREATIVE: 0.3},
    }

    # Get domain-specific weights or use base
    weights = domain_adjustments.get(domain, base_weights)

    return weights


def synthesize_results(
    task: str,
    domain: str,
    results: List[EngineResult],
    state: PersistentHiddenState
) -> SynthesizedResult:
    """
    Synthesize results from all engines into unified response.

    This is LAYER_16 (Emergent Synthesis) in action.
    """
    if not results:
        return SynthesizedResult(
            task=task,
            domain=domain,
            quality=0.0,
            confidence=0.0,
            synthesis="All engines failed to produce results",
            insights={},
            recommendations=[],
            engine_agreement=0.0,
            conflicts=["No engine results available"],
            tokens_used=0,
            execution_time=0.0,
            voting_summary={}
        )

    # Compute voting weights
    weights = compute_voting_weights(domain, results)

    # Extract per-engine insights
    insights = {}
    for result in results:
        insights[result.engine.value] = result.insight

    # Compute weighted quality and confidence
    total_weight = 0.0
    weighted_quality = 0.0
    weighted_confidence = 0.0
    voting_summary = {}

    for result in results:
        weight = weights.get(result.engine, 0.33)
        weighted_quality += result.quality * weight
        weighted_confidence += result.confidence * weight
        total_weight += weight
        voting_summary[result.engine.value] = weight

    if total_weight > 0:
        final_quality = weighted_quality / total_weight
        final_confidence = weighted_confidence / total_weight
    else:
        final_quality = 0.5
        final_confidence = 0.5

    # Gather all recommendations
    all_recommendations = []
    for result in results:
        all_recommendations.extend(result.recommendations)

    # Compute engine agreement (variance in quality scores)
    qualities = [r.quality for r in results]
    if len(qualities) > 1:
        mean_quality = sum(qualities) / len(qualities)
        variance = sum((q - mean_quality) ** 2 for q in qualities) / len(qualities)
        std_dev = variance ** 0.5
        # Agreement = 1 - (normalized std dev)
        agreement = max(0.0, 1.0 - (std_dev / 0.5))
    else:
        agreement = 1.0

    # Detect conflicts
    conflicts = []
    if agreement < 0.7:
        # Significant disagreement
        for i, r1 in enumerate(results):
            for r2 in results[i+1:]:
                quality_diff = abs(r1.quality - r2.quality)
                if quality_diff > 0.3:
                    conflicts.append(
                        f"{r1.engine.value} (quality={r1.quality:.2f}) vs "
                        f"{r2.engine.value} (quality={r2.quality:.2f})"
                    )

    # LAYER_16 Emergent Synthesis: Generate unified insight
    synthesis = generate_emergent_synthesis(
        task,
        domain,
        insights,
        final_quality,
        agreement
    )

    # Total metrics
    total_tokens = sum(r.tokens_used for r in results)
    total_time = sum(r.execution_time for r in results)

    return SynthesizedResult(
        task=task,
        domain=domain,
        quality=final_quality,
        confidence=final_confidence,
        synthesis=synthesis,
        insights=insights,
        recommendations=all_recommendations,
        engine_agreement=agreement,
        conflicts=conflicts,
        tokens_used=total_tokens,
        execution_time=total_time,
        voting_summary=voting_summary  # Already uses engine.value as keys
    )


def generate_emergent_synthesis(
    task: str,
    domain: str,
    insights: Dict[str, str],
    quality: float,
    agreement: float
) -> str:
    """
    Generate emergent synthesis (LAYER_16).

    Combines insights from all engines to find non-obvious patterns.
    """
    # Start with highest-quality engine's insight
    sorted_engines = sorted(
        insights.items(),
        key=lambda x: len(x[1]),  # Longer insights typically more detailed
        reverse=True
    )

    if not sorted_engines:
        return "No synthesis available"

    # Primary insight
    primary_engine, primary_insight = sorted_engines[0]

    # Build synthesis
    synthesis_parts = [
        f"**Unified Analysis (Quality: {quality:.2f}, Agreement: {agreement:.2f})**\n",
        f"Primary insight from {primary_engine.upper()} engine:\n{primary_insight}\n"
    ]

    # Add supporting insights if agreement is high
    if agreement > 0.7 and len(sorted_engines) > 1:
        synthesis_parts.append("\n**Supporting insights from other engines:**\n")
        for engine, insight in sorted_engines[1:]:  # Max 2 supporting
            synthesis_parts.append(f"- {engine.upper()}: {insight[:200]}...\n")

    # Add conflict note if disagreement
    if agreement < 0.7:
        synthesis_parts.append(f"\n⚠️ **Note:** Engines show significant disagreement (agreement: {agreement:.2f}). Reviewing conflicts and synthesizing best elements from each approach.\n")

    return "".join(synthesis_parts)


# ── Main Entry Point ─────────────────────────────────────────────────────────

async def ailex_unified(
    task: str,
    domain: Optional[str] = None,
    use_v11_features: bool = True
) -> SynthesizedResult:
    """
    Main entry point for AILEX v11 unified execution.

    Args:
        task: User input
        domain: Pre-detected domain (or None for auto-detection)
        use_v11_features: Enable v11 features (memory, calibration, etc.)

    Returns:
        Synthesized result from all engines
    """
    import time
    start_time = time.time()

    # Domain detection (v11 neural or v10 fallback)
    if domain is None:
        if use_v11_features:
            prediction = detect_domain_neural(task)
            domain = prediction.domain
        else:
            # Fallback to v10 keyword detection
            from .ailex_domain import detect_domain_keywords
            domain = detect_domain_keywords(task)

    # Create persistent state (v11)
    if use_v11_features:
        state = PersistentHiddenState(
            task=task,
            domain=domain,
            project_context={},  # Would load from DB
        )

        # Find similar tasks from memory
        memory_db = get_memory_db()
        similar = state.find_similar_tasks(memory_db, threshold=0.75)
        if similar:
            # Adjust confidence based on similar tasks
            avg_sim_quality = sum(s["quality"] for s in similar) / len(similar)
            state.quality = avg_sim_quality
    else:
        # Use v10 volatile state
        from ..ailex_rdt import HiddenState
        state = HiddenState(task=task, domain=domain)  # type: ignore

    # Run all engines in parallel
    results = await run_all_engines(task, domain, state)

    # Synthesize results
    synthesized = synthesize_results(task, domain, results, state)

    # Save to memory if v11 enabled
    if use_v11_features:
        memory_db = get_memory_db()
        from .ailex_memory import TaskMemory
        from datetime import datetime

        # Save this task for future learning
        memory = TaskMemory(
            task=task,
            task_vector=state.task_vector,
            domain=domain,
            confidence=synthesized.confidence,
            quality=synthesized.quality,
            outcome="success",  # Would be updated by user feedback
            user_rating=None,  # Would be updated by user feedback
            timestamp=datetime.now().isoformat(),
            solution=synthesized.synthesis
        )
        memory_db.save_task(memory)

        # Update domain quality
        memory_db.update_domain_quality(domain, synthesized.quality)

    return synthesized


# ── Synchronous Wrapper ──────────────────────────────────────────────────────

def ailex_unified_sync(
    task: str,
    domain: Optional[str] = None,
    use_v11_features: bool = True
) -> SynthesizedResult:
    """Synchronous wrapper for ailex_unified."""
    return asyncio.run(ailex_unified(task, domain, use_v11_features))
