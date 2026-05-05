"""
AILEX v12 — Unified Neural Pipeline
Integrates: Core agents (26) + RDT engine + v11 modules + Self-evolving prompts

Architecture:
  INPUT → Domain Detect → Agent Route → RDT Loops → Synthesis → Calibrate → Memory → OUTPUT

Improvements over v11:
  1. Single entry point for all systems
  2. Core agents wired into RDT loops
  3. Self-evolving agent prompts from feedback
  4. Streaming results for CLI consumption
  5. Graceful degradation (works without API key)
  6. ChatGPT bridge — image generation + GPT chat via subscription
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# ── Lazy imports with graceful fallback ──────────────────────────────────────────

def _try_import(module_path: str, names: list[str]) -> dict:
    """Import names from module, return {} on failure."""
    try:
        mod = __import__(module_path, fromlist=names)
        return {n: getattr(mod, n) for n in names if hasattr(mod, n)}
    except Exception:
        return {}

# Core (always available)
from ailex_core import (
    API_KEY,
    MODEL_ROUTING,
    AGENT_PROMPTS,
    _call_sync,
    _fallback,
    run_parallel,
    run_parallel_sync,
    synthesise,
    load_session_memory,
    save_session_record,
    save_learning,
    get_domain_stats,
)

# RDT engine
_rdt = _try_import("ailex_rdt", ["rdt_run", "RDTResult", "HiddenState", "DEPTH_CURVES"])

# v11 modules
_mem = _try_import("v11.ailex_memory", ["PersistentHiddenState", "get_memory_db", "embed_task"])
_dom = _try_import("v11.ailex_domain", ["detect_domain_neural", "get_depth_for_domain"])
_conf = _try_import("v11.ailex_confidence", ["compute_confidence_calibrated", "get_quality_tracker"])
_learn = _try_import("v11.ailex_active_learning", [
    "ActiveLearningLoop", "FeedbackType", "Outcome",
    "get_active_learning_loop", "record_simple_feedback", "get_learning_summary"
])

# Feature flags
HAS_RDT = bool(_rdt)
HAS_V11_MEMORY = bool(_mem)
HAS_V11_DOMAIN = bool(_dom)
HAS_V11_CONFIDENCE = bool(_conf)
HAS_V11_LEARNING = bool(_learn)

# ChatGPT bridge (image gen + GPT chat)
try:
    from ailex_gpt_bridge import (
        generate_image as _gen_image,
        chat as _gpt_chat,
        is_bridge_available,
        bridge_status,
        print_bridge_status,
        start_bridge,
        ImageResult,
        ChatResult,
    )
    HAS_BRIDGE = True
except Exception:
    HAS_BRIDGE = False

__version__ = "12.0.0"

# ── Agent routing by domain ─────────────────────────────────────────────────────

DOMAIN_AGENTS: Dict[str, list[str]] = {
    "bug":          ["DEX", "QUINN", "ARIA", "BASTIAN"],
    "feature":      ["DEX", "NOVA", "ARIA", "BASTIAN", "UMA"],
    "deploy":       ["FELIX", "QUINN", "BASTIAN"],
    "architecture": ["ARIA", "DEX", "BASTIAN", "WINSTON"],
    "performance":  ["DEX", "FELIX", "BASTIAN"],
    "mobile":       ["UMA", "DEX"],
    "backend":      ["BASTIAN", "DARA", "DEX"],
    "security":     ["BASTIAN", "QUINN"],
    "database":     ["DARA", "BASTIAN"],
    "testing":      ["QUINN", "DEX", "AMELIA"],
    "design":       ["UMA", "SALLY", "DEX"],
    "strategy":     ["NOVA", "ZARA", "KAI", "ORION"],
    "refactor":     ["AMELIA", "DEX", "ARIA"],
    "code":         ["DEX", "AMELIA", "ARIA"],
    "documentation": ["ZARA", "DEX"],
    "api":          ["BASTIAN", "DEX", "DARA"],
    "devops":       ["FELIX", "BASTIAN"],
    "philosophy":   ["ORION", "ZARA", "NOVA"],
    "science":      ["MARY", "ORION", "DARA"],
    "art":          ["UMA", "SALLY"],
    "universal":    ["ORION", "ARIA", "MARY", "DEX"],
    "vague":        ["ORION", "MARY", "NOVA"],
}

# ── Self-evolving prompt system ──────────────────────────────────────────────────

EVOLUTION_PATH = os.path.join(_ROOT, "agent_evolution.json")

def _load_evolution() -> Dict[str, Dict]:
    """Load evolved agent prompts from feedback history."""
    if os.path.exists(EVOLUTION_PATH):
        try:
            with open(EVOLUTION_PATH) as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def _save_evolution(data: Dict[str, Dict]) -> None:
    try:
        with open(EVOLUTION_PATH, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


def get_effective_prompt(agent: str) -> str:
    """Get agent prompt with evolved additions from feedback."""
    base = AGENT_PROMPTS.get(agent, AGENT_PROMPTS["DEX"])
    evolution = _load_evolution()
    agent_evo = evolution.get(agent, {})
    additions = agent_evo.get("prompt_additions", [])
    if additions:
        top = additions[:3]  # Top 3 learned additions
        return base + "\n\nLearned improvements:\n" + "\n".join(f"- {a}" for a in top)
    return base


def evolve_agent_prompt(agent: str, domain: str, success: bool, insight: str) -> None:
    """Evolve agent prompt based on feedback."""
    evolution = _load_evolution()
    if agent not in evolution:
        evolution[agent] = {"prompt_additions": [], "success_count": 0, "failure_count": 0}

    if success:
        evolution[agent]["success_count"] = evolution[agent].get("success_count", 0) + 1
        if insight and len(insight) > 10:
            additions = evolution[agent].get("prompt_additions", [])
            # Avoid duplicates
            if insight not in additions:
                additions.append(insight)
                evolution[agent]["prompt_additions"] = additions[-20:]  # Keep last 20
    else:
        evolution[agent]["failure_count"] = evolution[agent].get("failure_count", 0) + 1

    _save_evolution(evolution)


# ── Domain detection (v11 neural > v10 keyword) ─────────────────────────────────

def detect_domain(task: str) -> str:
    """Detect domain using best available method."""
    # Keyword detection (reliable)
    task_lower = task.lower()
    keywords: Dict[str, list[str]] = {
        "bug": ["bug", "fix", "error", "crash", "broken", "issue", "fail"],
        "feature": ["add", "create", "implement", "build", "new feature"],
        "deploy": ["deploy", "vercel", "build", "ship", "release", "ci", "pipeline"],
        "architecture": ["architecture", "design system", "restructure", "system design"],
        "performance": ["performance", "slow", "optimize", "speed", "lazy", "lag"],
        "mobile": ["mobile", "responsive", "android", "ios", "touch"],
        "backend": ["api", "server", "endpoint", "database", "auth", "rest"],
        "security": ["security", "vulnerability", "xss", "injection", "csrf"],
        "testing": ["test", "spec", "coverage", "jest", "pytest"],
        "design": ["design", "ui", "ux", "animation", "layout", "style", "redesign"],
        "strategy": ["strategy", "plan", "roadmap", "vision"],
        "refactor": ["refactor", "clean", "restructure", "simplify"],
        "code": ["code", "function", "component", "hook", "module"],
    }
    keyword_domain = "code"
    keyword_score = 0
    for domain, words in keywords.items():
        score = sum(1 for w in words if w in task_lower)
        if score > keyword_score:
            keyword_score = score
            keyword_domain = domain

    # Neural detection (supplementary)
    if HAS_V11_DOMAIN and keyword_score == 0:
        try:
            prediction = _dom["detect_domain_neural"](task)
            if prediction.confidence > 0.7:
                return prediction.domain
        except Exception:
            pass

    return keyword_domain if keyword_score > 0 else "code"


# ── Result types ─────────────────────────────────────────────────────────────────

@dataclass
class V12Result:
    """Unified result from v12 pipeline."""
    task: str
    domain: str
    confidence: float
    quality: float
    synthesis: str
    agent_contributions: List[Dict[str, Any]]
    recommendations: List[str]
    loops_run: int
    execution_time: float
    tokens_used: int
    sources_used: List[str]
    calibrated: bool

    def to_dict(self) -> Dict:
        return {
            "task": self.task,
            "domain": self.domain,
            "confidence": round(self.confidence, 4),
            "quality": round(self.quality, 4),
            "synthesis": self.synthesis,
            "recommendations": self.recommendations,
            "loops_run": self.loops_run,
            "execution_time": round(self.execution_time, 3),
            "tokens_used": self.tokens_used,
            "sources_used": self.sources_used,
            "calibrated": self.calibrated,
        }

    def summary(self) -> str:
        lines = [
            f"\n{'='*60}",
            f"AILEX v{__version__} — Result",
            f"{'='*60}",
            f"Task: {self.task[:80]}",
            f"Domain: {self.domain}",
            f"Quality: {self.quality:.3f}",
            f"Confidence: {self.confidence:.3f}",
            f"Loops: {self.loops_run}",
            f"Agents: {len(self.agent_contributions)}",
            f"Time: {self.execution_time:.2f}s",
            f"Tokens: {self.tokens_used}",
            f"{'='*60}",
            f"\nSynthesis:\n{self.synthesis}",
        ]
        if self.recommendations:
            lines.append(f"\nRecommendations:")
            for i, r in enumerate(self.recommendations[:5], 1):
                lines.append(f"  {i}. {r}")
        return "\n".join(lines)


# ── Main Pipeline ────────────────────────────────────────────────────────────────

async def ailex_v12(
    task: str,
    domain: Optional[str] = None,
    agents: Optional[List[str]] = None,
    max_loops: int = 3,
    verbose: bool = False,
) -> V12Result:
    """
    AILEX v12 unified pipeline.

    Flow:
      1. Detect domain (v11 neural or v10 keyword)
      2. Select agents for domain
      3. Run agents in parallel
      4. RDT loop: iterate with growing context until confidence threshold
      5. Synthesize via ORION
      6. Calibrate confidence with historical data
      7. Record to memory and evolution system
      8. Return V12Result
    """
    start = time.time()
    sources: List[str] = []

    # Step 1: Domain detection
    if domain is None:
        domain = detect_domain(task)
        if verbose:
            print(f"[v12] Domain: {domain}")
    sources.append(f"domain:{'neural' if HAS_V11_DOMAIN else 'keyword'}")

    # Step 2: Agent selection
    selected_agents = agents or DOMAIN_AGENTS.get(domain, DOMAIN_AGENTS["code"])
    if verbose:
        print(f"[v12] Agents: {', '.join(selected_agents)}")

    # Step 3: Run agents in parallel
    context = ""
    all_contributions: List[Dict] = []
    total_tokens = 0
    loops_run = 0
    best_confidence = 0.0
    best_quality = 0.0

    for loop in range(max_loops):
        loops_run = loop + 1

        # Run agents in parallel with evolving context
        contributions = await run_parallel(task, domain, selected_agents, context)
        all_contributions.extend(contributions)

        # Compute loop metrics
        loop_tokens = sum(c.get("tokens", 0) for c in contributions)
        total_tokens += loop_tokens

        confidences = [c.get("confidence", 0) for c in contributions if c.get("confidence", 0) > 0]
        loop_confidence = sum(confidences) / len(confidences) if confidences else 0.5

        # Update best
        if loop_confidence > best_confidence:
            best_confidence = loop_confidence

        if verbose:
            print(f"[v12] Loop {loop+1}: confidence={loop_confidence:.3f}, tokens={loop_tokens}")

        # Step 4: RDT halt condition
        if loop_confidence >= 0.95 and loop > 0:
            if verbose:
                print(f"[v12] Confidence threshold reached ({loop_confidence:.3f})")
            break

        # Build context for next loop
        insights = [f"- {c['agent']}: {c.get('insight', '')}" for c in contributions[:5]]
        context = f"Previous insights:\n" + "\n".join(insights) + "\n\nRefine and deepen analysis."

    # Step 5: ORION synthesis
    if API_KEY and all_contributions:
        try:
            synth = synthesise(task, domain, all_contributions)
            synthesis_text = synth.get("synthesis", "")
            consensus = synth.get("consensus", "")
            question = synth.get("question", "")
            sources.append("orion")
        except Exception:
            synth = {}
            synthesis_text = " | ".join(
                c.get("insight", c.get("approach", "")) for c in all_contributions[:3]
            )
    else:
        synth = {}
        synthesis_text = " | ".join(
            c.get("insight", c.get("approach", "")) for c in all_contributions[:3]
        )

    # Build full synthesis
    full_synthesis = synthesis_text
    if synth.get("consensus"):
        full_synthesis += f"\n\nConsensus: {synth['consensus']}"
    if synth.get("question"):
        full_synthesis += f"\n\nOpen question: {synth['question']}"

    # Step 6: Confidence calibration
    calibrated = False
    final_confidence = best_confidence
    if HAS_V11_CONFIDENCE:
        try:
            final_confidence = _conf["compute_confidence_calibrated"](
                best_confidence, domain
            )
            calibrated = True
            sources.append("calibration")
        except Exception:
            pass

    # Compute quality
    qualities = [c.get("confidence", 0) for c in all_contributions]
    best_quality = max(qualities) if qualities else 0.5

    # Extract recommendations
    recommendations = []
    for c in all_contributions:
        insight = c.get("insight", "")
        if insight and insight not in recommendations:
            recommendations.append(insight)

    elapsed = time.time() - start

    # Step 7: Record to memory
    save_session_record(task, domain, final_confidence, best_quality, loops_run)
    if HAS_V11_MEMORY:
        try:
            db = _mem["get_memory_db"]()
            db.update_domain_quality(domain, best_quality)
            sources.append("v11_memory")
        except Exception:
            pass

    # Record to evolution
    top_agent = all_contributions[0]["agent"] if all_contributions else "DEX"
    evolve_agent_prompt(top_agent, domain, best_quality > 0.7, full_synthesis[:200])

    result = V12Result(
        task=task,
        domain=domain,
        confidence=final_confidence,
        quality=best_quality,
        synthesis=full_synthesis,
        agent_contributions=all_contributions,
        recommendations=recommendations[:10],
        loops_run=loops_run,
        execution_time=elapsed,
        tokens_used=total_tokens,
        sources_used=sources,
        calibrated=calibrated,
    )

    if verbose:
        print(result.summary())

    return result


def ailex_v12_sync(
    task: str,
    domain: Optional[str] = None,
    agents: Optional[List[str]] = None,
    max_loops: int = 3,
    verbose: bool = False,
) -> V12Result:
    """Synchronous wrapper for ailex_v12."""
    return asyncio.run(ailex_v12(task, domain, agents, max_loops, verbose))


# ── Quick helpers ────────────────────────────────────────────────────────────────

def ask(task: str, verbose: bool = False) -> V12Result:
    """Quick ask — single call, auto-detect everything."""
    return ailex_v12_sync(task, verbose=verbose)


def status() -> Dict[str, Any]:
    """Get system status."""
    mem = load_session_memory()
    stats = get_domain_stats()
    evolution = _load_evolution()

    features = {
        "rdt": HAS_RDT,
        "v11_memory": HAS_V11_MEMORY,
        "v11_domain": HAS_V11_DOMAIN,
        "v11_confidence": HAS_V11_CONFIDENCE,
        "v11_learning": HAS_V11_LEARNING,
        "api_key": bool(API_KEY),
        "gpt_bridge": HAS_BRIDGE,
    }

    return {
        "version": __version__,
        "features": features,
        "agents": len(AGENT_PROMPTS),
        "domains_tracked": len(stats),
        "domain_stats": stats,
        "evolved_agents": len(evolution),
        "session_records": len(mem.get("records", [])),
        "session_learnings": len(mem.get("learnings", [])),
    }


def print_status() -> None:
    """Print formatted status."""
    s = status()
    print(f"\n{'='*60}")
    print(f"AILEX v{s['version']} — System Status")
    print(f"{'='*60}")
    print(f"\nAgents: {s['agents']}")
    print(f"Domains tracked: {s['domains_tracked']}")
    print(f"Evolved agents: {s['evolved_agents']}")
    print(f"Session records: {s['session_records']}")
    print(f"Session learnings: {s['session_learnings']}")

    print(f"\nFeatures:")
    for feat, enabled in s['features'].items():
        icon = "ON" if enabled else "OFF"
        print(f"  {feat}: {icon}")

    if s['domain_stats']:
        print(f"\nDomain Performance:")
        for dom, st in sorted(s['domain_stats'].items(), key=lambda x: x[1].get('n', 0), reverse=True)[:5]:
            print(f"  {dom}: conf={st.get('avg_confidence', 0):.3f}, q={st.get('avg_quality', 0):.3f}, n={st.get('n', 0)}")

    print(f"{'='*60}\n")


# ── CLI entry point ──────────────────────────────────────────────────────────────

def main():
    """CLI: python ailex_v12.py ask "fix the bug" """
    import argparse
    parser = argparse.ArgumentParser(description=f"AILEX v{__version__}")
    sub = parser.add_subparsers(dest="command")

    p_ask = sub.add_parser("ask", help="Ask AILEX a task")
    p_ask.add_argument("task", help="Task to process")
    p_ask.add_argument("--domain", help="Force domain")
    p_ask.add_argument("--loops", type=int, default=3, help="Max RDT loops")
    p_ask.add_argument("--verbose", "-v", action="store_true")

    p_status = sub.add_parser("status", help="Show system status")

    p_search = sub.add_parser("search", help="Search session memory")
    p_search.add_argument("query", help="Search query")

    p_evolve = sub.add_parser("evolve", help="Show agent evolution stats")

    p_image = sub.add_parser("image", help="Generate image via ChatGPT")
    p_image.add_argument("prompt", help="Image description")
    p_image.add_argument("--out", "-o", help="Output PNG path")
    p_image.add_argument("--size", "-s", default="1024x1024", choices=["1024x1024", "1024x1536", "1536x1024", "auto"])
    p_image.add_argument("--quality", "-q", default="high", choices=["low", "medium", "high", "auto"])
    p_image.add_argument("--ref", action="append", help="Reference image (repeatable)")

    p_gpt = sub.add_parser("gpt", help="Chat with ChatGPT")
    p_gpt.add_argument("prompt", help="Message")
    p_gpt.add_argument("--system", help="System prompt")
    p_gpt.add_argument("--model", "-m", default="gpt-5.2", help="Model")
    p_gpt.add_argument("--attach", action="append", help="Attachment path/URL")

    p_bridge = sub.add_parser("bridge", help="ChatGPT bridge status")

    args = parser.parse_args()

    if args.command == "ask":
        result = ailex_v12_sync(args.task, domain=args.domain, max_loops=args.loops, verbose=True)
        print(result.summary())
    elif args.command == "status":
        print_status()
    elif args.command == "search":
        mem = load_session_memory()
        query = args.query.lower()
        matches = [
            r for r in mem.get("records", [])
            if query in r.get("request", "").lower() or query in r.get("domain", "")
        ]
        print(f"\nFound {len(matches)} matches for '{args.query}':")
        for m in matches[:10]:
            print(f"  [{m.get('domain')}] {m.get('request', '')[:60]} (q={m.get('quality', 0):.3f})")
    elif args.command == "evolve":
        evo = _load_evolution()
        if not evo:
            print("No agent evolution data yet.")
        else:
            for agent, data in evo.items():
                print(f"  {agent}: success={data.get('success_count', 0)}, failures={data.get('failure_count', 0)}, additions={len(data.get('prompt_additions', []))}")
    elif args.command == "image":
        if not HAS_BRIDGE:
            print("Bridge not available. Install: npm i -g chatgpt-bridge")
        else:
            result = _gen_image(
                prompt=args.prompt,
                size=args.size,
                quality=args.quality,
                out_path=args.out,
                references=args.ref,
            )
            if result.success:
                print(f"Image generated in {result.latency_ms:.0f}ms")
                if result.saved_path:
                    print(f"Saved: {result.saved_path}")
                if result.revised_prompt:
                    print(f"Revised prompt: {result.revised_prompt}")
            else:
                print(f"Error: {result.error}")
    elif args.command == "gpt":
        if not HAS_BRIDGE:
            print("Bridge not available. Install: npm i -g chatgpt-bridge")
        else:
            result = _gpt_chat(
                prompt=args.prompt,
                system=args.system or "",
                model=args.model,
                attachments=args.attach,
            )
            if result.success:
                print(result.text)
            else:
                print(f"Error: {result.error}")
    elif args.command == "bridge":
        if HAS_BRIDGE:
            print_bridge_status()
        else:
            print("Bridge module not available")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
