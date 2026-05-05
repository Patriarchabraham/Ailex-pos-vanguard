"""
AILEX v10 CLI — Unified entry point.
RDT Engine (LAYER_0) + parallel agents + model routing + learning loop + real-time context.

Usage:
  python run.py "task description"
  python run.py "task" --agents DEX QUINN ARIA FELIX
  python run.py "task" --domain feature --context --rdt
  python run.py --stats
  python run.py --learn "what I discovered today"
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time

# Add parent to path
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from ailex_core  import (run_parallel_sync, synthesise, get_domain_stats,
                          get_vercel_context, get_github_context, MODEL_ROUTING,
                          save_learning)
from ailex_learn import (run_learning_loop, get_past_learnings, get_weak_domains)
try:
    from ailex_rdt import rdt_run, format_rdt
    _HAS_RDT = True
except Exception:
    _HAS_RDT = False

DOMAIN_KEYWORDS = {
    "bug":          ["fix","bug","broken","error","crash","fail","issue"],
    "feature":      ["add","create","new","implement","build","feature"],
    "deploy":       ["deploy","vercel","production","release","push","ship"],
    "architecture": ["architect","design","pattern","structure","refactor","rewrite"],
    "testing":      ["test","coverage","spec","vitest","jest","unittest"],
    "performance":  ["performance","slow","bundle","optimize","speed","cache"],
    "mobile":       ["mobile","responsive","screen","breakpoint","375","touch"],
    "security":     ["security","auth","xss","csrf","injection","vulnerability"],
    "documentation":["docs","readme","comment","document","explain"],
}

def detect_domain(task: str) -> str:
    t = task.lower()
    for domain, kws in DOMAIN_KEYWORDS.items():
        if any(k in t for k in kws):
            return domain
    return "code"


def route_agents(domain: str, requested: list[str]) -> list[str]:
    """Select optimal agents for each domain."""
    domain_agents = {
        "bug":          ["DEX", "QUINN", "ARIA"],
        "feature":      ["DEX", "QUINN", "ARIA", "NOVA", "UMA"],
        "deploy":       ["FELIX", "QUINN", "DEX"],
        "architecture": ["ARIA", "DEX", "QUINN", "NOVA"],
        "testing":      ["QUINN", "DEX", "ARIA"],
        "performance":  ["DEX", "FELIX", "ARIA"],
        "mobile":       ["UMA", "DEX", "QUINN"],
        "security":     ["ARIA", "DEX", "QUINN", "FELIX"],
        "documentation":["DEX", "ZARA"],
    }
    if requested and requested != ["DEX", "QUINN", "ARIA"]:  # user specified
        return requested
    return domain_agents.get(domain, ["DEX", "QUINN", "ARIA"])


def print_result(result: dict, verbose: bool = False) -> None:
    print(json.dumps(result, indent=2, ensure_ascii=False))


def run_task(task: str, domain: str | None, agents: list[str],
             with_context: bool, no_save: bool, verbose: bool,
             use_rdt: bool = False) -> dict:

    domain   = domain or detect_domain(task)
    agents   = route_agents(domain, agents)
    context  = ""

    # Real-time context injection
    if with_context:
        vc = get_vercel_context()
        gc = get_github_context()
        if vc: context += vc + "\n"
        if gc: context += gc + "\n"

    # Past learnings for this domain
    past = get_past_learnings(domain, limit=3)
    if past:
        context += "PAST LEARNINGS:\n" + "\n".join(f"- {l}" for l in past) + "\n"

    t0 = time.time()

    # LAYER_0: RDT engine (if requested or complex domain)
    rdt_result: dict = {}
    complex_domains = {"architecture", "feature", "science", "philosophy", "universal", "strategy"}
    if (use_rdt or domain in complex_domains) and _HAS_RDT:
        rdt   = rdt_run(task, domain)
        rdt_result = format_rdt(rdt, verbose=verbose)
        # Inject RDT synthesis as context for parallel agents
        context += f"\nRDT PRECOMPUTED (depth={rdt.loops_run}, conf={rdt.confidence:.2f}):\n{rdt.synthesis}\n"

    contributions = run_parallel_sync(task, domain, agents, context)
    synthesis     = synthesise(task, domain, contributions)
    elapsed       = round(time.time() - t0, 2)

    # Learning loop
    learn_result: dict = {}
    if not no_save:
        learn_result = run_learning_loop(task, domain, contributions, synthesis)

    routing = {a: MODEL_ROUTING.get(a, "?").split("-")[1] for a in agents}

    result = {
        "task":          task,
        "domain":        domain,
        "agents_used":   agents,
        "model_routing": routing,
        "elapsed_sec":   elapsed,
        "contributions": contributions,
        "synthesis":     synthesis.get("synthesis", ""),
        "consensus":     synthesis.get("consensus", ""),
        "open_question": synthesis.get("question", ""),
        "confidence":    synthesis.get("confidence", 0.0),
        "quality":       learn_result.get("quality", 0.0),
        "learning":      learn_result.get("learning"),
        "api_used":      any(c.get("api_used") for c in contributions),
        "rdt":           rdt_result or None,
    }
    return result


def run_stats() -> None:
    stats  = get_domain_stats()
    weak   = get_weak_domains()
    past   = get_past_learnings(limit=5)
    output = {
        "domain_stats":   stats,
        "weakest_domains": [{"domain": d, "avg_confidence": round(c,3)} for d,c in weak],
        "top_learnings":  past,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="AILEX v10 — RDT + Parallel Neural CLI")
    parser.add_argument("task",      nargs="?", default=None, help="Task description")
    parser.add_argument("--agents",  nargs="+", default=["DEX","QUINN","ARIA"], help="Agents to activate")
    parser.add_argument("--domain",  default=None, help="Force domain")
    parser.add_argument("--context", action="store_true", help="Inject real-time Vercel + GitHub context")
    parser.add_argument("--no-save", action="store_true", help="Don't save to memory")
    parser.add_argument("--rdt",     action="store_true", help="Force LAYER_0 RDT engine")
    parser.add_argument("--stats",   action="store_true", help="Show session statistics")
    parser.add_argument("--learn",   type=str, default=None, help="Manually save a learning")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    if args.stats:
        run_stats()
        return

    if args.learn:
        save_learning("manual", args.learn, 0.90)
        print(json.dumps({"saved": True, "insight": args.learn}))
        return

    if not args.task:
        parser.print_help()
        sys.exit(1)

    result = run_task(
        task=args.task,
        domain=args.domain,
        agents=args.agents,
        with_context=args.context,
        no_save=args.no_save,
        verbose=args.verbose,
        use_rdt=args.rdt,
    )
    print_result(result, args.verbose)


if __name__ == "__main__":
    main()
