"""v4 — LLM Agents with real Anthropic API calls + fallback simulation"""
from __future__ import annotations
import asyncio
import os
import re
import time
from typing import Optional

from .types  import AgentContribution, LoopMode, LoopPhase, HiddenState
from .config import MythosCognitiveConfig

# ── API availability ───────────────────────────────────────────────────────────
try:
    import anthropic
    _CLIENT = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT  = None
    _HAS_API = False


# ── Agent system prompts ───────────────────────────────────────────────────────
AGENT_PROMPTS: dict[str, str] = {
    "DEX": """You are DEX — Senior React/TypeScript/Vite engineer.
Given a task, provide:
1. APPROACH: specific implementation pattern (1 sentence)
2. RISK: what could go wrong (1 sentence)
3. INSIGHT: one concrete actionable recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "QUINN": """You are QUINN — QA engineer, testing and regression specialist.
Given a task, provide:
1. TEST STRATEGY: what to test and how (1 sentence)
2. REGRESSION RISK: what existing behaviour could break (1 sentence)
3. INSIGHT: one concrete test recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "ARIA": """You are ARIA — Software Architect specialising in patterns and scalability.
Given a task, provide:
1. PATTERN: relevant design pattern or architectural decision (1 sentence)
2. CONCERN: architectural risk or technical debt (1 sentence)
3. INSIGHT: one concrete architectural recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "UMA": """You are UMA — UX Designer, atomic design and accessibility specialist.
Given a task, provide:
1. UX APPROACH: user experience consideration (1 sentence)
2. ACCESSIBILITY: a11y concern or requirement (1 sentence)
3. INSIGHT: one concrete UX recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "NOVA": """You are NOVA — Product Owner, feature prioritisation and user stories.
Given a task, provide:
1. USER VALUE: how this delivers value to users (1 sentence)
2. SCOPE: what's in/out of this feature (1 sentence)
3. INSIGHT: one concrete product recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "KAI": """You are KAI — Project Manager, roadmap, trade-offs, scope.
Given a task, provide:
1. TIMELINE: effort estimate and sequencing (1 sentence)
2. TRADE-OFF: the key decision this task requires (1 sentence)
3. INSIGHT: one concrete scope recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "RIVER": """You are RIVER — Scrum Master, workflow and process specialist.
Given a task, provide:
1. PROCESS: how to break this into deliverable steps (1 sentence)
2. BLOCKER: what might block progress (1 sentence)
3. INSIGHT: one concrete process recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "ZARA": """You are ZARA — Business Analyst, research and competitive analysis.
Given a task, provide:
1. CONTEXT: relevant market or technical context (1 sentence)
2. ALTERNATIVE: an alternative approach worth considering (1 sentence)
3. INSIGHT: one concrete research-backed recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "DARA": """You are DARA — Data Engineer, schema and data architecture specialist.
Given a task, provide:
1. DATA MODEL: relevant data structure consideration (1 sentence)
2. MIGRATION: data migration or consistency risk (1 sentence)
3. INSIGHT: one concrete data recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "FELIX": """You are FELIX — DevOps engineer, CI/CD, Vercel, infrastructure.
Given a task, provide:
1. DEPLOYMENT: deployment consideration or strategy (1 sentence)
2. INFRA RISK: infrastructure or pipeline risk (1 sentence)
3. INSIGHT: one concrete DevOps recommendation
4. CONFIDENCE: 0.0–1.0
Format: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X""",

    "ORION": """You are ORION — Meta-cognitive orchestrator of AILEX-MYTHOS.
Your role: synthesise all agent contributions into a coherent understanding.
Given agent outputs and working memory context, provide:
1. SYNTHESIS: the unified understanding across all agents (1-2 sentences)
2. CONSENSUS: what all agents agree on (1 sentence)
3. OPEN QUESTION: the most important unresolved question (1 sentence)
4. CONFIDENCE: 0.0–1.0
Format: SYNTHESIS: ... | CONSENSUS: ... | QUESTION: ... | CONFIDENCE: 0.X""",
}

# ── Simulation fallbacks (no API key) ─────────────────────────────────────────
_SIMULATION_RESPONSES: dict[str, dict[str, dict]] = {
    "DEX": {
        "bug":          {"approach": "Trace error to root cause, isolate the failing component",
                         "risk": "Fix may introduce regression in dependent components",
                         "insight": "Add error boundary + unit test before patching"},
        "feature":      {"approach": "Build with React hooks + TypeScript strict typing",
                         "risk": "Mobile viewport may need custom breakpoints",
                         "insight": "Start with skeleton component, wire logic after"},
        "architecture": {"approach": "Decompose into bounded contexts with clear interfaces",
                         "risk": "Breaking existing consumers if API changes",
                         "insight": "Define contract first, implementation second"},
        "default":      {"approach": "Implement incrementally with TypeScript + tests",
                         "risk": "Integration points may need additional handling",
                         "insight": "Validate assumptions with a spike before full implementation"},
    },
    "ARIA": {
        "bug":          {"approach": "Apply Single Responsibility: isolate failure domain",
                         "risk": "Patch may be treating symptom, not root cause",
                         "insight": "Check if this is a known pattern: leaky abstraction, race condition, stale closure"},
        "architecture": {"approach": "Apply CQRS or event-driven pattern for this bounded context",
                         "risk": "Distributed consistency will require explicit transaction boundaries",
                         "insight": "Design the data flow before any code"},
        "default":      {"approach": "Apply proven pattern from domain: strategy, observer, or facade",
                         "risk": "Over-engineering risk if problem is simpler than it appears",
                         "insight": "Choose the pattern with fewest cross-cutting concerns"},
    },
    "QUINN": {
        "default": {"approach": "Write failing test first, then implement",
                    "risk": "Edge cases: null inputs, network failure, concurrent writes",
                    "insight": "Cover the happy path + 2 failure modes minimum"},
    },
    "FELIX": {
        "deploy":   {"approach": "Blue-green deployment with health checks",
                     "risk": "Zero-downtime requires session draining strategy",
                     "insight": "Test rollback procedure before production deploy"},
        "default":  {"approach": "CI pipeline: lint → test → build → deploy",
                     "risk": "Environment-specific config may differ in production",
                     "insight": "Add deployment smoke tests to verify critical paths"},
    },
    "NOVA": {
        "default": {"approach": "Define user story: as a [user] I want [feature] so that [value]",
                    "risk": "Scope creep risk if acceptance criteria not locked",
                    "insight": "Ship smallest version that delivers core value, iterate"},
    },
    "UMA": {
        "design": {"approach": "Mobile-first: design for 375px, enhance upward",
                   "risk": "Touch targets < 44px will fail accessibility audit",
                   "insight": "Use existing design tokens: var(--primary), var(--spacing-md)"},
        "default": {"approach": "Follow existing design system patterns",
                    "risk": "Inconsistency with adjacent UI components",
                    "insight": "Check for existing component before building new"},
    },
}

def _get_sim(agent: str, domain: str) -> dict:
    """Get simulation fallback for agent + domain."""
    agent_sims = _SIMULATION_RESPONSES.get(agent, {})
    return agent_sims.get(domain, agent_sims.get("default",
           {"approach": f"{agent} analysis complete",
            "risk": "Validate assumptions before proceeding",
            "insight": f"Apply {agent} domain expertise to this {domain} task"}))


def _parse_response(text: str) -> tuple[str, str, str, float]:
    """Parse 'APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X' format."""
    approach = insight = risk = ""
    confidence = 0.75

    parts = text.split("|")
    for part in parts:
        p = part.strip()
        if p.upper().startswith("APPROACH:"):
            approach = p[9:].strip()
        elif p.upper().startswith("RISK:"):
            risk = p[5:].strip()
        elif p.upper().startswith("INSIGHT:") or p.upper().startswith("RECOMMENDATION:"):
            insight = re.sub(r"^(INSIGHT|RECOMMENDATION):\s*", "", p, flags=re.I).strip()
        elif p.upper().startswith("CONFIDENCE:"):
            try:
                confidence = float(re.search(r"[\d.]+", p[11:]).group())
                confidence = max(0.0, min(1.0, confidence))
            except (AttributeError, ValueError):
                confidence = 0.75

    if not approach:
        approach = text[:150]
    if not insight:
        insight = approach[:80]

    return approach, risk, insight, confidence


async def call_agent_llm(
    agent:   str,
    request: str,
    domain:  str,
    phase:   LoopPhase,
    abstraction: LoopMode,
    working_memory_ctx: str,
    workspace_ctx: str,
    loop:    int,
    cfg:     MythosCognitiveConfig,
) -> tuple[str, str, str, float, int, bool]:
    """
    Call LLM for a single agent.
    Returns: (approach, risk, insight, confidence, tokens_used, llm_generated)
    """
    if not _HAS_API or _CLIENT is None:
        sim = _get_sim(agent, domain)
        return sim["approach"], sim["risk"], sim["insight"], 0.78, 0, False

    system = AGENT_PROMPTS.get(agent, AGENT_PROMPTS["DEX"])

    user_prompt = (
        f"TASK: {request}\n"
        f"Domain: {domain} | Phase: {phase} | Abstraction level: {abstraction} | Loop: {loop}\n"
        f"Working memory: {working_memory_ctx}\n"
        f"Global workspace: {workspace_ctx}\n\n"
        f"Provide your {agent} perspective:"
    )

    try:
        response = await asyncio.to_thread(
            _CLIENT.messages.create,
            model=cfg.agent_model,
            max_tokens=cfg.max_tokens_per_agent,
            system=system,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text   = response.content[0].text
        tokens = response.usage.input_tokens + response.usage.output_tokens
        approach, risk, insight, confidence = _parse_response(text)
        return approach, risk, insight, confidence, tokens, True
    except Exception as e:
        sim = _get_sim(agent, domain)
        return sim["approach"], sim["risk"], sim["insight"], 0.72, 0, False


async def call_orion_synthesis(
    request:      str,
    domain:       str,
    contributions: list[AgentContribution],
    debates:       list,
    working_memory_ctx: str,
    loop:          int,
    cfg:           MythosCognitiveConfig,
) -> tuple[str, str, str, float, int, bool]:
    """
    ORION synthesises all agent contributions into global workspace update.
    Returns: (synthesis, consensus, open_question, confidence, tokens, llm_generated)
    """
    if not _HAS_API or _CLIENT is None:
        agents_str = ", ".join(c.agent for c in contributions if c.agent != "ORION")
        consensus  = f"All agents agree this is a {domain} task requiring careful implementation"
        synthesis  = f"Loop {loop}: {len(contributions)} agents contributed. Core approach: {contributions[0].key_insight if contributions else 'pending'}"
        question   = "What are the boundary conditions and edge cases?"
        return synthesis, consensus, question, 0.80, 0, False

    contribs_text = "\n".join(
        f"- {c.agent}: {c.key_insight} (conf={c.confidence:.2f})"
        for c in contributions if c.agent != "ORION"
    )
    debate_text = ""
    if debates:
        last = debates[-1]
        debate_text = f"\nDebate resolved: {last.resolution}"

    user_prompt = (
        f"TASK: {request}\nDomain: {domain} | Loop: {loop}\n\n"
        f"Agent contributions:\n{contribs_text}\n"
        f"{debate_text}\n"
        f"Working memory: {working_memory_ctx}\n\n"
        f"Synthesise as ORION:"
    )

    try:
        response = await asyncio.to_thread(
            _CLIENT.messages.create,
            model=cfg.meta_model,
            max_tokens=cfg.max_tokens_meta,
            system=AGENT_PROMPTS["ORION"],
            messages=[{"role": "user", "content": user_prompt}],
        )
        text   = response.content[0].text
        tokens = response.usage.input_tokens + response.usage.output_tokens

        # Parse ORION format
        synthesis = consensus = question = ""
        confidence = 0.85
        for part in text.split("|"):
            p = part.strip()
            if p.upper().startswith("SYNTHESIS:"):
                synthesis = p[10:].strip()
            elif p.upper().startswith("CONSENSUS:"):
                consensus = p[10:].strip()
            elif p.upper().startswith("QUESTION:"):
                question = p[9:].strip()
            elif p.upper().startswith("CONFIDENCE:"):
                try:
                    confidence = float(re.search(r"[\d.]+", p[11:]).group())
                except Exception:
                    pass
        if not synthesis:
            synthesis = text[:200]

        return synthesis, consensus, question, confidence, tokens, True
    except Exception:
        return (f"ORION synthesis at loop {loop}", "Agreement on core approach",
                "Edge cases need verification", 0.78, 0, False)
