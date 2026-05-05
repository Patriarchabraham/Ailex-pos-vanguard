# AILEX-MYTHOS — Configuration

**File:** `ailex_mythos_v5/config.py`

---

## MythosCognitiveConfig

All pipeline behaviour is controlled by this dataclass:

```python
@dataclass
class MythosCognitiveConfig:
    max_loop_iters:          int   = 16      # Hard cap on loop iterations
    act_threshold:           float = 0.99   # ACT halt: stop when confidence >= this
    n_experts_per_tok:       int   = 3       # Base number of routed agents per loop
    lora_rank:               int   = 16      # LoRADepthAdapter rank
    injection_decay_rate:    float = 3.0    # Injection weight decay: exp(-rate × confidence)
    backtrack_on_regression: bool  = True   # Re-enter exploration if quality drops
    min_loops:               int   = 1       # Minimum loops (overridden by session memory)
    extreme_ambiguity_exit:  float = 0.95   # Early exit if ambiguity >= this (vague domain)
    token_budget:            int   = 50_000  # Soft token limit (stops adding loops)
    loop_timeout_s:          float = 60.0   # Per-loop timeout for API calls
    use_tool_use:            bool  = True   # v5: structured JSON output from agents
    output_format:           str   = "full" # Default output format
    domain_curves:           dict  = ...    # Per-domain sigmoid midpoint/steepness
    domain_validation:       dict  = ...    # Per-domain validation pass names
```

### domain_curves

Controls sigmoid halting probability per domain: `(midpoint, steepness)`.
Lower midpoint = halts earlier. Higher steepness = sharper transition.

| Domain | Midpoint | Steepness | Effect |
|--------|----------|-----------|--------|
| bug | 2.5 | 1.5 | Halts very fast |
| documentation | 2.0 | 2.0 | Halts fastest |
| code | 3.5 | 1.2 | Fast |
| deploy | 3.0 | 1.4 | Fast |
| feature | 5.0 | 1.0 | Medium |
| architecture | 7.0 | 0.8 | Slow |
| strategy | 6.0 | 0.9 | Slow |
| vague | 9.0 | 0.6 | Very slow |

Calibrated automatically from session memory (10% nudge toward observed avg_loops after ≥3 calls).

### domain_validation

Validation checks shown in CODA output per domain:

| Domain | Validation passes |
|--------|------------------|
| code | typescript, integration, style, semantic |
| bug | typescript, regression, semantic |
| architecture | integration, semantic, scalability, security |
| deploy | integration, security, rollback |
| data | integration, semantic, migration_safety |
| security | security, semantic, integration |

---

## AGENT_MODEL_TIER

Maps each agent to its Claude model:

```python
AGENT_MODEL_TIER: dict[str, str] = {
    "DEX":   "claude-opus-4-7",
    "ARIA":  "claude-opus-4-7",
    "ORION": "claude-sonnet-4-6",
    "NOVA":  "claude-sonnet-4-6",
    "DARA":  "claude-sonnet-4-6",
    "FELIX": "claude-sonnet-4-6",
    "QUINN": "claude-haiku-4-5-20251001",
    "UMA":   "claude-haiku-4-5-20251001",
    "KAI":   "claude-haiku-4-5-20251001",
    "RIVER": "claude-haiku-4-5-20251001",
    "ZARA":  "claude-haiku-4-5-20251001",
}
```

---

## USE_THINKING_DOMAINS

Domains where extended thinking is enabled for agents:
```python
USE_THINKING_DOMAINS = frozenset({
    "architecture", "security", "strategy", "data", "vague", "feature",
})
```
When active + mode is `exploration` or `refinement`, agents use `thinking: {type: "enabled", budget_tokens: N}` and `temperature: 1`.

---

## THINKING_BUDGET

Token budget for extended thinking per domain:

| Domain | Budget |
|--------|--------|
| architecture | 15,000 |
| security | 12,000 |
| strategy | 10,000 |
| vague | 8,000 |
| data | 8,000 |
| feature | 6,000 |
| performance | 6,000 |
| code | 4,000 |
| bug | 3,000 |

---

## Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `VERSION` | `"5.0.0"` | Current version |
| `MEMORY_DB` | `~/.aiox-core/session_memory_v5.db` | SQLite database path |
| `MEMORY_JSON` | `~/.aiox-core/session_memory.json` | Legacy JSON (migration source) |

---

## Customising Config

```python
from ailex_mythos_v5 import AILEXMythosPipeline, MythosCognitiveConfig

cfg = MythosCognitiveConfig(
    max_loop_iters=8,         # Cap at 8 loops
    act_threshold=0.95,       # Halt earlier
    token_budget=20_000,      # Tighter budget
    use_tool_use=False,       # Disable tool_use (fallback to text)
    loop_timeout_s=30.0,      # Faster timeout
)
pipeline = AILEXMythosPipeline(cfg=cfg)
```
