"""v5 — LLM Agents with prompt caching (FIX-6) + cost tracking (FIX-15)"""
from __future__ import annotations
import asyncio
import os
import re
from typing import Optional

from .types  import AgentContribution, LoopPhase, LoopMode, CostTracker
from .config import MythosCognitiveConfig

try:
    import anthropic
    _CLIENT  = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY",""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT  = None
    _HAS_API = False


AGENT_PROMPTS: dict[str, str] = {
    "DEX":  "You are DEX — Senior React/TypeScript/Vite engineer. Given a task provide:\nAPPROACH: implementation pattern (1 sentence)\nRISK: what could go wrong (1 sentence)\nINSIGHT: one concrete actionable recommendation\nCONFIDENCE: 0.0-1.0\nFormat exactly: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "QUINN":"You are QUINN — QA and testing specialist. Given a task provide:\nAPPROACH: test strategy (1 sentence)\nRISK: regression risk (1 sentence)\nINSIGHT: concrete test recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "ARIA": "You are ARIA — Software Architect. Given a task provide:\nAPPROACH: design pattern or architectural decision (1 sentence)\nRISK: architectural concern (1 sentence)\nINSIGHT: concrete architectural recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "UMA":  "You are UMA — UX Designer. Given a task provide:\nAPPROACH: UX consideration (1 sentence)\nRISK: accessibility or usability concern (1 sentence)\nINSIGHT: concrete UX recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "NOVA": "You are NOVA — Product Owner. Given a task provide:\nAPPROACH: user value statement (1 sentence)\nRISK: scope or priority concern (1 sentence)\nINSIGHT: concrete product recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "KAI":  "You are KAI — Project Manager. Given a task provide:\nAPPROACH: effort estimate and sequencing (1 sentence)\nRISK: timeline or dependency risk (1 sentence)\nINSIGHT: concrete scope recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "FELIX":"You are FELIX — DevOps engineer. Given a task provide:\nAPPROACH: deployment consideration (1 sentence)\nRISK: infrastructure or pipeline risk (1 sentence)\nINSIGHT: concrete DevOps recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "ZARA": "You are ZARA — Business Analyst. Given a task provide:\nAPPROACH: relevant context or alternative (1 sentence)\nRISK: assumption risk (1 sentence)\nINSIGHT: concrete research-backed recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "DARA": "You are DARA — Data Engineer. Given a task provide:\nAPPROACH: data model consideration (1 sentence)\nRISK: data consistency or migration risk (1 sentence)\nINSIGHT: concrete data recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "RIVER":"You are RIVER — Scrum Master. Given a task provide:\nAPPROACH: process breakdown (1 sentence)\nRISK: process blocker (1 sentence)\nINSIGHT: concrete workflow recommendation\nCONFIDENCE: 0.0-1.0\nFormat: APPROACH: ... | RISK: ... | INSIGHT: ... | CONFIDENCE: 0.X",
    "ORION":"You are ORION — Meta-cognitive synthesizer. Given agent contributions provide:\nSYNTHESIS: unified understanding (1-2 sentences)\nCONSENSUS: what all agents agree on (1 sentence)\nQUESTION: most important open question (1 sentence)\nCONFIDENCE: 0.0-1.0\nFormat: SYNTHESIS: ... | CONSENSUS: ... | QUESTION: ... | CONFIDENCE: 0.X",
}

