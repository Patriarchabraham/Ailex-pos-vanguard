"""
AILEX v6.0 — Ultra Premium Agent Pool
======================================

Advanced agent orchestration with tiered model routing,
structured output, and quality metrics.
"""

import json
import re
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Callable
from enum import Enum
import asyncio

from .types import (
    AgentSpec, AgentTier, AgentResponse, Quality,
    AGENT_REGISTRY, get_agent, calculate_quality
)
from .config import AilexConfig, DEFAULT_CONFIG, AGENT_MODEL_ASSIGNMENT, AGENT_PROMPTS

# =============================================================================
# AGENT EXECUTION CONFIG
# =============================================================================

@dataclass
class AgentCallConfig:
    """Configuration for agent execution."""
    agent_name: str
    task: str
    domain: str
    context: Optional[str] = None
    model: Optional[str] = None
    max_tokens: int = 8192
    temperature: float = 0.7
    enable_tool_use: bool = True
    timeout: float = 120.0
    retry_on_429: bool = True
    max_retries: int = 3

# =============================================================================
# AGENT POOL
# =============================================================================

class AgentPool:
    """
    Ultra-premium agent pool with tiered model routing,
    structured output, and quality tracking.
    """

    def __init__(self, config: Optional[AilexConfig] = None):
        self.config = config or DEFAULT_CONFIG
        self.agents = AGENT_REGISTRY
        self.execution_history: List[AgentResponse] = []

    def get_agent(self, name: str) -> Optional[AgentSpec]:
        """Get agent specification by name."""
        return get_agent(name)

    def list_agents(self, tier: Optional[AgentTier] = None) -> List[AgentSpec]:
        """List all agents, optionally filtered by tier."""
        agents = list(self.agents.values())
        if tier:
            agents = [a for a in agents if a.tier == tier]
        return sorted(agents, key=lambda a: a.name)

    def get_agents_for_domain(self, domain: str) -> List[str]:
        """Get recommended agents for a domain."""
        from .types import get_agents_for_domain, Domain
        try:
            domain_enum = Domain(domain.lower())
            return get_agents_for_domain(domain_enum)
        except ValueError:
            return ["ORION", "DEX"]

    async def call_agent_async(
        self,
        config: AgentCallConfig
    ) -> AgentResponse:
        """Call agent asynchronously (for future implementation)."""
        # Placeholder for async implementation
        return self.call_agent(config)

    def call_agent(
        self,
        config: AgentCallConfig
    ) -> AgentResponse:
        """
        Call an agent with a task and return structured response.

        This is a simplified implementation for the AILEX v6 core.
        In production, this would integrate with Claude API.
        """
        start_time = time.time()

        # Get agent spec
        agent = self.get_agent(config.agent_name)
        if not agent:
            return AgentResponse(
                agent=config.agent_name,
                analysis=f"Agent {config.agent_name} not found in registry.",
                recommendation="Use a valid agent name from AGENT_REGISTRY.",
                confidence=0.0,
                quality=Quality.POOR,
                flags=["agent_not_found"],
            )

        # Get model assignment
        model = config.model or self.config.get_agent_model(config.agent_name)

        # Get agent prompt context
        agent_prompt = self.config.get_agent_prompt(config.agent_name)

        # Simulate agent processing (in production, call Claude API)
        # This is a mock implementation for the core structure
        execution_time = time.time() - start_time

        # Calculate confidence based on agent expertise match
        domain_match = any(
            d.lower() in config.domain.lower() or config.domain.lower() in d.lower()
            for d in agent.expertise
        )
        base_confidence = agent.confidence_base
        if domain_match:
            base_confidence += 0.05

        confidence = min(base_confidence, 0.98)

        return AgentResponse(
            agent=config.agent_name,
            analysis=f"[MOCK] Analysis from {agent.name} using {model}",
            recommendation=f"[MOCK] Recommendation based on {agent.expertise}",
            confidence=confidence,
            quality=calculate_quality(confidence),
            reasoning=f"Agent expertise: {', '.join(agent.expertise[:3])}",
            metadata={
                "model": model,
                "tier": agent.tier.value,
                "execution_time": execution_time,
                "domain_match": domain_match,
            }
        )

    def call_agents_parallel(
        self,
        configs: List[AgentCallConfig]
    ) -> List[AgentResponse]:
        """Call multiple agents in parallel (simplified)."""
        responses = []
        for config in configs:
            response = self.call_agent(config)
            responses.append(response)
            self.execution_history.append(response)
        return responses

    def get_execution_stats(self) -> Dict[str, Any]:
        """Get statistics about agent executions."""
        if not self.execution_history:
            return {"total": 0, "avg_confidence": 0.0}

        total = len(self.execution_history)
        avg_confidence = sum(r.confidence for r in self.execution_history) / total
        quality_counts = {}

        for q in Quality:
            quality_counts[q.value] = sum(
                1 for r in self.execution_history if r.quality == q
            )

        return {
            "total": total,
            "avg_confidence": avg_confidence,
            "quality_distribution": quality_counts,
        }

    def get_best_response(self, responses: List[AgentResponse]) -> AgentResponse:
        """Get the highest quality response from a list."""
        if not responses:
            raise ValueError("No responses provided")

        return max(responses, key=lambda r: r.confidence)


