#!/usr/bin/env python3
"""
AILEX Prime CLI v12 — Unified entry point for all AILEX systems.

Usage:
    ailex ask "fix the player bug"
    ailex ask "design a luxury dashboard" --domain design --loops 5
    ailex image "a fox in the woods" --out fox.png
    ailex gpt "explain quantum computing" --model gpt-5.2
    ailex status
    ailex search "authentication"
    ailex evolve
    ailex new web --name "my-luxury-app"
    ailex new mobile --name "my-app"
    ailex health
    ailex agents
    ailex bridge
"""
from __future__ import annotations

import argparse
import os
import sys
import json
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def cmd_ask(args):
    """Process a task through the v12 pipeline."""
    from ailex_v12 import ailex_v12_sync
    result = ailex_v12_sync(
        task=args.task,
        domain=args.domain,
        max_loops=args.loops,
        verbose=args.verbose,
    )
    print(result.summary())

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))


def cmd_status(args):
    """Show system status."""
    from ailex_v12 import print_status
    print_status()


def cmd_search(args):
    """Search session memory."""
    from ailex_v12 import load_session_memory
    mem = load_session_memory()
    query = args.query.lower()
    matches = [
        r for r in mem.get("records", [])
        if query in r.get("request", "").lower() or query in r.get("domain", "")
    ]
    print(f"\nFound {len(matches)} matches for '{args.query}':\n")
    for m in matches[:20]:
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(m.get("timestamp", 0)))
        print(f"  [{m.get('domain', '?'):12s}] {m.get('request', '')[:50]:50s} q={m.get('quality', 0):.3f}  ({ts})")
    if not matches:
        print("  No matches found.")


def cmd_evolve(args):
    """Show agent evolution stats."""
    from ailex_v12 import _load_evolution
    evo = _load_evolution()
    if not evo:
        print("\nNo agent evolution data yet. Run some tasks first.")
        return
    print(f"\n{'Agent':12s} {'Success':>8s} {'Failures':>9s} {'Rate':>6s} {'Additions':>10s}")
    print("-" * 50)
    for agent, data in sorted(evo.items()):
        s = data.get("success_count", 0)
        f = data.get("failure_count", 0)
        total = s + f
        rate = f"{s/total:.0%}" if total > 0 else "N/A"
        adds = len(data.get("prompt_additions", []))
        print(f"{agent:12s} {s:8d} {f:9d} {rate:>6s} {adds:10d}")


def cmd_agents(args):
    """List all available agents."""
    from ailex_core import MODEL_ROUTING, AGENT_PROMPTS
    print(f"\n{'Agent':12s} {'Model':35s} {'Role'}")
    print("-" * 90)
    for agent, model in sorted(MODEL_ROUTING.items()):
        prompt = AGENT_PROMPTS.get(agent, "")
        role = prompt[:50].split(".")[0].replace("You are ", "") if prompt else "?"
        print(f"{agent:12s} {model:35s} {role}")


def cmd_health(args):
    """Check all subsystems."""
    from ailex_v12 import HAS_RDT, HAS_V11_MEMORY, HAS_V11_DOMAIN, HAS_V11_CONFIDENCE, HAS_V11_LEARNING
    from ailex_core import API_KEY

    checks = {
        "API Key": bool(API_KEY),
        "RDT Engine": HAS_RDT,
        "v11 Memory": HAS_V11_MEMORY,
        "v11 Domain Detection": HAS_V11_DOMAIN,
        "v11 Confidence": HAS_V11_CONFIDENCE,
        "v11 Active Learning": HAS_V11_LEARNING,
    }

    # Check DBs
    dbs = ["ailex_knowledge.db", "ailex_metrics.db", "session_memory.json"]
    for db in dbs:
        path = os.path.join(ROOT, db)
        checks[f"DB: {db}"] = os.path.exists(path)

    print(f"\n{'Subsystem':30s} {'Status'}")
    print("-" * 40)
    all_ok = True
    for name, ok in checks.items():
        status = "OK" if ok else "MISSING"
        if not ok:
            all_ok = False
        print(f"{name:30s} {status}")

    print(f"\n{'Overall':30s} {'ALL SYSTEMS GO' if all_ok else 'DEGRADED MODE'}\n")


