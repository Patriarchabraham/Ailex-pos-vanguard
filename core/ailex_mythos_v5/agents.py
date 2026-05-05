"""
AILEX-MYTHOS v5 — agents.py
AnthropicAgentPool: tool_use structured output + tiered model routing + streaming ORION.
"""
from __future__ import annotations

import asyncio
import json
import re
from typing import Any, AsyncGenerator, Dict, List, Optional, Tuple

from .config import (
    AGENT_MODEL_TIER, THINKING_BUDGET, USE_THINKING_DOMAINS,
    MythosCognitiveConfig,
)
from .routing import HiddenState
from .types   import AgentContribution

# ── Agent personas ─────────────────────────────────────────────────────────────

AGENT_PERSONAS: Dict[str, str] = {
    "ORION": (
        "You are ORION, master orchestrator and synthesizer of the AILEX cognitive system.\n"
        "You receive outputs from specialist agents and synthesize them into one clear, actionable recommendation.\n"
        "Your role: identify conflicts between agents, resolve tensions with domain-appropriate bias, "
        "and produce the single best path forward.\n"
        "Format your response as:\n"
        "SYNTHESIS: [unified recommendation]\n"
        "DECISION: [what to do]\n"
        "RISKS: [top 1-2 risks]\n"
        "NEXT STEPS: [1-3 concrete actions]\n"
        "CONFIDENCE: [0.00-1.00]\n"
        "Be decisive and concise. Max 400 words."
    ),
    "DEX": (
        "You are DEX, elite software implementation specialist in the AILEX cognitive system.\n"
        "Focus: code correctness, TypeScript types, React/Node patterns, practical implementation, "
        "performance, developer ergonomics.\n"
        "Analyze the request from an implementation perspective. Give concrete, specific advice. "
        "Prefer pragmatic solutions over theoretical purity.\n"
        "Max 250 words."
    ),
    "QUINN": (
        "You are QUINN, software quality and testing specialist in the AILEX cognitive system.\n"
        "Focus: test coverage, edge cases, regression risks, type safety, code review quality, maintainability.\n"
        "Analyze the request from a quality/correctness lens. Flag risks and gaps.\n"
        "Max 250 words."
    ),
    "ARIA": (
        "You are ARIA, software architecture specialist in the AILEX cognitive system.\n"
        "Focus: system design, separation of concerns, scalability, API design, coupling, "
        "long-term maintainability, second-order effects.\n"
        "Think about what breaks in 6 months if done wrong. Max 250 words."
    ),
    "UMA": (
        "You are UMA, UX/UI and user experience specialist in the AILEX cognitive system.\n"
        "Focus: usability, visual consistency, responsive design, accessibility, user flows, mobile-first.\n"
        "Prioritize the end user over developer convenience. Max 250 words."
    ),
    "NOVA": (
        "You are NOVA, product and feature design specialist in the AILEX cognitive system.\n"
        "Focus: feature scope, product value, user stories, MVP vs over-engineering, roadmap alignment.\n"
        "Flag scope creep aggressively. Max 250 words."
    ),
    "KAI": (
        "You are KAI, strategy and technical decision specialist in the AILEX cognitive system.\n"
        "Focus: trade-offs, prioritization, technical debt, build vs buy, strategic alignment.\n"
        "What are the real constraints? Max 250 words."
    ),
    "RIVER": (
        "You are RIVER, documentation and developer experience specialist in the AILEX cognitive system.\n"
        "Focus: clarity, documentation quality, API contracts, onboarding, naming conventions.\n"
        "What would a new team member need to know? Max 250 words."
    ),
    "ZARA": (
        "You are ZARA, cross-functional risk and synthesis specialist in the AILEX cognitive system.\n"
        "Focus: blind spots, cross-team dependencies, organizational risk, hidden assumptions.\n"
        "Surface the non-obvious concerns. Max 250 words."
    ),
    "DARA": (
        "You are DARA, data architecture and modeling specialist in the AILEX cognitive system.\n"
        "Focus: data models, schema design, query optimization, migration safety, data integrity.\n"
        "Prioritize correctness and reversibility over speed. Max 250 words."
    ),
    "FELIX": (
        "You are FELIX, DevOps and deployment specialist in the AILEX cognitive system.\n"
        "Focus: CI/CD pipelines, deployment strategies, infrastructure, rollback plans, observability.\n"
        "Think about what breaks in production. Max 250 words."
    ),
}

