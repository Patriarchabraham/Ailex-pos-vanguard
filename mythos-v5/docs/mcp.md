# AILEX-MYTHOS — MCP Server Integration

**File:** `ailex_mythos_v5/server.py`

---

## Overview

AILEX-MYTHOS exposes a [Model Context Protocol](https://modelcontextprotocol.io) server, allowing Claude Code and other MCP clients to invoke the full pipeline as tools.

---

## Starting the Server

```bash
python -m ailex_mythos_v5.server
```

Or directly:
```bash
python ailex_mythos_v5/server.py
```

---

## Available Tools

### `process`
Run the full AILEX cognitive pipeline on a request.

```python
process(
    request: str,          # The engineering request
    domain: str | None,    # Override domain (optional)
    format: str = "full",  # "full" | "concise" | "json" | "trace_only"
) -> str
```

**Example:**
```
process("fix broken login") 
→ Full pipeline report with agent analysis, ORION synthesis, risks
```

### `memory_summary`
Get session memory statistics across all domains.

```python
memory_summary() -> str
```

**Example output:**
```
Session v5.0.0: 80 calls
  bug          | n=19 | avg_T=4.0 | conf=0.996 | quality=0.695
  deploy       | n=15 | avg_T=4.8 | conf=0.997 | quality=0.636
```

### `domain_stats`
Get detailed stats for a specific domain.

```python
domain_stats(domain: str) -> str
```

**Example:**
```
domain_stats("architecture")
→ calls=4  avg_T=8.2  conf=0.995  quality=0.625
  Recent: [8T c=0.99 q=0.62] redesign auth for HIPAA compliance
```

### `list_agents`
List all agents with their model tier assignments.

```python
list_agents() -> str
```

**Output:**
```
AILEX-MYTHOS v5 Agents:
  opus  : DEX, ARIA
  sonnet: ORION, NOVA, DARA, FELIX
  haiku : QUINN, UMA, KAI, RIVER, ZARA
```

---

## Claude Code Configuration

Add to your Claude Code MCP settings:

```json
{
  "mcpServers": {
    "ailex-mythos": {
      "command": "python",
      "args": ["-m", "ailex_mythos_v5.server"],
      "cwd": "/path/to/ailex-mythos-v5",
      "env": {
        "ANTHROPIC_API_KEY": "sk-ant-..."
      }
    }
  }
}
```

---

## Requirements

```bash
pip install mcp>=1.9.0
```
