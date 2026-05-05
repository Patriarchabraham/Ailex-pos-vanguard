"""
AILEX v6.0 — Ultra Premium Pipeline
====================================

Complete pipeline with caching, quality gates, logging,
metrics, and multi-agent orchestration.
"""

import hashlib
import json
import time
import uuid
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Callable
from datetime import datetime
from pathlib import Path
import sqlite3

from .types import AgentResponse, Quality, Domain, get_agents_for_domain
from .config import AilexConfig, DEFAULT_CONFIG, DOMAIN_CONFIG
from .agents import AgentPool, AgentCallConfig
from .core import RecurrentCore, HiddenState, LoRADepthAdapter, HaltingUnit

# =============================================================================
# PIPELINE CACHE
# =============================================================================

class PipelineCache:
    """Intelligent caching for pipeline results."""

    def __init__(self, config: AilexConfig):
        self.config = config
        self.cache_dir = Path(config.memory_db_path).parent / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_key(self, task: str, domain: str, agents: List[str]) -> str:
        """Generate cache key from inputs."""
        key_data = f"{task}:{domain}:{','.join(sorted(agents))}"
        return hashlib.sha256(key_data.encode()).hexdigest()

    def get(self, task: str, domain: str, agents: List[str]) -> Optional[Any]:
        """Get cached result if available."""
        cache_file = self.cache_dir / f"{self._get_cache_key(task, domain, agents)}.json"

        if cache_file.exists():
            # Check TTL
            age = time.time() - cache_file.stat().st_mtime
            if age < self.config.cache_ttl:
                try:
                    with open(cache_file, "r") as f:
                        data = json.load(f)
                    return data
                except Exception:
                    pass

        return None

    def set(self, task: str, domain: str, agents: List[str], result: Any) -> None:
        """Cache result."""
        cache_file = self.cache_dir / f"{self._get_cache_key(task, domain, agents)}.json"

        try:
            with open(cache_file, "w") as f:
                json.dump(result, f, default=str)
        except Exception:
            pass

    def clear(self) -> None:
        """Clear all cache."""
        for file in self.cache_dir.glob("*.json"):
            file.unlink()


# =============================================================================
# QUALITY GATE
# =============================================================================

class QualityGate:
    """Quality gate for filtering low-quality responses."""

    def __init__(self, threshold: float = 0.70):
        self.threshold = threshold

    def check(self, response: AgentResponse) -> tuple[bool, str]:
        """
        Check if response passes quality gate.

        Returns:
            (passed, reason)
        """
        if response.confidence < self.threshold:
            return False, f"Confidence {response.confidence:.2f} below threshold {self.threshold}"

        if response.quality == Quality.POOR:
            return False, "Quality rating is POOR"

        return True, "passed"

    def filter_responses(self, responses: List[AgentResponse]) -> List[AgentResponse]:
        """Filter responses that pass quality gate."""
        return [r for r in responses if self.check(r)[0]]


# =============================================================================
# PIPELINE LOGGER
# =============================================================================

class PipelineLogger:
    """Structured logger for pipeline execution."""

    def __init__(self, config: AilexConfig):
        self.config = config
        self.log_file = Path(config.log_file).expanduser()

        # Create log directory
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log(self, level: str, message: str, metadata: Optional[Dict] = None) -> None:
        """Write structured log entry."""
        if not getattr(self.config, 'enable_logging', True):
            return

        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level.upper(),
            "message": message,
            "metadata": metadata or {},
        }

        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass


# =============================================================================
# PIPELINE METRICS
# =============================================================================

