"""AILEX-MYTHOS v6 — cli.py  Rich CLI."""
from __future__ import annotations
import os, sys, argparse
from typing import Optional

try:
    from rich.console  import Console
    from rich.panel    import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    RICH = True
except ImportError:
    RICH = False

from .config   import VERSION, AGENT_MODEL_TIER
from .pipeline import AILEXMythosPipeline


def _load_env() -> None:
    env = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if os.path.exists(env):
        with open(env) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip())


def main(request: Optional[str] = None, force_demo: bool = False,
         fmt: str = "full", test_mode: bool = False) -> int:
    _load_env()

    if test_mode:
        import unittest
        from . import tests as _tests
        suite  = unittest.TestLoader().loadTestsFromModule(_tests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    pipeline   = AILEXMythosPipeline(demo=force_demo)
    mode_label = "REAL API" if pipeline.real_api else "DEMO MODE"

    if RICH:
        console = Console()
        console.rule(f"[bold]AILEX-MYTHOS v{VERSION}[/bold]  [{mode_label}]  33 agents · 8 neural layers · CHAOS")
    else:
        print(f"\n{'═'*76}\nAILEX-MYTHOS v{VERSION} — {mode_label}\n{'═'*76}")

    cases = [(request or "fix broken login", fmt)] if request else [
        ("fix broken login",                   "full"),
        ("add OAuth login flow",               "full"),
        ("redesign auth for HIPAA compliance", "concise"),
        ("deploy to production please",        "concise"),
    ]

    for req, output_fmt in cases:
        if RICH:
            console = Console()
            with Progress(SpinnerColumn(), TextColumn("{task.description}"),
                          console=console, transient=True) as prog:
                tid = prog.add_task(f"AILEX v6: {req[:55]}...", total=None)
                p, h, coda = pipeline.process(req, output_format=output_fmt)
            output = pipeline.report(p, h, coda, fmt=output_fmt)
            tier_info = _tier_summary(coda)
            console.print(Panel(
                output + (f"\n\n[dim]{tier_info}[/dim]" if tier_info else ""),
                title=f"[bold]{coda.domain.upper()}[/bold] | T={coda.loops_run} | ACT={coda.final_confidence:.1%}"
                      + (f" | CHAOS={coda.critique.severity}" if coda.critique else ""),
                border_style="green" if coda.final_confidence > 0.95 else "cyan",
            ))
        else:
            p, h, coda = pipeline.process(req, output_format=output_fmt)
            print(f"\n{'═'*76}\n{pipeline.report(p, h, coda, fmt=output_fmt)}")

    if RICH:
        Console().rule("SESSION MEMORY")
        Console().print(pipeline.memory.summary())
    else:
        print(pipeline.memory.summary())
    return 0


def _tier_summary(coda) -> str:
    activated = set(coda.agents_activated)
    tiers = {"opus":[], "sonnet":[], "haiku":[]}
    for a in activated:
        m = AGENT_MODEL_TIER.get(a, "")
        t = "opus" if "opus" in m else "sonnet" if "sonnet" in m else "haiku"
        tiers[t].append(a)
    parts = [f"{t.capitalize()}({len(v)}): {','.join(v)}" for t, v in tiers.items() if v]
    return " | ".join(parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=f"AILEX-MYTHOS v{VERSION}")
    parser.add_argument("request", nargs="?")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--format", default="full", choices=["full","concise","json","trace_only"])
    args = parser.parse_args()
    sys.exit(main(request=args.request, force_demo=args.demo,
                  fmt=args.format, test_mode=args.test))
