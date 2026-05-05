#!/usr/bin/env python3
"""
AILEX v6.0 — Ultra Premium Luxury CLI
========================================

Main CLI interface for AILEX v6.0 with rich output,
progress tracking, and tiered agent orchestration.
"""

import sys
import argparse
from typing import Optional, List, Dict, Any
from pathlib import Path

# Import AILEX v6 modules
try:
    from . import __version__
    from .types import AgentTier, Domain, IntentType, get_agents_for_domain, AGENT_REGISTRY
    from .config import AilexConfig, DEFAULT_CONFIG
    from .prelude import PreludeDecoder, enrich_prompt
    from .pipeline import AilexPipeline, run_pipeline
    from .vision import GenerationGuard, ContentGuard, UltraMotionSystem
    from .research import activate_research, inject_context
    from .design import get_component, generate_css_variables
    from .copy import generate_headline, generate_cta, ToneType
except ImportError as e:
    # Allow running directly
    __version__ = "6.0.0"
    print(f"Note: Some modules may not be fully installed: {e}")

    # Define minimal fallbacks
    class ToneType:
        LUXURY = "luxury"
        PROFESSIONAL = "professional"
        FRIENDLY = "friendly"
        BOLD = "bold"
        MINIMAL = "minimal"

    AGENT_REGISTRY = {}


# =============================================================================
# RICH CLI OUTPUT (Fallback if rich not available)
# =============================================================================

class RichCLI:
    """Simple CLI output formatter."""

    def __init__(self):
        self.use_colors = True

    def print_header(self, text: str) -> None:
        """Print formatted header."""
        border = "=" * 60
        print(f"\n{border}")
        print(f"  {text}")
        print(f"{border}\n")

    def print_success(self, text: str) -> None:
        """Print success message."""
        print(f"✓ {text}")

    def print_error(self, text: str) -> None:
        """Print error message."""
        print(f"✗ {text}")

    def print_info(self, text: str) -> None:
        """Print info message."""
        print(f"ℹ {text}")

    def print_agent(self, agent: str, confidence: float) -> None:
        """Print agent result."""
        bar = "█" * int(confidence * 20)
        print(f"  {agent:<12} [{bar:<20}] {confidence:.2f}")

    def print_divider(self) -> None:
        """Print divider."""
        print("-" * 60)


cli = RichCLI()


# =============================================================================
# AILEX v6.0 MAIN COMMANDS
# =============================================================================

def cmd_analyze(args: argparse.Namespace) -> int:
    """Analyze a request and show decoded intent."""
    cli.print_header("AILEX v6.0 — Intent Analysis")

    # Decode intent
    decoder = PreludeDecoder()
    result = decoder.decode(args.text)

    cli.print_info(f"Intent: {result.intent.value}")
    cli.print_info(f"Domain: {result.domain.value}")
    cli.print_info(f"Confidence: {result.confidence:.2f}")
    cli.print_info(f"Language: {result.language}")

    if result.signals:
        cli.print_info(f"Signals: {', '.join(result.signals)}")

    if result.luxury_mode:
        cli.print_success("Luxury mode activated")

    # Suggest agents
    agents = get_agents_for_domain(result.domain)
    cli.print_info(f"Suggested agents: {', '.join(agents[:3])}")

    return 0


