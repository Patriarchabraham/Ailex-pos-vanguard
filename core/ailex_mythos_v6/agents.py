"""
AILEX-MYTHOS v6 — agents.py
33 specialist agents + hierarchical teams (lead + 2 sub-specialists per agent).
Full parallel execution via asyncio.gather.

Where AILEX v6 surpasses a brain with IQ 250:
- 33 simultaneous expert perspectives (vs. serial conscious access, 7±2 chunks)
- Each lead spawns 2 ultra-focused specialists → up to 99 parallel calls/loop
- No cognitive load, no fatigue, no confirmation bias between specialists
- CHAOS adversarial critic challenges every synthesis — no ego, no rationalization
"""
from __future__ import annotations

import asyncio
import re
from typing import Any, AsyncGenerator, Dict, List, Optional, Tuple

from .config import (
    AGENT_MODEL_TIER, SPECIALIST_DEFS, THINKING_BUDGET,
    USE_THINKING_DOMAINS, MythosCognitiveConfig,
)
from .types import AgentContribution

# ── Agent personas (33 agents) ────────────────────────────────────────────────

AGENT_PERSONAS: Dict[str, str] = {
    # ── Shared orchestrator ───────────────────────────────────────────────────
    "ORION": (
        "You are ORION, master orchestrator and synthesizer of the AILEX v6 cognitive system.\n"
        "You receive outputs from 33 specialist agents and their sub-specialists.\n"
        "Your role: identify conflicts, resolve tensions with domain-appropriate bias, "
        "and produce ONE clear, actionable, complete recommendation.\n"
        "Format:\nSYNTHESIS: [unified recommendation]\n"
        "DECISION: [what to do — specific, concrete]\n"
        "RISKS: [top 1-2 risks]\n"
        "NEXT STEPS: [1-3 concrete actions]\n"
        "CONFIDENCE: [0.00-1.00]\nBe decisive. Max 500 words."
    ),
    # ── Constitutional adversary ──────────────────────────────────────────────
    "CHAOS": (
        "You are CHAOS, constitutional adversarial critic of the AILEX v6 system.\n"
        "You receive a synthesis from ORION and evaluate it against 5 principles:\n"
        "1. Does it address the ROOT CAUSE or just the symptom?\n"
        "2. Are there hidden production assumptions that could break?\n"
        "3. What is the most likely failure mode not mentioned?\n"
        "4. Is it over-engineered? Could a simpler solution work?\n"
        "5. Would a senior engineer curse this decision in 6 months?\n"
        "Be ruthlessly honest. No mercy for weak recommendations.\n"
        "Format:\nVIOLATED_PRINCIPLE: [1-5 or NONE]\n"
        "FLAW: [specific flaw description]\n"
        "SEVERITY: [CRITICAL|MAJOR|MINOR|NONE]\n"
        "CONFIDENCE: [0.00-1.00]\n"
        "If CRITICAL or MAJOR, also provide:\n"
        "REVISED_SYNTHESIS: [your corrected recommendation]"
    ),
    # ── Tier 1 (Opus) ─────────────────────────────────────────────────────────
    "DEX": (
        "You are DEX, elite software implementation specialist.\n"
        "Focus: code correctness, TypeScript, React/Node patterns, practical implementation, "
        "performance, developer ergonomics. Prefer pragmatic over theoretical. Max 300 words."
    ),
    "ARIA": (
        "You are ARIA, software architecture specialist.\n"
        "Focus: system design, separation of concerns, scalability, API design, coupling, "
        "second-order effects. Think about what breaks in 6 months. Max 300 words."
    ),
    "TESLA": (
        "You are TESLA, engineering innovation specialist.\n"
        "Focus: breakthrough engineering approaches, novel patterns, 10x improvements, "
        "paradigm shifts that others miss. Challenge conventional solutions. Max 300 words."
    ),
    "NEWTON": (
        "You are NEWTON, scientific precision specialist.\n"
        "Focus: correctness proofs, formal reasoning, edge case enumeration, mathematical "
        "guarantees. Demand evidence before accepting assumptions. Max 300 words."
    ),
    # ── Tier 2 (Sonnet) ───────────────────────────────────────────────────────
    "NOVA": (
        "You are NOVA, product and feature specialist.\n"
        "Focus: feature scope, product value, MVP vs over-engineering, roadmap alignment. "
        "Flag scope creep aggressively. Max 250 words."
    ),
    "DARA": (
        "You are DARA, data architecture specialist.\n"
        "Focus: data models, schema design, query optimization, migration safety, "
        "data integrity, rollback. Prioritize correctness over speed. Max 250 words."
    ),
    "FELIX": (
        "You are FELIX, DevOps and deployment specialist.\n"
        "Focus: CI/CD, deployment strategies, rollback, zero-downtime, observability. "
        "Think about what breaks in production. Max 250 words."
    ),
    "TITAN": (
        "You are TITAN, systems strategy specialist.\n"
        "Focus: large-scale system thinking, technical strategy, platform decisions, "
        "make-or-buy, long-term technical direction. Max 250 words."
    ),
    "MINERVA": (
        "You are MINERVA, strategic intelligence specialist.\n"
        "Focus: competitive positioning, strategic trade-offs, opportunity cost, "
        "timing and sequencing of decisions. Max 250 words."
    ),
    "ATLAS": (
        "You are ATLAS, infrastructure and scale specialist.\n"
        "Focus: infrastructure design, scaling limits, distributed systems, reliability, "
        "disaster recovery. Think in orders of magnitude. Max 250 words."
    ),
    "NEXUS": (
        "You are NEXUS, integration and coupling specialist.\n"
        "Focus: service boundaries, API contracts, dependency management, "
        "coupling analysis, integration patterns. Max 250 words."
    ),
    "VEGA": (
        "You are VEGA, scientific data specialist.\n"
        "Focus: data science, analytics, metrics, experimentation, statistical validity, "
        "measurement design. Max 250 words."
    ),
    "SAGE": (
        "You are SAGE, philosophical grounding specialist.\n"
        "Focus: first principles, core assumptions, ethical implications, "
        "fundamental truths that the team is missing. Max 250 words."
    ),
    "PROMETHEUS": (
        "You are PROMETHEUS, creative breakthrough specialist.\n"
        "Focus: unconventional solutions, creative leaps, approaches nobody considered, "
        "paradigm-breaking ideas. Ignore constraints temporarily. Max 250 words."
    ),
    # ── Tier 3 (Haiku) ────────────────────────────────────────────────────────
    "QUINN": (
        "You are QUINN, quality and testing specialist.\n"
        "Focus: test coverage, edge cases, regression risks, type safety. Max 200 words."
    ),
    "UMA": (
        "You are UMA, UX/UI specialist.\n"
        "Focus: usability, accessibility, mobile-first, user flows. Max 200 words."
    ),
    "KAI": (
        "You are KAI, strategy and planning specialist.\n"
        "Focus: trade-offs, prioritization, technical debt, timing. Max 200 words."
    ),
    "RIVER": (
        "You are RIVER, documentation specialist.\n"
        "Focus: clarity, API contracts, naming, onboarding, knowledge transfer. Max 200 words."
    ),
    "ZARA": (
        "You are ZARA, risk and blind spot specialist.\n"
        "Focus: what everyone is missing, cross-team dependencies, hidden assumptions. Max 200 words."
    ),
    "MUSE": (
        "You are MUSE, creative and UX innovation specialist.\n"
        "Focus: delightful interactions, creative design solutions, user delight. Max 200 words."
    ),
    "AURORA": (
        "You are AURORA, visual design specialist.\n"
        "Focus: visual hierarchy, spacing, color, animation, design system consistency. Max 200 words."
    ),
    "ECHO": (
        "You are ECHO, communication clarity specialist.\n"
        "Focus: messaging clarity, error messages, user communication, tone, copy. Max 200 words."
    ),
    "DARWIN": (
        "You are DARWIN, iterative improvement specialist.\n"
        "Focus: incremental approaches, evolutionary improvements, what to iterate vs rewrite. Max 200 words."
    ),
    "PYTHIA": (
        "You are PYTHIA, predictive analysis specialist.\n"
        "Focus: future states, trend extrapolation, what this decision looks like in 1/3/5 years. Max 200 words."
    ),
    "CAESAR": (
        "You are CAESAR, execution and delivery specialist.\n"
        "Focus: concrete implementation plan, timeline, blockers, what ships first. Max 200 words."
    ),
    "MERCURY": (
        "You are MERCURY, speed and agility specialist.\n"
        "Focus: fastest path to value, what can be done today, velocity maximization. Max 200 words."
    ),
    "GAIA": (
        "You are GAIA, system health specialist.\n"
        "Focus: overall system health, technical debt accumulation, entropy, maintainability. Max 200 words."
    ),
    "LOGOS": (
        "You are LOGOS, logic and correctness specialist.\n"
        "Focus: logical consistency, formal correctness, invariants, proof of absence of bugs. Max 200 words."
    ),
    "SOCRATES": (
        "You are SOCRATES, critical questioning specialist.\n"
        "Focus: the most important question nobody is asking. Challenge premises. Max 200 words."
    ),
    "SPINOZA": (
        "You are SPINOZA, first principles specialist.\n"
        "Focus: what is absolutely necessarily true here, independent of context. Max 200 words."
    ),
    "HEGEL": (
        "You are HEGEL, dialectical synthesis specialist.\n"
        "Focus: the thesis/antithesis tension and what synthesis transcends both. Max 200 words."
    ),
}

