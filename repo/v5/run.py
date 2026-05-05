"""
AILEX v5 CLI Bridge
Usage: python run.py "task description" [--agents DEX QUINN ARIA] [--domain feature] [--project /path]
Output: JSON with agent contributions + ORION synthesis
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time

# Add parent dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from v5.pipeline import AILEXMythosPipeline
    from v5.config import MythosCognitiveConfig
    _HAS_PIPELINE = True
except Exception:
    _HAS_PIPELINE = False

try:
    from v5.llm_agents import run_parallel_agents, AGENT_PROMPTS
    _HAS_AGENTS = True
except Exception:
    _HAS_AGENTS = False


MEMORY_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "session_memory.json")


def load_memory() -> dict:
    if os.path.exists(MEMORY_PATH):
        try:
            with open(MEMORY_PATH) as f:
                return json.load(f)
        except Exception:
            pass
    return {"version": "5.0.0", "records": [], "projects": {}}


def save_memory(memory: dict, task: str, domain: str, result: dict) -> None:
    memory.setdefault("records", []).append({
        "request":    task,
        "domain":     domain,
        "loops_run":  result.get("loops", 0),
        "confidence": result.get("confidence", 0.0),
        "quality":    result.get("quality", 0.0),
        "timestamp":  time.time(),
    })
    # Keep last 100 records
    memory["records"] = memory["records"][-100:]
    try:
        with open(MEMORY_PATH, "w") as f:
            json.dump(memory, f, indent=2)
    except Exception:
        pass


def detect_domain(task: str) -> str:
    task_lower = task.lower()
    if any(w in task_lower for w in ["fix", "bug", "broken", "error", "crash", "fail"]):
        return "bug"
    if any(w in task_lower for w in ["add", "create", "new feature", "implement", "build"]):
        return "feature"
    if any(w in task_lower for w in ["deploy", "vercel", "production", "release", "push"]):
        return "deploy"
    if any(w in task_lower for w in ["architect", "design", "pattern", "structure", "refactor"]):
        return "architecture"
    if any(w in task_lower for w in ["test", "coverage", "spec", "vitest", "jest"]):
        return "testing"
    if any(w in task_lower for w in ["performance", "slow", "bundle", "optimize", "speed"]):
        return "performance"
    if any(w in task_lower for w in ["mobile", "responsive", "screen", "breakpoint"]):
        return "mobile"
    if any(w in task_lower for w in ["seo", "meta", "og:", "structured data"]):
        return "strategy"
    return "code"


def fallback_agents(task: str, domain: str, agents: list[str]) -> dict:
    """Contextual simulation when API unavailable."""
    words = [w for w in task.lower().split() if len(w) > 3 and w not in {"this","that","with","from","into","have","been","will"}]
    target = words[1] if len(words) > 1 else words[0] if words else domain

    templates: dict[str, dict[str, str]] = {
        "bug":          {"DEX": f"Isolate {target} failure with console.log + error boundary", "QUINN": f"Write regression test for {target} before patching", "ARIA": f"Separate {target} state from render logic"},
        "feature":      {"DEX": f"Implement {target} as custom hook + typed component", "NOVA": f"Define acceptance criteria: happy path + 2 edge cases for {target}", "ARIA": f"Design {target} with clear interface contracts"},
        "deploy":       {"FELIX": f"Deploy {target} with health checks + rollback plan", "QUINN": f"Run smoke tests on {target} critical paths first"},
        "architecture": {"ARIA": f"Apply bounded context pattern to isolate {target}", "DEX": f"Implement {target} with dependency injection for testability"},
        "testing":      {"QUINN": f"Start with {target} integration test, add units after", "DEX": f"Mock external deps in {target} tests, use real data fixtures"},
        "performance":  {"DEX": f"Profile {target} with React DevTools, add React.memo if needed", "FELIX": f"Analyse {target} bundle with vite-bundle-visualizer"},
        "mobile":       {"UMA": f"Fix {target} touch targets to min 44px, test at 375px", "DEX": f"Add {target} CSS breakpoints mobile-first"},
    }

    domain_t = templates.get(domain, templates["bug"])
    contributions = []
    for agent in agents:
        insight = domain_t.get(agent, f"Review {target} for {domain} improvements")
        contributions.append({
            "agent":      agent,
            "approach":   insight,
            "risk":       f"Validate {target} changes don't break existing functionality",
            "insight":    insight,
            "confidence": 0.75,
            "mode":       "simulation",
        })

    synthesis = f"All agents agree: address {target} systematically. Start with {agents[0] if agents else 'DEX'}'s approach, validate with QUINN before deploying."
    return {
        "task":          task,
        "domain":        domain,
        "contributions": contributions,
        "synthesis":     synthesis,
        "consensus":     f"Fix {target} with proper testing",
        "confidence":    0.75,
        "quality":       0.70,
        "loops":         1,
        "mode":          "fallback_simulation",
        "api_used":      False,
    }


async def run_with_api(task: str, domain: str, agents: list[str]) -> dict:
    """Run real parallel agents via Anthropic API."""
    try:
        contributions = await run_parallel_agents(task, agents, domain)
        conf_vals = [c.confidence for c in contributions if hasattr(c, "confidence")]
        avg_conf = sum(conf_vals) / len(conf_vals) if conf_vals else 0.75

        # ORION synthesis
        orion_contributions = [c for c in contributions if hasattr(c, "agent") and c.agent == "ORION"]
        synthesis = orion_contributions[0].signal if orion_contributions else f"Agents converged on {domain} approach for: {task}"

        return {
            "task":          task,
            "domain":        domain,
            "contributions": [
                {
                    "agent":      c.agent,
                    "insight":    c.signal,
                    "confidence": c.confidence,
                    "flags":      c.flags if hasattr(c, "flags") else [],
                    "mode":       c.mode if hasattr(c, "mode") else "api",
                }
                for c in contributions if hasattr(c, "agent") and c.agent != "ORION"
            ],
            "synthesis":  synthesis,
            "confidence": avg_conf,
            "quality":    avg_conf * 0.9,
            "loops":      3,
            "mode":       "parallel_api",
            "api_used":   True,
        }
    except Exception as e:
        return {"error": str(e), "fallback": True}


def main() -> None:
    parser = argparse.ArgumentParser(description="AILEX v5 CLI Bridge")
    parser.add_argument("task", help="Task description")
    parser.add_argument("--agents", nargs="+", default=["DEX", "QUINN", "ARIA"], help="Agents to activate")
    parser.add_argument("--domain", default=None, help="Force domain (bug/feature/deploy/...)")
    parser.add_argument("--project", default=".", help="Project root path")
    parser.add_argument("--no-save", action="store_true", help="Don't save to session memory")
    args = parser.parse_args()

    task   = args.task
    domain = args.domain or detect_domain(task)
    agents = args.agents

    # Try real API first, fallback to simulation
    has_api_key = bool(os.environ.get("ANTHROPIC_API_KEY"))

    if has_api_key and _HAS_AGENTS:
        result = asyncio.run(run_with_api(task, domain, agents))
        if result.get("fallback"):
            result = fallback_agents(task, domain, agents)
    else:
        result = fallback_agents(task, domain, agents)

    # Save to session memory
    if not args.no_save:
        memory = load_memory()
        save_memory(memory, task, domain, result)

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