def cmd_new(args):
    """Bootstrap a new project."""
    name = args.name
    platform = args.platform

    if platform == "web":
        print(f"Bootstrapping web project: {name}")
        os.makedirs(name, exist_ok=True)

        pkg = {
            "name": name,
            "version": "1.0.0",
            "type": "module",
            "scripts": {
                "dev": "vite",
                "build": "tsc && vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "react": "^18.3.0",
                "react-dom": "^18.3.0",
                "framer-motion": "^11.0.0"
            },
            "devDependencies": {
                "@vitejs/plugin-react": "^4.0.0",
                "typescript": "^5.4.0",
                "vite": "^5.0.0",
                "tailwindcss": "^3.4.0",
                "autoprefixer": "^10.4.0",
                "postcss": "^8.4.0"
            }
        }
        with open(f"{name}/package.json", "w") as f:
            json.dump(pkg, f, indent=2)
        print(f"  Created {name}/package.json")
        print(f"  Next: cd {name} && npm install")

    elif platform == "mobile":
        print(f"Bootstrapping mobile project: {name}")
        os.makedirs(name, exist_ok=True)
        app_json = {"expo": {"name": name, "slug": name, "version": "1.0.0"}}
        with open(f"{name}/app.json", "w") as f:
            json.dump(app_json, f, indent=2)
        print(f"  Created {name}/app.json")
        print(f"  Next: cd {name} && npx expo start")


def cmd_record(args):
    """Record feedback for active learning."""
    try:
        from ailex_v12 import _learn, evolve_agent_prompt
        if not _learn:
            print("Active learning not available.")
            return
        _learn["record_simple_feedback"](
            task=args.task,
            domain=args.domain or "code",
            quality=float(args.quality or 0.5),
            confidence=float(args.confidence or 0.5),
            success=args.success,
        )
        print(f"Recorded: {'success' if args.success else 'failure'} for '{args.task[:50]}'")
    except Exception as e:
        print(f"Error recording feedback: {e}")


def cmd_image(args):
    """Generate image via ChatGPT bridge."""
    from ailex_gpt_bridge import generate_image, generate_image_cli, is_bridge_available, start_bridge

    if not is_bridge_available():
        print("Bridge not running. Attempting to start...")
        if not start_bridge():
            print("Falling back to CLI mode...")
            result = generate_image_cli(
                prompt=args.prompt,
                out_path=args.out or "",
                references=args.ref,
                quality=args.quality,
                size=args.size,
            )
        else:
            result = generate_image(
                prompt=args.prompt,
                size=args.size,
                quality=args.quality,
                out_path=args.out,
                references=args.ref,
            )
    else:
        result = generate_image(
            prompt=args.prompt,
            size=args.size,
            quality=args.quality,
            out_path=args.out,
            references=args.ref,
        )

    if result.success:
        print(f"\nImage generated in {result.latency_ms:.0f}ms ({result.size_bytes:,} bytes)")
        if result.saved_path:
            print(f"Saved: {result.saved_path}")
        if result.revised_prompt:
            print(f"Revised prompt: {result.revised_prompt}")
    else:
        print(f"\nError: {result.error}")
        print("\nSetup steps:")
        print("  1. npx @openai/codex login")
        print("  2. chatgpt-bridge serve")


def cmd_gpt(args):
    """Chat with ChatGPT."""
    from ailex_gpt_bridge import chat, chat_cli, is_bridge_available, start_bridge

    if not is_bridge_available():
        if not start_bridge():
            print("Using CLI mode...")
            result = chat_cli(
                prompt=args.prompt,
                system=args.system or "",
                model=args.model,
                attachments=args.attach,
            )
        else:
            result = chat(
                prompt=args.prompt,
                system=args.system or "",
                model=args.model,
                attachments=args.attach,
            )
    else:
        result = chat(
            prompt=args.prompt,
            system=args.system or "",
            model=args.model,
            attachments=args.attach,
        )

    if result.success:
        print(f"\n{result.text}")
        if result.model:
            print(f"\n[model: {result.model}, {result.latency_ms:.0f}ms]")
    else:
        print(f"\nError: {result.error}")