# FIX-2: Contextual simulation fallbacks (not static)
def _contextual_sim(agent: str, domain: str, request: str) -> dict:
    """Generate contextual simulation based on actual request keywords."""
    req_lower = request.lower()
    words     = req_lower.split()

    # Extract key noun/target from request
    stop_words = {"fix","add","the","a","an","in","for","of","to","and","or","is","are"}
    target = next((w for w in words if w not in stop_words and len(w) > 3), domain)

    domain_approaches = {
        "bug": {
            "DEX":  f"Isolate the {target} failure with console.log + React DevTools, add error boundary",
            "ARIA": f"Apply single responsibility — separate {target} state from rendering logic",
            "QUINN":f"Write regression test covering {target} before patching, add to CI",
        },
        "feature": {
            "DEX":  f"Implement {target} as a custom hook + typed component, mobile-first",
            "NOVA": f"Define acceptance criteria for {target}: happy path + 2 edge cases",
            "ARIA": f"Design {target} as a bounded context with clear interface contracts",
        },
        "deploy": {
            "FELIX":f"Deploy {target} with canary strategy: 5% → 25% → 100% with health checks",
            "QUINN":f"Add smoke tests for {target} critical paths before production deploy",
        },
        "architecture": {
            "ARIA": f"Apply event-driven architecture for {target} to decouple bounded contexts",
            "KAI":  f"Estimate {target} as 3-5 day spike + 2 week implementation, track dependencies",
        },
        "performance": {
            "DEX":  f"Profile {target} with React Profiler, apply useMemo/useCallback selectively",
            "FELIX":f"Check {target} bundle size with vite-bundle-analyzer, enable code splitting",
        },
    }

    agent_defaults = {
        "DEX":  {"approach": f"Implement {target} with TypeScript strict mode + React best practices",
                 "risk": "Integration points may need additional handling",
                 "insight": f"Start with a spike for {target}, validate before full implementation"},
        "QUINN":{"approach": f"Write tests for {target} before implementation (TDD)",
                 "risk": "Edge cases in {target}: null state, network failure, concurrent access",
                 "insight": f"Cover {target} happy path + 2 failure modes minimum"},
        "ARIA": {"approach": f"Apply solid design patterns to {target}, avoid premature abstraction",
                 "risk": f"Over-engineering {target} if requirements unclear",
                 "insight": f"Define {target} contract before implementation"},
        "FELIX":{"approach": f"Ensure {target} deploys cleanly with env var validation",
                 "risk": f"Environment differences may affect {target} in production",
                 "insight": f"Test {target} rollback procedure before production"},
    }

    domain_agents = domain_approaches.get(domain, {})
    if agent in domain_agents:
        approach = domain_agents[agent]
        return {"approach": approach,
                "risk": f"Validate {target} assumptions early",
                "insight": approach[:80]}

    defaults = agent_defaults.get(agent, {
        "approach": f"{agent} analysis: {target} in {domain} context",
        "risk":     f"Validate approach for {target} with domain experts",
        "insight":  f"Apply {agent} expertise: focus on {target} quality and correctness",
    })
    return defaults


def _parse_response(text: str) -> tuple[str, str, str, float]:
    approach = risk = insight = ""
    confidence = 0.75
    for part in text.split("|"):
        p  = part.strip()
        up = p.upper()
        if up.startswith("APPROACH:"):    approach    = p[9:].strip()
        elif up.startswith("RISK:"):      risk        = p[5:].strip()
        elif up.startswith("INSIGHT:") or up.startswith("RECOMMENDATION:"):
            insight = re.sub(r"^(INSIGHT|RECOMMENDATION):\s*", "", p, flags=re.I).strip()
        elif up.startswith("CONFIDENCE:"):
            try:    confidence = max(0.0, min(1.0, float(re.search(r"[\d.]+", p[11:]).group())))
            except: pass
    if not approach: approach = text[:150]
    if not insight:  insight  = approach[:80]
    return approach, risk, insight, confidence