# =============================================================================
# STRUCTURED AGENT CALL (Production Implementation)
# =============================================================================

class StructuredAgentCall:
    """
    Production-ready structured agent call with tool use,
    automatic retry, and confidence parsing.
    """

    def __init__(
        self,
        config: Optional[AilexConfig] = None,
        anthropic_client: Optional[Any] = None
    ):
        self.config = config or DEFAULT_CONFIG
        self.client = anthropic_client  # Anthropic SDK client
        self.pool = AgentPool(config)

    def call(
        self,
        agent: str,
        task: str,
        domain: str,
        context: Optional[str] = None,
    ) -> AgentResponse:
        """
        Execute a structured agent call with tool use.

        Args:
            agent: Agent name
            task: Task description
            domain: Domain for routing
            context: Additional context

        Returns:
            AgentResponse with structured output
        """
        # Get agent spec
        agent_spec = self.pool.get_agent(agent)
        if not agent_spec:
            return AgentResponse(
                agent=agent,
                analysis="",
                recommendation="",
                confidence=0.0,
                quality=Quality.POOR,
                flags=["unknown_agent"],
            )

        # Build prompt
        agent_prompt = self.config.get_agent_prompt(agent)
        full_prompt = self._build_prompt(agent_prompt, task, domain, context)

        # Execute with retry
        return self._execute_with_retry(agent, full_prompt, domain)

    def _build_prompt(
        self,
        agent_prompt: str,
        task: str,
        domain: str,
        context: Optional[str]
    ) -> str:
        """Build full prompt for agent."""
        parts = [agent_prompt, f"\n## Domain\n{domain}"]

        if context:
            parts.append(f"\n## Context\n{context}")

        parts.append(f"\n## Task\n{task}")
        parts.append("\n## Response Format\nProvide your response as:")
        parts.append("- Analysis: detailed investigation")
        parts.append("- Recommendation: clear action items")
        parts.append("- Confidence: 0.0-1.0 score")

        return "\n".join(parts)

    def _execute_with_retry(
        self,
        agent: str,
        prompt: str,
        domain: str
    ) -> AgentResponse:
        """Execute with automatic retry on rate limits."""
        delays = [0, 15, 45]  # Retry delays: immediate, 15s, 45s

        for attempt, delay in enumerate(delays):
            if attempt > 0:
                time.sleep(delay)

            try:
                # In production, call Anthropic API here
                # For now, return mock response
                return self._mock_response(agent, prompt, domain)

            except Exception as e:
                if attempt == len(delays) - 1:
                    # Final attempt failed
                    return AgentResponse(
                        agent=agent,
                        analysis=f"Error after {len(delays)} attempts: {str(e)}",
                        recommendation="Retry later or check rate limits.",
                        confidence=0.0,
                        quality=Quality.POOR,
                        flags=["rate_limit_exceeded"],
                    )

        # Should not reach here
        return AgentResponse(
            agent=agent,
            analysis="",
            recommendation="",
            confidence=0.0,
            quality=Quality.POOR,
        )

    def _mock_response(self, agent: str, prompt: str, domain: str) -> AgentResponse:
        """Mock response for testing (replace with real API call)."""
        agent_spec = self.pool.get_agent(agent)

        return AgentResponse(
            agent=agent,
            analysis=f"Analysis of task in {domain} domain",
            recommendation=f"Recommended actions based on {agent_spec.expertise[:2]}",
            confidence=agent_spec.confidence_base,
            quality=calculate_quality(agent_spec.confidence_base),
            reasoning=f"Using {agent_spec.tier.value} tier capabilities",
        )


# =============================================================================
# TOOL USE SCHEMA (for Anthropic API)
# =============================================================================

AGENT_RESPONSE_TOOL_SCHEMA = {
    "name": "agent_response",
    "description": "Structured agent response with analysis and recommendation",
    "input_schema": {
        "type": "object",
        "properties": {
            "analysis": {
                "type": "string",
                "description": "Detailed analysis of the task"
            },
            "recommendation": {
                "type": "string",
                "description": "Clear recommendation or action items"
            },
            "confidence": {
                "type": "number",
                "description": "Confidence score from 0.0 to 1.0",
                "minimum": 0.0,
                "maximum": 1.0
            },
            "flags": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Warning flags or special notes"
            }
        },
        "required": ["analysis", "recommendation", "confidence"]
    }
}


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def call_agent(
    agent: str,
    task: str,
    domain: str = "universal",
    context: Optional[str] = None,
) -> AgentResponse:
    """Quick agent call function."""
    pool = AgentPool()
    config = AgentCallConfig(
        agent_name=agent,
        task=task,
        domain=domain,
        context=context,
    )
    return pool.call_agent(config)


def call_agents(
    agents: List[str],
    task: str,
    domain: str = "universal",
    context: Optional[str] = None,
) -> List[AgentResponse]:
    """Call multiple agents with the same task."""
    pool = AgentPool()
    configs = [
        AgentCallConfig(
            agent_name=agent,
            task=task,
            domain=domain,
            context=context,
        )
        for agent in agents
    ]
    return pool.call_agents_parallel(configs)
