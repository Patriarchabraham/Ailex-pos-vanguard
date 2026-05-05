# AILEX-MYTHOS — Data Types

All types defined in `ailex_mythos_v5/types.py` using **Pydantic v2** `BaseModel`.

---

## AgentResponsePayload

Structured output from tool_use (v5). Replaces regex CONFIDENCE parsing.

```python
class AgentResponsePayload(BaseModel):
    analysis:       str           # Technical analysis from agent's domain perspective
    recommendation: str           # Concrete, actionable recommendation
    confidence:     float         # 0.0–1.0 (clamped by field_validator)
    flags:          list[str] = []
```

---

## AgentContribution

Output of one agent in one loop iteration.

```python
class AgentContribution(BaseModel):
    agent:      str        # "DEX", "ARIA", "ORION", etc.
    loop:       int        # Loop number (1-based)
    mode:       str        # "exploration" | "refinement" | "precision"
    domain:     str        # Detected domain
    signal:     str        # Full agent response text
    confidence: float      # 0.30–0.97 (clamped)
    flags:      list[str]  # "high_impact", "circuit_open", "tier_opus", etc.
    weight:     float      # Routing weight × conflict weight
```

---

## LoopResult

Full state snapshot of one recurrent loop.

```python
class LoopResult(BaseModel):
    loop:          int                    # Loop number
    mode:          str                    # Loop mode
    active_agents: list[str]              # All agents active (ORION + routed)
    contributions: list[AgentContribution]
    halt_prob:     float                  # HaltingUnit output
    cumulative:    float                  # Accumulated confidence (ACT)
    quality_score: float                  # LoopQualityScorer output
    conflicts:     list                   # Detected conflict pairs
    halted:        bool                   # Whether ACT threshold was met
    backtracked:   bool = False           # LoRADepthAdapter regression detection
    arbitration:   str | None             # ORION synthesis snippet
```

---

## PreludeOutput

Result of NLP intent decoding.

```python
class PreludeOutput(BaseModel):
    raw_input:         str         # Original request string
    target:            str         # Cleaned target (filler words removed)
    action:            str         # "fix" | "create" | "refactor" | "deploy" | "analyze" | "explain" | "improve" | "execute"
    domain:            str         # Primary detected domain
    secondary_domains: list[str]   # Up to 2 secondary domains (≥25% score of primary)
    confidence:        float       # Domain detection confidence
    explicit:          str         # Same as raw_input
    implicit:          list[str]   # Detected implicit signals (emotional/contextual)
    spec:              str         # Completed spec string "[ACTION / DOMAIN] ... | Also: ... | Implicit: ..."
    ambiguity:         float       # Entropy-based ambiguity score (0.0 = clear, 1.0 = maximally ambiguous)
    domain_scores:     dict        # Raw TF-IDF scores per domain
    detected_lang:     str         # "en" | "pt" | "it" | "es" | "fr"
```

### to_embedding()
Converts to a flat dict for passing to RecurrentCore:
```python
{
    "target": str, "action": str, "domain": str,
    "secondary_domains": str,  # comma-joined
    "confidence": float, "spec": str,
    "implicit_count": float, "ambiguity": float, "lang": str
}
```

---

## HiddenState

Mutable dataclass (not Pydantic — accumulates state across loops).

```python
@dataclass
class HiddenState:
    embedding:         dict    # PreludeOutput.to_embedding()
    prelude_ambiguity: float   # Cached from Prelude
    knowledge:         dict    # {agent: {signal, confidence, weight, loop}}
    confidence:        float   # ACT accumulated confidence
    remainder:         float   # ACT remainder (starts 1.0, decays)
    loop_depth:        int     # Last completed loop number
    loop_history:      list    # All LoopResult objects
    _ema_quality:      float   # Exponential moving average of loop quality
    token_budget_used: int     # Cumulative token estimate
    circuit_failures:  dict    # {agent: failure_count}
```

**Properties:**
- `avg_quality` — current EMA quality
- `quality_regressing` — True if last loop quality dropped >0.05

**Methods:**
- `rms_norm(values)` — static, normalizes confidence list
- `update(result, remainder, tokens)` — ACT update + knowledge + EMA
- `record_circuit_failure(agent)` — increment failure counter
- `is_circuit_open(agent, threshold=3)` — True if failures ≥ threshold

---

## CodaOutput

Final pipeline result.

```python
class CodaOutput(BaseModel):
    status:              str         # "validated" | "partial" | "low_confidence"
    loops_run:           int         # Total loops executed
    final_confidence:    float       # ACT accumulated confidence
    avg_quality:         float       # EMA quality at end of last loop
    agents_activated:    list[str]   # Unique agents that ran (excluding circuit_open)
    domain:              str         # Primary domain
    secondary_domains:   list[str]
    validation_passes:   list[str]   # Domain-specific validation checks
    conflicts_resolved:  list        # All conflict pairs encountered
    arbitrations:        list[str]   # ORION arbitration snippets per loop
    impact_simulated:    bool        # Always True (Digital Twin ran)
    digital_twin_risks:  list[str]   # Simulated risks
    response_error_rate: float       # WER estimate
    tokens_used:         int         # Estimated tokens consumed
    early_exit:          bool        # True if ambiguity > 0.95 (no loops ran)
    real_api:            bool        # True if Anthropic API was used
    version:             str         # "5.0.0"
```
