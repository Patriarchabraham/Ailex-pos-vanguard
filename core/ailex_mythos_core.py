"""
AILEX-MYTHOS v5.0.0

Upgrade from v4.0.0 → v5.0.0:
  - Modular architecture: ailex_mythos_v5/ (14 modules)
  - Pydantic v1 BaseModels for all data types
  - Tiered model routing: Opus (DEX, ARIA) / Sonnet (ORION, NOVA, DARA, FELIX) / Haiku (QUINN, UMA, KAI, RIVER, ZARA)
  - Tool use: structured JSON output from agents (replaces regex CONFIDENCE parsing)
  - Streaming: ORION synthesis streamed in real time
  - SQLite session memory (migrates from JSON automatically)
  - MCP Server: expose as MCP tools for Claude Code integration
  - Rich CLI: spinner progress + tiered model summary

Usage:
  python ailex_mythos_core.py              # demo or real API mode
  python ailex_mythos_core.py "fix login"  # process a request
  python ailex_mythos_core.py --demo       # force demo mode
  python ailex_mythos_core.py --test       # run unit tests
  python -m ailex_mythos_v5.server         # start MCP server

Env:
  ANTHROPIC_API_KEY=sk-ant-...  # required for real API mode
"""
import os
import sys

# Ensure ailex_mythos_v5 is importable from the same directory
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ailex_mythos_v5 import (  # noqa: F401
    AILEXMythosPipeline,
    MythosCognitiveConfig,
    AgentContribution,
    CodaOutput,
    PreludeOutput,
    HiddenState,
    Prelude,
    SessionMemory,
    VERSION,
    AGENT_MODEL_TIER,
)

__all__ = [
    "AILEXMythosPipeline",
    "MythosCognitiveConfig",
    "AgentContribution",
    "CodaOutput",
    "PreludeOutput",
    "HiddenState",
    "Prelude",
    "SessionMemory",
    "VERSION",
    "AGENT_MODEL_TIER",
]


def _load_env() -> None:
    env_path = os.path.join(_HERE, ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip())


if __name__ == "__main__":
    _load_env()
    from ailex_mythos_v5.cli import main
    import argparse
    parser = argparse.ArgumentParser(description=f"AILEX-MYTHOS v{VERSION}")
    parser.add_argument("request", nargs="?")
    parser.add_argument("--demo",   action="store_true")
    parser.add_argument("--test",   action="store_true")
    parser.add_argument("--format", default="full",
                        choices=["full", "concise", "json", "trace_only"])
    args = parser.parse_args()
    sys.exit(main(
        request=args.request,
        force_demo=args.demo,
        fmt=args.format,
        test_mode=args.test,
    ))