async def call_agent_llm(
    agent:        str,
    request:      str,
    domain:       str,
    phase:        LoopPhase,
    abstraction:  LoopMode,
    wm_ctx:       str,
    ws_ctx:       str,
    tool_ctx:     str,
    loop:         int,
    cfg:          MythosCognitiveConfig,
    cost_tracker: Optional[CostTracker] = None,
) -> tuple[str, str, str, float, int, bool]:
    if not _HAS_API or _CLIENT is None:
        sim = _contextual_sim(agent, domain, request)
        return sim["approach"], sim["risk"], sim["insight"], 0.78, 0, False

    system = AGENT_PROMPTS.get(agent, AGENT_PROMPTS["DEX"])
    tool_section = f"\nFile context:\n{tool_ctx[:500]}" if tool_ctx else ""
    user_msg = (
        f"TASK: {request}\nDomain: {domain} | Phase: {phase} | Level: {abstraction} | Loop: {loop}"
        f"\nWorking memory: {wm_ctx[:200]}\nWorkspace: {ws_ctx[:200]}"
        f"{tool_section}\n\nYour {agent} analysis:"
    )

    try:
        # FIX-6: prompt caching
        if cfg.use_prompt_cache:
            system_param = [{"type": "text", "text": system,
                             "cache_control": {"type": "ephemeral"}}]
        else:
            system_param = system

        response = await asyncio.to_thread(
            _CLIENT.messages.create,
            model=cfg.agent_model,
            max_tokens=cfg.max_tokens_agent,
            system=system_param,
            messages=[{"role": "user", "content": user_msg}],
        )
        text   = response.content[0].text
        usage  = response.usage
        inp    = getattr(usage, "input_tokens", 0)
        out    = getattr(usage, "output_tokens", 0)
        cc     = getattr(usage, "cache_creation_input_tokens", 0)
        cr     = getattr(usage, "cache_read_input_tokens", 0)
        tokens = inp + out
        if cost_tracker:
            cost_tracker.record(cfg.agent_model, inp, out, cc, cr)
        approach, risk, insight, confidence = _parse_response(text)
        return approach, risk, insight, confidence, tokens, True
    except Exception:
        sim = _contextual_sim(agent, domain, request)
        return sim["approach"], sim["risk"], sim["insight"], 0.72, 0, False


async def call_orion_synthesis(
    request:      str,
    domain:       str,
    contribs:     list,
    debates:      list,
    wm_ctx:       str,
    loop:         int,
    cfg:          MythosCognitiveConfig,
    cost_tracker: Optional[CostTracker] = None,
) -> tuple[str, str, str, float, int, bool]:
    if not _HAS_API or _CLIENT is None:
        top_insight = contribs[0].key_insight if contribs else f"{domain} analysis"
        consensus   = f"All agents focused on {domain} task: {request[:60]}"
        question    = "What are the boundary conditions and edge cases?"
        return (f"Synthesising {len(contribs)} agent perspectives. Core: {top_insight[:80]}",
                consensus, question, 0.80, 0, False)

    contribs_text = "\n".join(
        f"- {c.agent} (conf={c.confidence:.2f}, q={c.insight_quality:.2f}): {c.key_insight}"
        for c in contribs if c.agent != "ORION"
    )
    debate_text = f"\nDebate resolved: {debates[-1].resolution}" if debates else ""
    user_msg = (
        f"TASK: {request}\nDomain: {domain} | Loop: {loop}\n"
        f"Agent contributions:\n{contribs_text}{debate_text}\n"
        f"Working memory: {wm_ctx[:150]}\n\nSynthesise as ORION:"
    )
    try:
        if cfg.use_prompt_cache:
            sys_param = [{"type": "text", "text": AGENT_PROMPTS["ORION"],
                          "cache_control": {"type": "ephemeral"}}]
        else:
            sys_param = AGENT_PROMPTS["ORION"]

        response = await asyncio.to_thread(
            _CLIENT.messages.create,
            model=cfg.meta_model,
            max_tokens=cfg.max_tokens_meta,
            system=sys_param,
            messages=[{"role": "user", "content": user_msg}],
        )
        text  = response.content[0].text
        usage = response.usage
        inp, out = getattr(usage,"input_tokens",0), getattr(usage,"output_tokens",0)
        cc  = getattr(usage,"cache_creation_input_tokens",0)
        cr  = getattr(usage,"cache_read_input_tokens",0)
        if cost_tracker:
            cost_tracker.record(cfg.meta_model, inp, out, cc, cr)
        synth = consensus = question = ""
        conf  = 0.85
        for part in text.split("|"):
            p  = part.strip()
            up = p.upper()
            if up.startswith("SYNTHESIS:"):  synth    = p[10:].strip()
            elif up.startswith("CONSENSUS:"): consensus = p[10:].strip()
            elif up.startswith("QUESTION:"):  question  = p[9:].strip()
            elif up.startswith("CONFIDENCE:"):
                try: conf = float(re.search(r"[\d.]+", p[11:]).group())
                except: pass
        return synth or text[:200], consensus, question, conf, inp+out, True
    except Exception:
        top = contribs[0].key_insight if contribs else ""
        return (f"ORION loop {loop}: {top[:80]}", "Core approach agreed", "Edge cases?", 0.78, 0, False)
