"""
AILEX v6.0 — Recurrent Core Engine
===================================

Ultra-premium recurrent processing engine with adaptive depth,
hidden state management, and multi-wave synthesis.
"""

import asyncio
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Callable
from datetime import datetime
import time

from .types import AgentResponse, Quality, calculate_quality
from .config import AilexConfig, DEFAULT_CONFIG
from .agents import AgentPool, AgentCallConfig

# =============================================================================
# HIDDEN STATE (Mutable Recurrent State)
# =============================================================================

@dataclass
class HiddenState:
    """
    Mutable hidden state for recurrent processing.
    Carries context across processing waves.
    """
    iteration: int = 0
    context_accumulator: List[str] = field(default_factory=list)
    confidence_history: List[float] = field(default_factory=list)
    decision_trace: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_context(self, context: str) -> None:
        """Add context to accumulator."""
        self.context_accumulator.append(context)

    def add_confidence(self, confidence: float) -> None:
        """Add confidence to history."""
        self.confidence_history.append(confidence)

    def add_decision(self, decision: Dict[str, Any]) -> None:
        """Add decision to trace."""
        self.decision_trace.append({
            **decision,
            "iteration": self.iteration,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def increment_iteration(self) -> None:
        """Increment iteration counter."""
        self.iteration += 1

    def get_avg_confidence(self) -> float:
        """Get average confidence from history."""
        if not self.confidence_history:
            return 0.0
        return sum(self.confidence_history) / len(self.confidence_history)

    def get_context_summary(self) -> str:
        """Get summary of accumulated context."""
        return "\n\n".join(self.context_accumulator)


# =============================================================================
# DEPTH ADAPTER
# =============================================================================

class LoRADepthAdapter:
    """
    LoRA-style depth adapter for adaptive processing depth.
    Increases depth based on task complexity and confidence.
    """

    def __init__(
        self,
        min_depth: int = 1,
        max_depth: int = 5,
        complexity_threshold: float = 0.7
    ):
        self.min_depth = min_depth
        self.max_depth = max_depth
        self.complexity_threshold = complexity_threshold

    def calculate_depth(
        self,
        task_length: int,
        domain: str,
        previous_confidence: float = 0.0
    ) -> int:
        """
        Calculate adaptive processing depth.

        Args:
            task_length: Length of task description
            domain: Task domain
            previous_confidence: Confidence from previous iteration

        Returns:
            Recommended depth (min_depth to max_depth)
        """
        base_depth = self.min_depth

        # Increase depth for longer tasks
        if task_length > 500:
            base_depth += 1
        if task_length > 1500:
            base_depth += 1

        # Increase depth for complex domains
        complex_domains = ["architecture", "security", "fullstack", "universal"]
        if domain.lower() in complex_domains:
            base_depth += 1

        # Adjust based on previous confidence
        if previous_confidence < self.complexity_threshold:
            base_depth += 1

        return min(base_depth, self.max_depth)


# =============================================================================
# HALTING UNIT
# =============================================================================

class HaltingUnit:
    """
    Determines when to halt recurrent processing based on
    confidence thresholds, convergence, and resource limits.
    """

    def __init__(
        self,
        confidence_threshold: float = 0.97,
        min_iterations: int = 1,
        max_iterations: int = 5,
        convergence_threshold: float = 0.05
    ):
        self.confidence_threshold = confidence_threshold
        self.min_iterations = min_iterations
        self.max_iterations = max_iterations
        self.convergence_threshold = convergence_threshold

    def should_halt(
        self,
        state: HiddenState,
        current_confidence: float
    ) -> tuple[bool, str]:
        """
        Determine if processing should halt.

        Returns:
            (should_halt, reason)
        """
        # Check minimum iterations
        if state.iteration < self.min_iterations:
            return False, "minimum_iterations"

        # Check high confidence
        if current_confidence >= self.confidence_threshold:
            return True, "high_confidence"

        # Check maximum iterations
        if state.iteration >= self.max_iterations:
            return True, "max_iterations"

        # Check convergence
        if len(state.confidence_history) >= 3:
            recent = state.confidence_history[-3:]
            variance = max(recent) - min(recent)
            if variance < self.convergence_threshold:
                return True, "converged"

        return False, "continue"


# =============================================================================
# RECURRENT CORE
# =============================================================================

class RecurrentCore:
    """
    Ultra-premium recurrent processing engine with adaptive depth,
    hidden state management, and intelligent halting.
    """

    def __init__(
        self,
        config: Optional[AilexConfig] = None,
        agent_pool: Optional[AgentPool] = None,
        depth_adapter: Optional[LoRADepthAdapter] = None,
        halting_unit: Optional[HaltingUnit] = None,
    ):
        self.config = config or DEFAULT_CONFIG
        self.agent_pool = agent_pool or AgentPool(config)
        self.depth_adapter = depth_adapter or LoRADepthAdapter()
        self.halting_unit = halting_unit or HaltingUnit()

    async def process_async(
        self,
        agents: List[str],
        task: str,
        domain: str,
        context: Optional[str] = None,
        max_waves: int = 5,
    ) -> tuple[List[AgentResponse], HiddenState]:
        """Process task asynchronously through recurrent waves."""
        # For now, call sync version
        return self.process(agents, task, domain, context, max_waves)

    def process(
        self,
        agents: List[str],
        task: str,
        domain: str,
        context: Optional[str] = None,
        max_waves: int = 5,
    ) -> tuple[List[AgentResponse], HiddenState]:
        """
        Process task through recurrent waves with adaptive depth.

        Args:
            agents: List of agent names to call
            task: Task description
            domain: Task domain
            context: Additional context
            max_waves: Maximum number of waves

        Returns:
            (all_responses, final_hidden_state)
        """
        # Initialize hidden state
        state = HiddenState()
        all_responses: List[AgentResponse] = []

        # Calculate adaptive depth
        depth = self.depth_adapter.calculate_depth(len(task), domain)
        actual_max_waves = min(depth, max_waves)

        # Build initial context
        full_context = context or ""
        if full_context:
            state.add_context(f"Initial Context:\n{full_context}")

        # Process through waves
        for wave in range(actual_max_waves):
            state.increment_iteration()

            # Create agent configs with accumulated context
            wave_context = state.get_context_summary()
            configs = [
                AgentCallConfig(
                    agent_name=agent,
                    task=task,
                    domain=domain,
                    context=wave_context,
                )
                for agent in agents
            ]

            # Execute agents in wave
            wave_responses = self.agent_pool.call_agents_parallel(configs)
            all_responses.extend(wave_responses)

            # Update state with wave results
            wave_confidence = max(r.confidence for r in wave_responses)
            state.add_confidence(wave_confidence)

            # Accumulate context from best response
            best_response = max(wave_responses, key=lambda r: r.confidence)
            state.add_context(
                f"\n## Wave {wave + 1} - {best_response.agent}\n"
                f"Analysis: {best_response.analysis}\n"
                f"Recommendation: {best_response.recommendation}"
            )

            # Track decision
            state.add_decision({
                "wave": wave,
                "best_agent": best_response.agent,
                "confidence": wave_confidence,
                "quality": best_response.quality.value,
            })

            # Check halting condition
            should_halt, reason = self.halting_unit.should_halt(state, wave_confidence)
            if should_halt:
                state.metadata["halt_reason"] = reason
                break

        return all_responses, state


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def process_recurrent(
    agents: List[str],
    task: str,
    domain: str = "universal",
    context: Optional[str] = None,
    max_waves: int = 5,
) -> tuple[List[AgentResponse], HiddenState]:
    """Quick recurrent processing function."""
    core = RecurrentCore()
    return core.process(agents, task, domain, context, max_waves)
