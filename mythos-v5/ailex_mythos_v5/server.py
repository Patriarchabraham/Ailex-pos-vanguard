"""
AILEX-MYTHOS v5 — server.py
MCP Server: expose AILEX pipeline as MCP tools for Claude Code integration.
"""
from __future__ import annotations

from typing import Optional

try:
    from mcp.server.fastmcp import FastMCP
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False

from .pipeline import AILEXMythosPipeline

_pipeline: Optional[AILEXMythosPipeline] = None


def get_pipeline() -> AILEXMythosPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = AILEXMythosPipeline()
    return _pipeline


if MCP_AVAILABLE:
    mcp = FastMCP("ailex-mythos", version="5.0.0")

    @mcp.tool()
    async def process(
        request: str,
        domain:  Optional[str] = None,
        format:  str = "full",
    ) -> str:
        """
        Run AILEX cognitive pipeline on a software engineering request.
        Returns structured analysis from 11 specialist agents (DEX, ARIA, QUINN, etc.)
        synthesized by ORION. Domain is auto-detected or can be specified.
        """
        pipe = get_pipeline()
        p, h, coda = pipe.process(request, override_domain=domain, output_format=format)
        return pipe.report(p, h, coda, fmt=format)

    @mcp.tool()
    def memory_summary() -> str:
        """Get AILEX session memory statistics across all domains."""
        return get_pipeline().memory.summary()

    @mcp.tool()
    def domain_stats(domain: str) -> str:
        """Get detailed AILEX stats for a specific domain (bug, feature, architecture, etc.)"""
        return get_pipeline().memory.domain_detail(domain)

    @mcp.tool()
    def list_agents() -> str:
        """List all AILEX agents with their model tier assignments."""
        from .config import AGENT_MODEL_TIER
        lines = ["AILEX-MYTHOS v5 Agents:"]
        tiers = {"opus": [], "sonnet": [], "haiku": []}
        for agent, model in AGENT_MODEL_TIER.items():
            tier = "opus" if "opus" in model else "sonnet" if "sonnet" in model else "haiku"
            tiers[tier].append(agent)
        for tier, agents in tiers.items():
            lines.append(f"  {tier:7s}: {', '.join(agents)}")
        return "\n".join(lines)


def main() -> None:
    if not MCP_AVAILABLE:
        print("MCP package not installed. Run: pip install mcp")
        return
    print("Starting AILEX-MYTHOS v5 MCP Server...")
    mcp.run()


if __name__ == "__main__":
    main()