def cmd_run(args: argparse.Namespace) -> int:
    """Run a task through the AILEX pipeline."""
    cli.print_header("AILEX v6.0 — Pipeline Execution")

    # Enrich prompt
    enriched = enrich_prompt(
        args.text,
        site_type=args.site_type or "generic",
        luxury_mode=not args.no_luxury
    )

    # Run pipeline
    result = run_pipeline(
        task=enriched,
        domain=args.domain or "universal",
        agents=None,  # Auto-detect
        context=args.context,
    )

    # Show results
    if result.success:
        cli.print_success(f"Completed in {result.execution_time:.2f}s")
        cli.print_info(f"Agents: {result.metadata.get('agents', [])}")

        if result.synthesis:
            cli.print_divider()
            print(result.synthesis)

        if result.cache_hit:
            cli.print_info("Result from cache")
    else:
        cli.print_error(f"Failed: {result.metadata.get('error', 'Unknown error')}")

    return 0 if result.success else 1


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate and fix HTML with GenerationGuard."""
    cli.print_header("AILEX v6.0 — HTML Validation")

    # Read HTML file
    html_path = Path(args.file).expanduser()
    if not html_path.exists():
        cli.print_error(f"File not found: {args.file}")
        return 1

    with open(html_path, "r") as f:
        html = f.read()

    # Validate and fix
    guard = GenerationGuard()
    fixed_html, report = guard.validate_and_fix(html, verify_images=args.verify_images)

    # Show results
    if report["fixes_applied"]:
        cli.print_info("Fixes applied:")
        for fix in report["fixes_applied"]:
            print(f"  • {fix}")
    else:
        cli.print_success("No issues found")

    if report["issues_remaining"]:
        cli.print_info("Issues remaining:")
        for issue in report["issues_remaining"]:
            print(f"  • {issue}")

    # Save if requested
    if args.output:
        output_path = Path(args.output).expanduser()
        with open(output_path, "w") as f:
            f.write(fixed_html)
        cli.print_success(f"Saved to: {args.output}")

    return 0 if report["deployable"] else 1


def cmd_research(args: argparse.Namespace) -> int:
    """Query the research knowledge base."""
    cli.print_header("AILEX v6.0 — Research Query")

    # Activate research
    engine = activate_research(verbose=args.verbose)

    # Query knowledge base
    entries = engine.kb.query(
        domain=args.domain,
        query=args.query,
        limit=args.limit,
    )

    if entries:
        cli.print_success(f"Found {len(entries)} entries")

        for i, entry in enumerate(entries, 1):
            cli.print_divider()
            print(f"{i}. {entry.title}")
            print(f"   Source: {entry.source}")
            print(f"   Relevance: {entry.relevance_score:.2f}")
            print(f"   {entry.summary[:200]}...")
    else:
        cli.print_info("No entries found. Try updating the knowledge base.")

    return 0


def cmd_update(args: argparse.Namespace) -> int:
    """Update research knowledge base."""
    cli.print_header("AILEX v6.0 — Knowledge Update")

    engine = activate_research()

    if args.domain:
        cli.print_info(f"Updating domain: {args.domain}")
        count = engine.update_domain(args.domain)
        cli.print_success(f"Added {count} new entries")
    else:
        cli.print_info("Updating all domains...")
        results = engine.update_all()
        for domain, count in results.items():
            cli.print_info(f"  {domain}: {count} entries")

    return 0


def cmd_component(args: argparse.Namespace) -> int:
    """Show design component specification."""
    cli.print_header("AILEX v6.0 — Design Components")

    if args.list:
        # List all components
        from .design import list_components
        components = list_components(category=args.category)

        for comp in components:
            print(f"\n{comp.name} ({comp.category})")
            print(f"  {comp.description}")
    else:
        # Show specific component
        comp = get_component(args.name)
        if comp:
            print(f"\n{comp.name}")
            print(f"Category: {comp.category}")
            print(f"\n{comp.description}")
            print(f"\nHTML Structure:")
            print(f"  {comp.html_structure}")
            print(f"\nInteractions:")
            for interaction in comp.interactions:
                print(f"  • {interaction}")
            print(f"\nAccessibility:")
            for feature in comp.accessibility:
                print(f"  • {feature}")
        else:
            cli.print_error(f"Component not found: {args.name}")
            return 1

    return 0


def cmd_copy(args: argparse.Namespace) -> int:
    """Generate copy with tone adaptation."""
    cli.print_header("AILEX v6.0 — Copy Generator")

    tone = ToneType(args.tone) if args.tone else ToneType.LUXURY

    if args.headline:
        headline, score = generate_headline(args.topic, tone)
        cli.print_success(f"Headline (score: {score:.2f}):")
        print(f"\n{headline}\n")

    if args.cta:
        cta = generate_cta(args.action or "Get Started", tone)
        cli.print_success("CTA:")
        print(f"\n{cta}\n")

    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """Show AILEX system status."""
    cli.print_header("AILEX v6.0 — System Status")

    # Version info
    cli.print_info(f"Version: {__version__}")
    cli.print_info(f"Python: {sys.version.split()[0]}")

    # Configuration
    config = DEFAULT_CONFIG
    cli.print_info(f"Environment: {config.environment}")
    cli.print_info(f"Default model: {config.default_model}")
    cli.print_info(f"Ultra mode: {config.ultra_mode}")
    cli.print_info(f"Luxury aesthetics: {config.luxury_aesthetics}")
    cli.print_info(f"Zero-bug guarantee: {config.zero_bug_guarantee}")

    # Agent count
    cli.print_info(f"Registered agents: {len(AGENT_REGISTRY)}")

    # Research stats
    engine = activate_research()
    stats = engine.kb.get_stats()
    cli.print_info(f"Knowledge base entries: {stats.get('total_entries', 0)}")

    return 0


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main() -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="ailex",
        description="AILEX v6.0 — Ultra Premium Luxury AI System"
    )
    parser.add_argument("--version", action="version", version=f"AILEX {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze intent and domain")
    analyze_parser.add_argument("text", help="Text to analyze")
    analyze_parser.set_defaults(func=cmd_analyze)

    # Run command
    run_parser = subparsers.add_parser("run", help="Run task through pipeline")
    run_parser.add_argument("text", help="Task description")
    run_parser.add_argument("--domain", help="Task domain")
    run_parser.add_argument("--site-type", help="Site type for context")
    run_parser.add_argument("--no-luxury", action="store_true", help="Disable luxury mode")
    run_parser.add_argument("--context", help="Additional context")
    run_parser.set_defaults(func=cmd_run)

    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate HTML")
    validate_parser.add_argument("file", help="HTML file to validate")
    validate_parser.add_argument("--output", "-o", help="Output file")
    validate_parser.add_argument("--verify-images", action="store_true", help="Verify image URLs")
    validate_parser.set_defaults(func=cmd_validate)

    # Research command
    research_parser = subparsers.add_parser("research", help="Query research KB")
    research_parser.add_argument("--domain", required=True, help="Knowledge domain")
    research_parser.add_argument("--query", help="Search query")
    research_parser.add_argument("--limit", type=int, default=10, help="Max results")
    research_parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    research_parser.set_defaults(func=cmd_research)

    # Update command
    update_parser = subparsers.add_parser("update", help="Update research KB")
    update_parser.add_argument("--domain", help="Specific domain to update")
    update_parser.set_defaults(func=cmd_update)

    # Component command
    component_parser = subparsers.add_parser("component", help="Design components")
    component_parser.add_argument("--name", help="Component name")
    component_parser.add_argument("--list", action="store_true", help="List all components")
    component_parser.add_argument("--category", help="Filter by category")
    component_parser.set_defaults(func=cmd_component)

    # Copy command
    copy_parser = subparsers.add_parser("copy", help="Generate copy")
    copy_parser.add_argument("topic", help="Topic to write about")
    copy_parser.add_argument("--headline", action="store_true", help="Generate headline")
    copy_parser.add_argument("--cta", action="store_true", help="Generate CTA")
    copy_parser.add_argument("--action", help="Action for CTA")
    copy_parser.add_argument("--tone", choices=[t.value for t in ToneType], help="Tone of voice")
    copy_parser.set_defaults(func=cmd_copy)

    # Status command
    status_parser = subparsers.add_parser("status", help="Show system status")
    status_parser.set_defaults(func=cmd_status)

    # Parse and execute
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
