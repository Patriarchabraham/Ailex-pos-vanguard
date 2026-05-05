"""
AILEX-MYTHOS v5 — cli.py
Rich CLI entry point with spinner + streaming support.
"""
from __future__ import annotations

import os
import sys
from typing import Optional

try:
    from rich.console    import Console
    from rich.panel      import Panel
    from rich.progress   import Progress, SpinnerColumn, TextColumn, BarColumn
    from rich.text       import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

from .config   import VERSION
from .pipeline import AILEXMythosPipeline


def _load_env() -> None:
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip())


def main(
    request:    Optional[str] = None,
    force_demo: bool = False,
    fmt:        str  = "full",
    test_mode:  bool = False,
) -> int:
    _load_env()

    if test_mode:
        import unittest
        from . import tests as _tests
        suite  = unittest.TestLoader().loadTestsFromModule(_tests)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return 0 if result.wasSuccessful() else 1

    pipeline = AILEXMythosPipeline(demo=force_demo)
    mode_label = "REAL API" if pipeline.real_api else "DEMO MODE"

    if RICH_AVAILABLE:
        console = Console()
        console.rule(f"[bold]AILEX-MYTHOS v{VERSION}[/bold]  [{mode_label}]")
        if not pipeline.real_api and not force_demo:
            console.print("[dim]Tip: set ANTHROPIC_API_KEY to enable real agent calls[/dim]")
    else:
        print(f"\n{'═'*72}")
        print(f"AILEX-MYTHOS v{VERSION}  —  {mode_label}")
        if not pipeline.real_api and not force_demo:
            print("  Tip: set ANTHROPIC_API_KEY to enable real agent calls")
        print(f"{'═'*72}")

    cases = request or [
        "fix broken login",
        "add OAuth login flow to the app",
        "redesign auth for HIPAA compliance",
        "make it better",
        "deploy to production please",
    ]

    if isinstance(cases, str):
        cases = [(cases, fmt)]
    else:
        cases = [(r, "full") for r in cases[:3]] + [(r, "concise") for r in cases[3:]]

    for req, output_fmt in cases:
        if RICH_AVAILABLE:
            console = Console()
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
                transient=True,
            ) as progress:
                task_id = progress.add_task(f"Running AILEX: {req[:50]}...", total=None)
                p, h, coda = pipeline.process(req, output_format=output_fmt)

            output = pipeline.report(p, h, coda, fmt=output_fmt)
            tier_info = _build_tier_summary(coda)
            console.print(Panel(
                output + (f"\n\n[dim]{tier_info}[/dim]" if tier_info else ""),
                title=f"[bold]{coda.domain.upper()}[/bold] | T={coda.loops_run} | ACT={coda.final_confidence:.1%}",
                border_style="cyan" if coda.real_api else "dim",
            ))
        else:
            p, h, coda = pipeline.process(req, output_format=output_fmt)
            print(f"\n{'═'*72}")
            print(pipeline.report(p, h, coda, fmt=output_fmt))

    if RICH_AVAILABLE:
        console = Console()
        console.rule("SESSION MEMORY")
        console.print(pipeline.memory.summary())
    else:
        print(f"\n{'═'*72}")
        print("SESSION MEMORY")
        print(pipeline.memory.summary())

    return 0


def _build_tier_summary(coda) -> str:
    from .config import AGENT_MODEL_TIER
    activated = set(coda.agents_activated)
    opus    = [a for a in activated if AGENT_MODEL_TIER.get(a,"").startswith("claude-opus")]
    sonnet  = [a for a in activated if "sonnet" in AGENT_MODEL_TIER.get(a,"")]
    haiku   = [a for a in activated if "haiku"  in AGENT_MODEL_TIER.get(a,"")]
    parts = []
    if opus:   parts.append(f"Opus({len(opus)}): {','.join(opus)}")
    if sonnet: parts.append(f"Sonnet({len(sonnet)}): {','.join(sonnet)}")
    if haiku:  parts.append(f"Haiku({len(haiku)}): {','.join(haiku)}")
    return " | ".join(parts)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=f"AILEX-MYTHOS v{VERSION}")
    parser.add_argument("request", nargs="?", help="Request to process")
    parser.add_argument("--demo",   action="store_true", help="Force demo mode")
    parser.add_argument("--test",   action="store_true", help="Run unit tests")
    parser.add_argument("--format", default="full",
                        choices=["full","concise","json","trace_only"])
    args = parser.parse_args()
    sys.exit(main(
        request=args.request, force_demo=args.demo,
        fmt=args.format, test_mode=args.test,
    ))