def cmd_bridge(args):
    """Show bridge status and manage."""
    from ailex_gpt_bridge import print_bridge_status, start_bridge, list_models_cli

    if args.start:
        print("Starting bridge...")
        if start_bridge():
            print("Bridge started.")
        else:
            print("Failed to start.")
        return

    if args.models:
        models = list_models_cli()
        if models:
            print("\nAvailable models:")
            for m in models:
                print(f"  {m}")
        else:
            print("Could not list models. Bridge may not be running.")
        return

    print_bridge_status()


def main():
    parser = argparse.ArgumentParser(
        description=f"AILEX v12 — Unified Neural Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", help="Available commands")

    # ask
    p = sub.add_parser("ask", help="Process a task through AILEX")
    p.add_argument("task", help="Task description")
    p.add_argument("--domain", "-d", help="Force domain (bug, feature, deploy, etc.)")
    p.add_argument("--loops", "-l", type=int, default=3, help="Max RDT loops")
    p.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    p.add_argument("--json", "-j", action="store_true", help="Output JSON")

    # status
    sub.add_parser("status", help="Show system status")

    # search
    p = sub.add_parser("search", help="Search session memory")
    p.add_argument("query", help="Search query")

    # evolve
    sub.add_parser("evolve", help="Show agent evolution stats")

    # agents
    sub.add_parser("agents", help="List all available agents")

    # health
    sub.add_parser("health", help="Check all subsystems")

    # new
    p = sub.add_parser("new", help="Bootstrap new project")
    p.add_argument("platform", choices=["web", "mobile"], help="Platform")
    p.add_argument("--name", "-n", required=True, help="Project name")

    # record
    p = sub.add_parser("record", help="Record feedback for learning")
    p.add_argument("task", help="Task that was processed")
    p.add_argument("--domain", "-d", help="Domain")
    p.add_argument("--quality", "-q", help="Quality score 0-1")
    p.add_argument("--confidence", "-c", help="Confidence score 0-1")
    p.add_argument("--success", "-s", action="store_true", default=True, help="Was successful")
    p.add_argument("--failure", "-f", action="store_false", dest="success", help="Was a failure")

    # image
    p = sub.add_parser("image", help="Generate image via ChatGPT bridge")
    p.add_argument("prompt", help="Image description")
    p.add_argument("--out", "-o", help="Output PNG path")
    p.add_argument("--size", "-s", default="1024x1024", choices=["1024x1024", "1024x1536", "1536x1024", "auto"])
    p.add_argument("--quality", "-q", default="high", choices=["low", "medium", "high", "auto"])
    p.add_argument("--ref", action="append", help="Reference image path (repeatable)")

    # gpt
    p = sub.add_parser("gpt", help="Chat with ChatGPT")
    p.add_argument("prompt", help="Message")
    p.add_argument("--system", help="System prompt")
    p.add_argument("--model", "-m", default="gpt-5.2", help="Model (gpt-5.2, gpt-5.5, etc.)")
    p.add_argument("--attach", action="append", help="Attachment path/URL (repeatable)")

    # bridge
    p = sub.add_parser("bridge", help="ChatGPT bridge status")
    p.add_argument("--start", action="store_true", help="Start bridge server")
    p.add_argument("--models", action="store_true", help="List available models")

    args = parser.parse_args()

    commands = {
        "ask": cmd_ask,
        "status": cmd_status,
        "search": cmd_search,
        "evolve": cmd_evolve,
        "agents": cmd_agents,
        "health": cmd_health,
        "new": cmd_new,
        "record": cmd_record,
        "image": cmd_image,
        "gpt": cmd_gpt,
        "bridge": cmd_bridge,
    }

    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