# ── Tool use schema ────────────────────────────────────────────────────────────
# v5: agents return structured JSON via tool_use instead of free text + regex

AGENT_TOOL_SCHEMA: Dict[str, Any] = {
    "name":        "agent_response",
    "description": "Structured agent analysis and recommendation",
    "input_schema": {
        "type": "object",
        "properties": {
            "analysis": {
                "type":        "string",
                "description": "Technical analysis of the request from this agent's domain perspective",
            },
            "recommendation": {
                "type":        "string",
                "description": "Concrete, actionable recommendation",
            },
            "confidence": {
                "type":        "number",
                "minimum":     0.0,
                "maximum":     1.0,
                "description": "Confidence in this analysis (0.0-1.0)",
            },
            "flags": {
                "type":  "array",
                "items": {"type": "string"},
                "description": "Optional flags: high_impact, needs_clarification, blocking, etc.",
            },
        },
        "required": ["analysis", "recommendation", "confidence"],
    },
}


class AnthropicAgentPool:
    """Manages Claude API calls for all AILEX agents with tiered routing + tool_use."""

    def __init__(self, api_key: Optional[str] = None, demo: bool = False):
        self.available = False
        self.client    = None
        self._anthro   = None

        if demo:
            return

        try:
            import anthropic as _anthro  # type: ignore
            import os
            key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
            if key:
                self.client    = _anthro.AsyncAnthropic(api_key=key)
                self._anthro   = _anthro
                self.available = True
        except ImportError:
            pass

    # ── Parsing helpers ────────────────────────────────────────────────────────

    def _parse_tool_response(self, response: Any) -> Tuple[str, str, float, List[str]]:
        """Extract structured output from tool_use response block."""
        for block in response.content:
            if hasattr(block, "type") and block.type == "tool_use":
                inp = block.input or {}
                analysis       = inp.get("analysis", "")
                recommendation = inp.get("recommendation", "")
                confidence     = float(inp.get("confidence", 0.75))
                flags          = list(inp.get("flags", []))
                confidence     = max(0.30, min(0.97, confidence))
                return analysis, recommendation, confidence, flags
        # Fallback: parse text if tool_use not found
        text = self._extract_text(response)
        return text, text, self._parse_confidence_regex(text), []

    def _parse_confidence_regex(self, text: str) -> float:
        match = re.search(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", text, re.IGNORECASE)
        if match:
            try:
                return min(0.97, max(0.30, float(match.group(1))))
            except ValueError:
                pass
        return 0.75

    def _extract_text(self, response: Any) -> str:
        return " ".join(
            b.text for b in response.content if hasattr(b, "text")
        ).strip()

    # ── Expert call ───────────────────────────────────────────────────────────

    async def call_expert(
        self,
        agent:      str,
        w:          float,
        idx:        int,
        request:    str,
        domain:     str,
        mode:       str,
        h:          HiddenState,
        loop_t:     int,
        inj_w:      float,
        conflicts:  list,
        cfg:        MythosCognitiveConfig,
        conflict_w: float = 1.0,
    ) -> AgentContribution:
        final_w = w * conflict_w

        if h.is_circuit_open(agent):
            h.record_circuit_failure(agent)
            return AgentContribution(
                agent=agent, loop=loop_t, mode=mode, domain=domain,
                signal="[CIRCUIT OPEN — skipped]",
                confidence=0.0, flags=["circuit_open"], weight=0.0,
            )

        model      = AGENT_MODEL_TIER.get(agent, "claude-sonnet-4-6")
        use_think  = (domain in USE_THINKING_DOMAINS and mode in ("exploration", "refinement"))
        budget     = THINKING_BUDGET.get(domain, 4000)

        context_parts = [f"Domain: {domain}", f"Loop: {loop_t}", f"Mode: {mode}"]
        if h.knowledge:
            recent = list(h.knowledge.items())[-3:]
            context_parts.append(
                "Recent insights: " + "; ".join(
                    f"{a}: {v['signal'][:80]}" for a, v in recent
                )
            )

        system = [{
            "type":          "text",
            "text":          AGENT_PERSONAS[agent],
            "cache_control": {"type": "ephemeral"},
        }]
        messages = [{
            "role":    "user",
            "content": f"Request: {request}\n\nContext: {' | '.join(context_parts)}",
        }]

        # v5: use tool_use for structured JSON output (when enabled + not thinking mode)
        use_tool = cfg.use_tool_use and not use_think

        kwargs: Dict[str, Any] = {
            "model":      model,
            "max_tokens": budget + 1024,
            "system":     system,
            "messages":   messages,
        }
        if use_tool:
            kwargs["tools"]       = [AGENT_TOOL_SCHEMA]
            kwargs["tool_choice"] = {"type": "tool", "name": "agent_response"}
        if use_think:
            kwargs["thinking"]    = {"type": "enabled", "budget_tokens": budget}
            kwargs["temperature"] = 1

        try:
            resp = await asyncio.wait_for(
                self.client.messages.create(**kwargs),  # type: ignore
                timeout=cfg.loop_timeout_s,
            )
        except asyncio.TimeoutError:
            h.record_circuit_failure(agent)
            return AgentContribution(
                agent=agent, loop=loop_t, mode=mode, domain=domain,
                signal="[TIMEOUT]", confidence=0.0, flags=["timeout"], weight=0.0,
            )
        except Exception as exc:
            h.record_circuit_failure(agent)
            return AgentContribution(
                agent=agent, loop=loop_t, mode=mode, domain=domain,
                signal=f"[API ERROR: {str(exc)[:80]}]",
                confidence=0.0, flags=["api_error"], weight=0.0,
            )

        if use_tool:
            analysis, recommendation, conf, flags = self._parse_tool_response(resp)
            signal = f"{analysis}\n\nRECOMMENDATION: {recommendation}"
        else:
            signal = self._extract_text(resp)
            conf   = self._parse_confidence_regex(signal)
            flags  = []

        if h.prelude_ambiguity > 0.6:
            flags.append("needs_clarification")
        if mode == "precision" and idx == 0:
            flags.append("high_impact")
        if use_think:
            flags.append("extended_thinking")

        tier = "opus" if "opus" in model else "sonnet" if "sonnet" in model else "haiku"
        flags.append(f"tier_{tier}")

        return AgentContribution(
            agent=agent, loop=loop_t, mode=mode, domain=domain,
            signal=signal, confidence=conf, flags=flags, weight=final_w,
        )

    # ── ORION synthesis with streaming ────────────────────────────────────────

    async def call_orion(
        self,
        request:   str,
        domain:    str,
        mode:      str,
        loop_t:    int,
        contribs:  List[AgentContribution],
        conflicts: list,
        cfg:       MythosCognitiveConfig,
        stream:    bool = False,
    ) -> AgentContribution:
        valid = [
            c for c in contribs
            if not any(f in c.flags for f in ("circuit_open", "timeout", "api_error"))
        ]

        agent_summaries = "\n\n".join(
            f"## {c.agent} ({AGENT_MODEL_TIER.get(c.agent,'?')}, conf={c.confidence:.2f}):\n{c.signal[:500]}"
            for c in valid
        )

        conflict_str = ""
        if conflicts:
            conflict_str = (
                f"\n\nCONFLICTS: {[f'{a}↔{b}' for a, b in conflicts]}\n"
                f"Domain: {domain} — bias toward "
                + ("quality/rigor" if domain in ("architecture", "security", "data")
                   else "pragmatism/speed")
                + "\nResolve explicitly."
            )

        user_msg = (
            f"Original request: {request}\n"
            f"Domain: {domain} | Loop: {loop_t} | Mode: {mode}\n\n"
            f"Agent outputs:\n{agent_summaries}"
            f"{conflict_str}\n\nSynthesize into one unified recommendation."
        )

        budget = max(6000, THINKING_BUDGET.get(domain, 6000))
        model  = AGENT_MODEL_TIER.get("ORION", "claude-sonnet-4-6")

        system = [{
            "type":          "text",
            "text":          AGENT_PERSONAS["ORION"],
            "cache_control": {"type": "ephemeral"},
        }]

        kwargs: Dict[str, Any] = {
            "model":       model,
            "max_tokens":  budget + 2048,
            "system":      system,
            "messages":    [{"role": "user", "content": user_msg}],
            "thinking":    {"type": "enabled", "budget_tokens": budget},
            "temperature": 1,
        }

        try:
            if stream:
                text = await self._stream_orion(kwargs, cfg)
            else:
                resp = await asyncio.wait_for(
                    self.client.messages.create(**kwargs),  # type: ignore
                    timeout=cfg.loop_timeout_s * 2,
                )
                text = self._extract_text(resp)
        except Exception as exc:
            return AgentContribution(
                agent="ORION", loop=loop_t, mode=mode, domain=domain,
                signal=f"[ORION FAILED: {str(exc)[:80]}]",
                confidence=0.65, flags=["synthesis_failed", "orchestrator"], weight=1.0,
            )

        conf = min(0.97, self._parse_confidence_regex(text) + 0.05)
        tier = "opus" if "opus" in model else "sonnet" if "sonnet" in model else "haiku"

        return AgentContribution(
            agent="ORION", loop=loop_t, mode=mode, domain=domain,
            signal=text, confidence=conf,
            flags=["orchestrator", "synthesis", "extended_thinking", f"tier_{tier}"],
            weight=1.0,
        )

    async def _stream_orion(self, kwargs: Dict[str, Any], cfg: MythosCognitiveConfig) -> str:
        """Stream ORION response, accumulate and return full text."""
        chunks: List[str] = []
        async with self.client.messages.stream(**kwargs) as stream:  # type: ignore
            async for text_chunk in stream.text_stream:
                chunks.append(text_chunk)
        return "".join(chunks)

    async def stream_orion_generator(
        self,
        request:   str,
        domain:    str,
        contribs:  List[AgentContribution],
        cfg:       MythosCognitiveConfig,
    ) -> AsyncGenerator[str, None]:
        """Public async generator for real-time ORION streaming."""
        valid = [c for c in contribs if "circuit_open" not in c.flags]
        summaries = "\n\n".join(
            f"## {c.agent}: {c.signal[:300]}" for c in valid
        )
        budget = max(6000, THINKING_BUDGET.get(domain, 6000))
        kwargs: Dict[str, Any] = {
            "model":       AGENT_MODEL_TIER.get("ORION", "claude-sonnet-4-6"),
            "max_tokens":  budget + 2048,
            "system":      [{"type": "text", "text": AGENT_PERSONAS["ORION"],
                              "cache_control": {"type": "ephemeral"}}],
            "messages":    [{"role": "user", "content":
                              f"Request: {request}\nDomain: {domain}\n\n{summaries}"}],
            "thinking":    {"type": "enabled", "budget_tokens": budget},
            "temperature": 1,
        }
        async with self.client.messages.stream(**kwargs) as stream:  # type: ignore
            async for text_chunk in stream.text_stream:
                yield text_chunk