class PipelineMetrics:
    """Metrics collection for pipeline execution."""

    def __init__(self, config: AilexConfig):
        self.config = config
        self.metrics: Dict[str, Any] = {
            "pipeline_calls": 0,
            "cache_hits": 0,
            "quality_gate_blocks": 0,
            "total_execution_time": 0.0,
            "agent_calls": {},
            "domain_calls": {},
        }

    def record_call(self, domain: str, agents: List[str]) -> None:
        """Record pipeline call."""
        self.metrics["pipeline_calls"] += 1
        self.metrics["domain_calls"][domain] = \
            self.metrics["domain_calls"].get(domain, 0) + 1

        for agent in agents:
            self.metrics["agent_calls"][agent] = \
                self.metrics["agent_calls"].get(agent, 0) + 1

    def record_cache_hit(self) -> None:
        """Record cache hit."""
        self.metrics["cache_hits"] += 1

    def record_quality_block(self) -> None:
        """Record quality gate block."""
        self.metrics["quality_gate_blocks"] += 1

    def record_execution_time(self, time: float) -> None:
        """Record execution time."""
        self.metrics["total_execution_time"] += time

    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        total = self.metrics["pipeline_calls"]
        if total == 0:
            return self.metrics

        return {
            **self.metrics,
            "avg_execution_time": self.metrics["total_execution_time"] / total,
            "cache_hit_rate": self.metrics["cache_hits"] / total,
            "quality_block_rate": self.metrics["quality_gate_blocks"] / total,
        }


# =============================================================================
# MAIN PIPELINE
# =============================================================================

