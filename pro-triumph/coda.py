"""
AILEX v6.0 — Coda Synthesis Module
====================================

Ultra-premium synthesis module that combines insights from
multiple agents into coherent, actionable recommendations.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any
from enum import Enum

from .types import AgentResponse, Quality

# =============================================================================
# SYNTHESIS STRATEGIES
# =============================================================================

class SynthesisStrategy(str, Enum):
    """Different synthesis strategies."""
    ORION = "orion"  # Weighted by confidence
    CONSENSUS = "consensus"  # Common themes across agents
    BEST_AGENT = "best_agent"  # Single best response
    INTEGRATED = "integrated"  # Full integration with trade-offs
    CREATIVE = "creative"  # Novel combinations

# =============================================================================
# SYNTHESIS RESULT
# =============================================================================

@dataclass
class SynthesisResult:
    """Ultra-premium synthesis result."""
    strategy: SynthesisStrategy
    summary: str
    recommendations: List[str]
    confidence: float
    quality: Quality
    agent_contributions: Dict[str, str] = field(default_factory=dict)
    trade_offs: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    next_steps: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "strategy": self.strategy.value,
            "summary": self.summary,
            "recommendations": self.recommendations,
            "confidence": self.confidence,
            "quality": self.quality.value,
            "agent_contributions": self.agent_contributions,
            "trade_offs": self.trade_offs,
            "risks": self.risks,
            "next_steps": self.next_steps,
            "metadata": self.metadata,
        }

# =============================================================================
# CODA SYNTHESIZER
# =============================================================================

class CodaSynthesizer:
    """
    Ultra-premium synthesizer that combines insights from
    multiple agents into coherent, actionable recommendations.
    """

    def __init__(self):
        self.strategies = {
            SynthesisStrategy.ORION: self._orion_synthesis,
            SynthesisStrategy.CONSENSUS: self._consensus_synthesis,
            SynthesisStrategy.BEST_AGENT: self._best_agent_synthesis,
            SynthesisStrategy.INTEGRATED: self._integrated_synthesis,
            SynthesisStrategy.CREATIVE: self._creative_synthesis,
        }

    def synthesize(
        self,
        responses: List[AgentResponse],
        strategy: SynthesisStrategy = SynthesisStrategy.ORION,
        context: Optional[str] = None,
    ) -> SynthesisResult:
        """
        Synthesize multiple agent responses.

        Args:
            responses: List of agent responses
            strategy: Synthesis strategy to use
            context: Additional context

        Returns:
            SynthesisResult with combined insights
        """
        if not responses:
            return SynthesisResult(
                strategy=strategy,
                summary="No responses to synthesize.",
                recommendations=[],
                confidence=0.0,
                quality=Quality.POOR,
            )

        # Execute synthesis strategy
        synthesis_func = self.strategies.get(strategy, self._orion_synthesis)
        return synthesis_func(responses, context)

    def _orion_synthesis(
        self,
        responses: List[AgentResponse],
        context: Optional[str],
    ) -> SynthesisResult:
        """ORION synthesis — weighted by confidence."""
        # Sort by confidence
        sorted_responses = sorted(responses, key=lambda r: r.confidence, reverse=True)

        # Calculate weighted confidence
        total_weight = sum(r.confidence for r in responses)
        weighted_confidence = sum(r.confidence ** 2 for r in responses) / total_weight if total_weight > 0 else 0

        # Extract contributions
        contributions = {r.agent: r.analysis[:200] for r in sorted_responses[:5]}

        # Build recommendations
        recommendations = [
            r.recommendation for r in sorted_responses[:3]
        ]

        # Build summary
        summary = self._build_summary(sorted_responses, "ORION Weighted Synthesis")

        return SynthesisResult(
            strategy=SynthesisStrategy.ORION,
            summary=summary,
            recommendations=recommendations,
            confidence=min(weighted_confidence, 0.98),
            quality=Quality.EXCELLENT if weighted_confidence >= 0.85 else Quality.GOOD,
            agent_contributions=contributions,
            metadata={
                "primary_agent": sorted_responses[0].agent,
                "response_count": len(responses),
            },
        )

    def _consensus_synthesis(
        self,
        responses: List[AgentResponse],
        context: Optional[str],
    ) -> SynthesisResult:
        """Consensus synthesis — common themes across agents."""
        # Extract key themes (simplified)
        all_recommendations = [r.recommendation.lower().split() for r in responses]
        common_words = set()
        if all_recommendations:
            common_words = set(all_recommendations[0])
            for rec in all_recommendations[1:]:
                common_words &= set(rec)

        # Build summary
        summary = self._build_summary(responses, "Consensus Synthesis")

        return SynthesisResult(
            strategy=SynthesisStrategy.CONSENSUS,
            summary=summary,
            recommendations=[r.recommendation for r in responses[:3]],
            confidence=sum(r.confidence for r in responses) / len(responses),
            quality=Quality.GOOD,
            metadata={"common_themes": list(common_words)[:5]},
        )

    def _best_agent_synthesis(
        self,
        responses: List[AgentResponse],
        context: Optional[str],
    ) -> SynthesisResult:
        """Best agent synthesis — single best response."""
        best = max(responses, key=lambda r: r.confidence)

        return SynthesisResult(
            strategy=SynthesisStrategy.BEST_AGENT,
            summary=f"Best response from {best.agent}",
            recommendations=[best.recommendation],
            confidence=best.confidence,
            quality=best.quality,
            agent_contributions={best.agent: best.analysis},
        )

    def _integrated_synthesis(
        self,
        responses: List[AgentResponse],
        context: Optional[str],
    ) -> SynthesisResult:
        """Integrated synthesis — full integration with trade-offs."""
        sorted_responses = sorted(responses, key=lambda r: r.confidence, reverse=True)

        # Identify trade-offs (conflicting recommendations)
        trade_offs = []
        if len(responses) > 1:
            # Simplified trade-off detection
            for i, r1 in enumerate(sorted_responses[:3]):
                for r2 in sorted_responses[i+1:4]:
                    if r1.confidence > 0.8 and r2.confidence > 0.8:
                        trade_offs.append(
                            f"Trade-off between {r1.agent} and {r2.agent} approaches"
                        )

        # Build summary
        summary = self._build_summary(sorted_responses, "Integrated Synthesis")

        return SynthesisResult(
            strategy=SynthesisStrategy.INTEGRATED,
            summary=summary,
            recommendations=[r.recommendation for r in sorted_responses[:3]],
            confidence=sum(r.confidence for r in responses) / len(responses),
            quality=Quality.EXCELLENT,
            trade_offs=trade_offs,
            risks=["Integration complexity", "Conflicting approaches"],
        )

    def _creative_synthesis(
        self,
        responses: List[AgentResponse],
        context: Optional[str],
    ) -> SynthesisResult:
        """Creative synthesis — novel combinations."""
        # Combine insights in novel ways
        insights = []
        for r in responses:
            if r.confidence > 0.75:
                insights.append(r.analysis[:150])

        summary = f"Creative synthesis combining {len(insights)} key insights"

        return SynthesisResult(
            strategy=SynthesisStrategy.CREATIVE,
            summary=summary,
            recommendations=[
                "Consider hybrid approaches",
                "Explore novel combinations",
                "Test innovative solutions",
            ],
            confidence=sum(r.confidence for r in responses) / len(responses) * 0.9,
            quality=Quality.GOOD,
            metadata={"insight_count": len(insights)},
        )

    def _build_summary(self, responses: List[AgentResponse], title: str) -> str:
        """Build synthesis summary."""
        parts = [f"# {title}\n"]

        for i, r in enumerate(responses[:5], 1):
            parts.append(f"## {i}. {r.agent} (confidence: {r.confidence:.2f})")
            parts.append(r.analysis[:300] + "..." if len(r.analysis) > 300 else r.analysis)
            parts.append("")

        return "\n".join(parts)


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def synthesize(
    responses: List[AgentResponse],
    strategy: SynthesisStrategy = SynthesisStrategy.ORION,
) -> SynthesisResult:
    """Quick synthesis function."""
    synthesizer = CodaSynthesizer()
    return synthesizer.synthesize(responses, strategy)