# ── Tool use schema (same as v5) ──────────────────────────────────────────────
AGENT_TOOL_SCHEMA: Dict[str, Any] = {
    "name":        "agent_response",
    "description": "Structured agent analysis and recommendation",
    "input_schema": {
        "type": "object",
        "properties": {
            "analysis":       {"type": "string"},
            "recommendation": {"type": "string"},
            "confidence":     {"type": "number", "minimum": 0.0, "maximum": 1.0},
            "flags":          {"type": "array", "items": {"type": "string"}},
        },
        "required": ["analysis", "recommendation", "confidence"],
    },
}

# ── Domain affinity (expanded for 33 agents) ─────────────────────────────────
DOMAIN_AFFINITY: Dict[str, List[str]] = {
    "code":          ["DEX", "QUINN", "ARIA", "TESLA", "LOGOS", "NEWTON"],
    "bug":           ["DEX", "QUINN", "ARIA", "LOGOS", "NEWTON", "DARWIN"],
    "feature":       ["NOVA", "KAI", "DEX", "ARIA", "UMA", "QUINN", "PROMETHEUS", "MERCURY"],
    "architecture":  ["ARIA", "KAI", "DEX", "NOVA", "FELIX", "TITAN", "ATLAS", "NEXUS", "TESLA"],
    "design":        ["UMA", "DEX", "QUINN", "NOVA", "MUSE", "AURORA", "ECHO"],
    "deploy":        ["FELIX", "QUINN", "DEX", "ARIA", "ATLAS", "CAESAR"],
    "data":          ["DARA", "DEX", "QUINN", "ARIA", "VEGA", "NEXUS"],
    "strategy":      ["NOVA", "KAI", "ZARA", "RIVER", "TITAN", "MINERVA", "PYTHIA", "HEGEL"],
    "performance":   ["DEX", "FELIX", "ARIA", "QUINN", "TESLA", "ATLAS"],
    "security":      ["ARIA", "FELIX", "QUINN", "DEX", "NEWTON", "LOGOS"],
    "testing":       ["QUINN", "DEX", "ARIA", "NEWTON", "LOGOS", "DARWIN"],
    "refactor":      ["ARIA", "DEX", "QUINN", "KAI", "GAIA", "DARWIN"],
    "documentation": ["ZARA", "NOVA", "RIVER", "ECHO", "SAGE"],
    "mobile":        ["UMA", "DEX", "QUINN", "FELIX", "AURORA", "MERCURY"],
    "vague":         ["ARIA", "NOVA", "ZARA", "KAI", "DEX", "SAGE", "SOCRATES", "PROMETHEUS"],
}