@dataclass
class PipelineResult:
    """Ultra-premium pipeline execution result."""
    success: bool
    responses: List[AgentResponse]
    synthesis: Optional[str] = None
    trace_id: Optional[str] = None
    execution_time: float = 0.0
    cache_hit: bool = False
    quality_filtered: int = 0
    waves_completed: int = 0
    hidden_state: Optional[HiddenState] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class AilexPipeline:
    """
    Ultra-premium pipeline with complete orchestration:
    - Intelligent caching
    - Quality gates
    - Structured logging
    - Metrics collection
    - Multi-agent coordination
    - Recurrent processing
    """

    def __init__(self, config: Optional[AilexConfig] = None):
        self.config = config or DEFAULT_CONFIG
        self.trace_id = str(uuid.uuid4())

        # Initialize components
        self.cache = PipelineCache(self.config) if getattr(self.config, 'enable_cache', True) else None
        self.quality_gate = QualityGate(self.config.quality_threshold)
        self.logger = PipelineLogger(self.config)
        self.metrics = PipelineMetrics(self.config)

        # Initialize core components
        self.agent_pool = AgentPool(self.config)
        self.recurrent_core = RecurrentCore(
            config=self.config,
            agent_pool=self.agent_pool,
            depth_adapter=LoRADepthAdapter(min_depth=1, max_depth=5),
            halting_unit=HaltingUnit(confidence_threshold=0.97),
        )

    def run(
        self,
        task: str,
        domain: str,
        agents: Optional[List[str]] = None,
        context: Optional[str] = None,
        max_waves: int = 5,
    ) -> PipelineResult:
        """
        Run complete pipeline with all stages.

        Args:
            task: Task description
            domain: Task domain
            agents: List of agent names (auto-detected if None)
            context: Additional context
            max_waves: Maximum processing waves

        Returns:
            PipelineResult with all responses and metadata
        """
        start_time = time.time()

        # Detect agents if not provided
        if agents is None:
            try:
                domain_enum = Domain(domain.lower())
                agents = get_agents_for_domain(domain_enum)
            except ValueError:
                agents = ["ORION", "DEX"]

        # Check cache
        cache_hit = False
        if self.cache:
            cached = self.cache.get(task, domain, agents)
            if cached:
                cache_hit = True
                self.metrics.record_cache_hit()
                self.logger.log("INFO", "Cache hit", {"task": task[:50]})

                return PipelineResult(
                    success=True,
                    responses=[AgentResponse.from_dict(r) for r in cached["responses"]],
                    synthesis=cached.get("synthesis"),
                    trace_id=self.trace_id,
                    execution_time=time.time() - start_time,
                    cache_hit=True,
                )

        # Record metrics
        self.metrics.record_call(domain, agents)
        self.logger.log("INFO", "Pipeline started", {
            "trace_id": self.trace_id,
            "domain": domain,
            "agents": agents,
            "task_length": len(task),
        })

        # Run recurrent processing
        try:
            responses, hidden_state = self.recurrent_core.process(
                agents=agents,
                task=task,
                domain=domain,
                context=context,
                max_waves=max_waves,
            )

            # Apply quality gate
            quality_filtered = len(responses)
            responses = self.quality_gate.filter_responses(responses)
            quality_filtered -= len(responses)

            if quality_filtered > 0:
                self.metrics.record_quality_block()
                self.logger.log("WARN", f"Filtered {quality_filtered} low-quality responses")

            # Synthesize results
            synthesis = self._synthesize_responses(responses, domain)

            # Record execution time
            execution_time = time.time() - start_time
            self.metrics.record_execution_time(execution_time)

            # Cache result
            if self.cache and responses:
                self.cache.set(task, domain, agents, {
                    "responses": [r.to_dict() for r in responses],
                    "synthesis": synthesis,
                })

            self.logger.log("INFO", "Pipeline completed", {
                "trace_id": self.trace_id,
                "responses": len(responses),
                "execution_time": execution_time,
            })

            return PipelineResult(
                success=len(responses) > 0,
                responses=responses,
                synthesis=synthesis,
                trace_id=self.trace_id,
                execution_time=execution_time,
                quality_filtered=quality_filtered,
                waves_completed=hidden_state.iteration,
                hidden_state=hidden_state,
                metadata={
                    "domain": domain,
                    "agents": agents,
                    "avg_confidence": sum(r.confidence for r in responses) / len(responses) if responses else 0.0,
                },
            )

        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.log("ERROR", f"Pipeline failed: {str(e)}", {
                "trace_id": self.trace_id,
            })

            return PipelineResult(
                success=False,
                responses=[],
                execution_time=execution_time,
                metadata={"error": str(e)},
            )

    def _synthesize_responses(self, responses: List[AgentResponse], domain: str) -> str:
        """Synthesize multiple agent responses into cohesive summary."""
        if not responses:
            return "No responses available for synthesis."

        # Sort by confidence
        sorted_responses = sorted(responses, key=lambda r: r.confidence, reverse=True)

        parts = [f"# Synthesis for {domain.upper()} Domain\n"]

        # Best agent summary
        best = sorted_responses[0]
        parts.append(f"## Primary Recommendation (from {best.agent})")
        parts.append(best.recommendation)

        # Additional insights
        if len(sorted_responses) > 1:
            parts.append("\n## Additional Insights")
            for r in sorted_responses[1:4]:  # Top 3 additional
                parts.append(f"\n### {r.agent} (confidence: {r.confidence:.2f})")
                parts.append(r.recommendation[:200] + "..." if len(r.recommendation) > 200 else r.recommendation)

        # Confidence summary
        avg_confidence = sum(r.confidence for r in responses) / len(responses)
        parts.append(f"\n## Summary\n- Average Confidence: {avg_confidence:.2f}")
        parts.append(f"- Agents Consulted: {len(responses)}")

        return "\n".join(parts)

    def get_metrics(self) -> Dict[str, Any]:
        """Get pipeline metrics summary."""
        return self.metrics.get_summary()

    def clear_cache(self) -> None:
        """Clear pipeline cache."""
        if self.cache:
            self.cache.clear()


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def get_pipeline(config: Optional[AilexConfig] = None) -> AilexPipeline:
    """Get configured pipeline instance."""
    return AilexPipeline(config)


def run_pipeline(
    task: str,
    domain: str,
    agents: Optional[List[str]] = None,
    context: Optional[str] = None,
) -> PipelineResult:
    """Quick pipeline run function."""
    pipeline = get_pipeline()
    return pipeline.run(task, domain, agents, context)
