"""
AILEX v6 — default_mode.py
Default Mode Network (Raichle, 2001): spontaneous insight in resting state.
High-IQ brains show enhanced DMN activity — generates creative leaps,
alternative framings, and cross-domain connections WITHOUT being prompted.

Biology: when the brain is not executing a task, DMN generates:
  - Self-referential processing ("what does this mean for me?")
  - Narrative construction ("what story connects these facts?")
  - Prospection ("what might happen next?")
  - Spontaneous creative connections between distant domains

Applied to AILEX:
- After every synthesis, DMN generates unsolicited alternative insights
- Looks for cross-domain patterns that focused agents missed
- Generates counter-narratives ("but what if we're wrong about X?")
- Creates serendipitous connections between current and past problems
"""
from __future__ import annotations

import random
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DMNInsight:
    kind:       str      # "alternative" | "cross_domain" | "counter" | "prospective"
    content:    str
    confidence: float
    source:     str = "DMN"
    ts:         float = field(default_factory=time.time)


class DefaultModeNetwork:
    """
    Spontaneous insight generator — runs AFTER main synthesis.
    Not triggered by user request. Generates insights the focused
    agents would not produce because they were too task-focused.

    'The best ideas often come when you're not thinking about the problem.'
    """

    # Cross-domain analogies: when domain A matches, suggest domain B insight
    CROSS_DOMAIN_BRIDGES = [
        ("bug",          "architecture",  "This bug may be a symptom of a deeper design problem"),
        ("performance",  "data",          "Performance issues often trace back to data model choices"),
        ("security",     "architecture",  "Security vulnerabilities often reflect architectural assumptions"),
        ("feature",      "strategy",      "Is this feature aligned with the product's long-term direction?"),
        ("deploy",       "testing",       "Deployment issues often reveal gaps in the test coverage"),
        ("refactor",     "architecture",  "Refactoring may require architectural decisions, not just code changes"),
        ("mobile",       "performance",   "Mobile issues frequently relate to performance and bundle size"),
        ("documentation","testing",       "Undocumented code is often untested code"),
    ]

    COUNTER_PATTERNS = [
        ("fix",       "What if the fix creates new problems downstream?"),
        ("add",       "What does adding this remove or complicate?"),
        ("scale",     "What assumptions does this solution break at 10x scale?"),
        ("simple",    "What are we not seeing because we're looking for simplicity?"),
        ("best",      "What would make this solution fail in 6 months?"),
        ("implement", "What would the minimal viable version of this look like?"),
    ]

    def __init__(self, session_memory: Any = None):
        self.session_memory = session_memory
        self._past_insights: List[DMNInsight] = []

    def generate(
        self,
        request:    str,
        domain:     str,
        synthesis:  str,
        hidden_state: Any = None,
    ) -> List[DMNInsight]:
        """
        Generate spontaneous insights after main synthesis.
        Not everything will be relevant — that's the point.
        The high-value ones are gold.
        """
        insights: List[DMNInsight] = []

        # 1. Cross-domain bridges
        for src_domain, tgt_domain, insight_text in self.CROSS_DOMAIN_BRIDGES:
            if src_domain in domain.lower():
                insights.append(DMNInsight(
                    kind="cross_domain",
                    content=f"Cross-domain insight [{src_domain}→{tgt_domain}]: {insight_text}",
                    confidence=0.65,
                ))
                break

        # 2. Counter-narrative
        req_low = request.lower()
        for pattern, counter in self.COUNTER_PATTERNS:
            if pattern in req_low:
                insights.append(DMNInsight(
                    kind="counter",
                    content=f"Counter-question: {counter}",
                    confidence=0.70,
                ))
                break

        # 3. Prospective insight — what happens next?
        if hidden_state and getattr(hidden_state, "avg_quality", 0) > 0.6:
            insights.append(DMNInsight(
                kind="prospective",
                content=self._prospective(request, domain, synthesis),
                confidence=0.60,
            ))

        # 4. Episodic memory bridge — connect to past problems
        if self.session_memory:
            past_insight = self._episodic_bridge(request, domain)
            if past_insight:
                insights.append(DMNInsight(
                    kind="alternative",
                    content=past_insight,
                    confidence=0.55,
                ))

        # 5. Narrative coherence check — does the synthesis tell a complete story?
        narrative = self._narrative_check(synthesis)
        if narrative:
            insights.append(DMNInsight(
                kind="alternative",
                content=narrative,
                confidence=0.72,
            ))

        self._past_insights.extend(insights)
        return insights

    def _prospective(self, request: str, domain: str, synthesis: str) -> str:
        """Generate forward-looking insight."""
        timeline_hints = {
            "bug":          "next sprint",
            "feature":      "after shipping",
            "architecture": "6 months from now",
            "security":     "at next audit",
            "deploy":       "next release cycle",
        }
        timeline = timeline_hints.get(domain, "next iteration")
        return (
            f"Prospective: {timeline.title()} — what will the team wish we had "
            f"considered now about '{request[:50]}'?"
        )

    def _episodic_bridge(self, request: str, domain: str) -> Optional[str]:
        """Connect current problem to similar past problems in session memory."""
        if not self.session_memory:
            return None
        try:
            rows = self.session_memory.conn.execute(
                "SELECT request, confidence FROM records WHERE domain=? "
                "ORDER BY ts DESC LIMIT 10", (domain,)
            ).fetchall()
            for row in rows:
                past = row[0] if hasattr(row, "__iter__") else row["request"]
                if past and len(set(past.lower().split()) &
                               set(request.lower().split())) >= 2:
                    return (
                        f"Episodic memory: similar problem '{past[:60]}' "
                        f"was solved before — consider reusing that approach"
                    )
        except Exception:
            pass
        return None

    def _narrative_check(self, synthesis: str) -> Optional[str]:
        """Check if synthesis answers the full narrative arc: what/why/how/next."""
        has_what = any(w in synthesis.lower() for w in ["is", "are", "the issue"])
        has_why  = any(w in synthesis.lower() for w in ["because", "cause", "reason", "root"])
        has_how  = any(w in synthesis.lower() for w in ["implement", "fix", "solution", "approach"])
        has_next = any(w in synthesis.lower() for w in ["next", "then", "after", "step"])

        missing = []
        if not has_why:  missing.append("root cause")
        if not has_how:  missing.append("implementation path")
        if not has_next: missing.append("next steps")

        if missing:
            return f"Narrative gap: synthesis may be missing {', '.join(missing)}"
        return None

    def inject_into_orion_context(self, insights: List[DMNInsight]) -> str:
        """Format insights for injection into ORION's synthesis context."""
        if not insights:
            return ""
        lines = ["\n[DMN Spontaneous Insights — consider but don't force:]"]
        for ins in insights:
            lines.append(f"  • [{ins.kind}] {ins.content}")
        return "\n".join(lines)