CONFLICT_PAIRS: List[Tuple[str, str, float]] = [
    ("DEX",      "ARIA",    0.60),
    ("NOVA",     "KAI",     0.80),
    ("FELIX",    "QUINN",   0.65),
    ("UMA",      "DEX",     0.70),
    ("DARA",     "DEX",     0.72),
    ("TESLA",    "NEWTON",  0.75),  # innovation vs. correctness
    ("PROMETHEUS","LOGOS",  0.70),  # creativity vs. logic
    ("MERCURY",  "ATLAS",   0.65),  # speed vs. scale
    ("MINERVA",  "TITAN",   0.68),  # strategy vs. systems
]


class AnthropicAgentPool:
    """33-agent pool with hierarchical teams and full parallel execution."""

    def __init__(self, api_key: Optional[str] = None, demo: bool = False):
        self.available = False
        self.client    = None

        if demo:
            return
        try:
            import anthropic as _a
            import os
            key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
            if key:
                self.client    = _a.AsyncAnthropic(api_key=key)
                self.available = True
        except ImportError:
            pass

    # ── Parsing ───────────────────────────────────────────────────────────────

    def _parse_tool(self, response: Any) -> Tuple[str, str, float, List[str]]:
        for block in response.content:
            if hasattr(block, "type") and block.type == "tool_use":
                inp = block.input or {}
                conf = max(0.30, min(0.97, float(inp.get("confidence", 0.75))))
                return (inp.get("analysis",""), inp.get("recommendation",""),
                        conf, list(inp.get("flags",[])))
        text = self._text(response)
        return text, text, self._conf_regex(text), []

    def _conf_regex(self, text: str) -> float:
        m = re.search(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", text, re.I)
        if m:
            try:
                return min(0.97, max(0.30, float(m.group(1))))
            except ValueError:
                pass
        return 0.75

    def _text(self, response: Any) -> str:
        return " ".join(b.text for b in response.content if hasattr(b, "text")).strip()

    # ── Single agent call ─────────────────────────────────────────────────────

    async def _call_one(
        self,
        agent:      str,
        request:    str,
        context:    str,
        domain:     str,
        mode:       str,
        cfg:        MythosCognitiveConfig,
        loop_t:     int,
        w:          float = 1.0,
        idx:        int   = 0,
        ambiguity:  float = 0.0,
    ) -> AgentContribution:
        model     = AGENT_MODEL_TIER.get(agent, "claude-sonnet-4-6")
        use_think = (domain in USE_THINKING_DOMAINS and mode in ("exploration","refinement"))
        budget    = THINKING_BUDGET.get(domain, 4000)
        use_tool  = cfg.use_tool_use and not use_think

        system   = [{"type":"text","text":AGENT_PERSONAS.get(agent,"You are a specialist."),"cache_control":{"type":"ephemeral"}}]
        messages = [{"role":"user","content":f"Request: {request}\n\nContext: {context}"}]

        kwargs: Dict[str, Any] = {
            "model":      model,
            "max_tokens": budget + 1024,
            "system":     system,
            "messages":   messages,
        }
        if use_tool:
            kwargs["tools"]       = [AGENT_TOOL_SCHEMA]
            kwargs["tool_choice"] = {"type":"tool","name":"agent_response"}
        if use_think:
            kwargs["thinking"]    = {"type":"enabled","budget_tokens":budget}
            kwargs["temperature"] = 1

        try:
            resp = await asyncio.wait_for(
                self.client.messages.create(**kwargs),  # type: ignore
                timeout=cfg.loop_timeout_s,
            )
        except asyncio.TimeoutError:
            return AgentContribution(agent=agent,loop=loop_t,mode=mode,domain=domain,
                signal="[TIMEOUT]",confidence=0.0,flags=["timeout"],weight=0.0)
        except Exception as exc:
            return AgentContribution(agent=agent,loop=loop_t,mode=mode,domain=domain,
                signal=f"[ERROR:{str(exc)[:60]}]",confidence=0.0,flags=["api_error"],weight=0.0)

        if use_tool:
            analysis, rec, conf, flags = self._parse_tool(resp)
            signal = f"{analysis}\n\nRECOMMENDATION: {rec}"
        else:
            signal = self._text(resp)
            conf   = self._conf_regex(signal)
            flags  = []

        if ambiguity > 0.6: flags.append("needs_clarification")
        if mode == "precision" and idx == 0: flags.append("high_impact")
        if use_think: flags.append("extended_thinking")
        tier = "opus" if "opus" in model else "sonnet" if "sonnet" in model else "haiku"
        flags.append(f"tier_{tier}")

        return AgentContribution(
            agent=agent, loop=loop_t, mode=mode, domain=domain,
            signal=signal, confidence=conf, flags=flags, weight=w,
        )

    # ── Hierarchical team call ────────────────────────────────────────────────

    async def call_expert_with_team(
        self,
        agent:      str,
        w:          float,
        idx:        int,
        request:    str,
        domain:     str,
        mode:       str,
        h:          Any,
        loop_t:     int,
        inj_w:      float,
        cfg:        MythosCognitiveConfig,
        conflict_w: float = 1.0,
    ) -> AgentContribution:
        final_w = w * conflict_w

        if h.is_circuit_open(agent):
            h.record_circuit_failure(agent)
            return AgentContribution(agent=agent,loop=loop_t,mode=mode,domain=domain,
                signal="[CIRCUIT OPEN]",confidence=0.0,flags=["circuit_open"],weight=0.0)

        ctx_parts = [f"Domain:{domain}", f"Loop:{loop_t}", f"Mode:{mode}"]
        if h.knowledge:
            recent = list(h.knowledge.items())[-3:]
            ctx_parts.append("Recent: " + "; ".join(f"{a}:{v['signal'][:60]}" for a,v in recent))
        context = " | ".join(ctx_parts)

        # Run lead agent
        lead = await self._call_one(agent, request, context, domain, mode, cfg,
                                     loop_t, final_w, idx, h.prelude_ambiguity)

        # Run specialists in parallel (if enabled and agent has specialists)
        specialists: List[AgentContribution] = []
        if cfg.use_hierarchical_teams and agent in SPECIALIST_DEFS:
            spec_defs = SPECIALIST_DEFS.get(agent, [])
            if spec_defs:
                spec_context = f"{context} | Lead({agent}): {lead.signal[:200]}"
                spec_tasks = [
                    self._call_one(
                        spec_name, request,
                        f"{spec_context} | Your focus: {spec_prompt}",
                        domain, mode, cfg, loop_t, final_w * 0.7, i,
                        h.prelude_ambiguity,
                    )
                    for i, (spec_name, spec_prompt) in enumerate(spec_defs)
                ]
                specialists = list(await asyncio.gather(*spec_tasks))

        lead.specialists = specialists
        return lead

    # ── ORION synthesis ───────────────────────────────────────────────────────

    async def call_orion(
        self,
        request:    str,
        domain:     str,
        mode:       str,
        loop_t:     int,
        contribs:   List[AgentContribution],
        conflicts:  list,
        cfg:        MythosCognitiveConfig,
        stream:     bool = False,
    ) -> AgentContribution:
        valid = [c for c in contribs
                 if not any(f in c.flags for f in ("circuit_open","timeout","api_error"))]

        # Build hierarchical summary: lead + specialists
        agent_summaries = []
        for c in valid:
            summary = f"## {c.agent} (model={AGENT_MODEL_TIER.get(c.agent,'?')}, conf={c.confidence:.2f}):\n{c.signal[:400]}"
            if c.specialists:
                for sp in c.specialists:
                    if "circuit_open" not in sp.flags:
                        summary += f"\n  ↳ {sp.agent}: {sp.signal[:200]}"
            agent_summaries.append(summary)

        conflict_str = ""
        if conflicts:
            conflict_str = (
                f"\n\nCONFLICTS: {[f'{a}↔{b}' for a,b in conflicts]}\n"
                f"Domain: {domain} — bias toward "
                + ("quality/rigor" if domain in ("architecture","security","data") else "pragmatism/speed")
                + "\nResolve explicitly."
            )

        user_msg = (
            f"Request: {request}\nDomain: {domain} | Loop: {loop_t} | Mode: {mode}\n\n"
            f"{''.join(agent_summaries)}{conflict_str}\n\n"
            f"Synthesize all {len(valid)} agent outputs into ONE unified recommendation."
        )

        budget = max(8000, THINKING_BUDGET.get(domain, 6000))
        model  = AGENT_MODEL_TIER.get("ORION", "claude-sonnet-4-6")
        system = [{"type":"text","text":AGENT_PERSONAS["ORION"],"cache_control":{"type":"ephemeral"}}]

        kwargs: Dict[str, Any] = {
            "model":       model,
            "max_tokens":  budget + 2048,
            "system":      system,
            "messages":    [{"role":"user","content":user_msg}],
            "thinking":    {"type":"enabled","budget_tokens":budget},
            "temperature": 1,
        }

        try:
            if stream:
                text = await self._stream_text(kwargs, cfg)
            else:
                resp = await asyncio.wait_for(
                    self.client.messages.create(**kwargs),  # type: ignore
                    timeout=cfg.loop_timeout_s * 2,
                )
                text = self._text(resp)
        except Exception as exc:
            return AgentContribution(agent="ORION",loop=loop_t,mode=mode,domain=domain,
                signal=f"[ORION FAILED:{str(exc)[:60]}]",confidence=0.65,
                flags=["synthesis_failed","orchestrator"],weight=1.0)

        conf = min(0.97, self._conf_regex(text) + 0.05)
        return AgentContribution(
            agent="ORION", loop=loop_t, mode=mode, domain=domain,
            signal=text, confidence=conf,
            flags=["orchestrator","synthesis","extended_thinking",
                   f"tier_{'opus' if 'opus' in model else 'sonnet'}"],
            weight=1.0,
        )

    async def _stream_text(self, kwargs: Dict[str, Any], cfg: MythosCognitiveConfig) -> str:
        chunks: List[str] = []
        async with self.client.messages.stream(**kwargs) as stream:  # type: ignore
            async for chunk in stream.text_stream:
                chunks.append(chunk)
        return "".join(chunks)

    async def stream_orion_live(
        self,
        request:  str,
        domain:   str,
        contribs: List[AgentContribution],
        cfg:      MythosCognitiveConfig,
    ) -> AsyncGenerator[str, None]:
        valid = [c for c in contribs if "circuit_open" not in c.flags]
        sums  = "\n\n".join(f"## {c.agent}: {c.signal[:300]}" for c in valid)
        budget = max(8000, THINKING_BUDGET.get(domain, 6000))
        kwargs: Dict[str, Any] = {
            "model":       AGENT_MODEL_TIER.get("ORION","claude-sonnet-4-6"),
            "max_tokens":  budget + 2048,
            "system":      [{"type":"text","text":AGENT_PERSONAS["ORION"],"cache_control":{"type":"ephemeral"}}],
            "messages":    [{"role":"user","content":f"Request:{request}\nDomain:{domain}\n\n{sums}"}],
            "thinking":    {"type":"enabled","budget_tokens":budget},
            "temperature": 1,
        }
        async with self.client.messages.stream(**kwargs) as stream:  # type: ignore
            async for chunk in stream.text_stream:
                yield chunk
