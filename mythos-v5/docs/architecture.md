# AILEX-MYTHOS — Architecture

## Overview

AILEX-MYTHOS is a **Recurrent Depth Transformer** (RDT) — the same cognitive weights applied T times, where T adapts to task complexity. This is inspired by the OpenMythos/Anthropic Mythos architecture.

```
┌─────────────────────────────────────────────────────────────┐
│                     AILEX-MYTHOS Pipeline                   │
│                                                             │
│  Request                                                    │
│     │                                                       │
│     ▼                                                       │
│  ┌──────────┐                                               │
│  │ PRELUDE  │  Intent decoding · Domain · Language · Spec   │
│  └────┬─────┘                                               │
│       │ PreludeOutput                                       │
│       ▼                                                     │
│  ┌─────────────────────────────────────┐                    │
│  │         RECURRENT CORE              │                    │
│  │                                     │                    │
│  │  for t in 1..T:                     │                    │
│  │    adapt = LoRADepthAdapter(t, h)   │                    │
│  │    routed = MoERouter(domain)       │  ← top-K agents   │
│  │    conflicts = ConflictDetector()   │                    │
│  │    [agents run in parallel]         │  ← asyncio.gather │
│  │    orion = ORION.synthesize(...)    │  ← extended think  │
│  │    h.update(ACT)                    │  ← Graves 2016    │
│  │    if h.confidence >= 0.99: break   │                    │
│  └────────────────┬────────────────────┘                    │
│                   │ HiddenState                             │
│                   ▼                                         │
│  ┌──────────┐                                               │
│  │   CODA   │  Synthesis · Validation · Digital Twin risks  │
│  └──────────┘                                               │
│                   │ CodaOutput                              │
│                   ▼                                         │
│              Report / JSON / MCP                            │
└─────────────────────────────────────────────────────────────┘
```

---

## Stage 1: PRELUDE

**File:** `prelude.py`

Runs once. Decodes the raw request into a structured `PreludeOutput`.

### Domain Detection

Uses TF-IDF weighted keyword scoring across 15 domains:
`code · bug · feature · architecture · design · deploy · data · strategy · performance · security · testing · refactor · documentation · mobile · vague`

Entropy-based ambiguity score: high entropy → more loops needed.

### Language Detection

Detects: `en · pt · it · es · fr` via stopword markers.
Multilingual signals in all keyword lists.

### Implicit Signals

Regex patterns detect emotional/contextual signals:
- `"please"` → user is struggling
- `"finally"` → frustration, repeated failures
- `"literalmente"` → PT emphasis on completeness
- `"estrutural"` → architectural improvement requested

---

## Stage 2: Recurrent Core

**File:** `core.py`

The adaptive computation loop. Runs T iterations, halting when `h.confidence >= act_threshold (0.99)`.

### Components

#### LoRADepthAdapter
Adapts loop mode based on progress:
- T < 33%: `exploration` (top_k + 1 agents)
- T 33–67%: `refinement` (base top_k)
- T > 67%: `precision` (top_k - 1 agents)
- Quality regressing: forces `exploration` + backtrack

Injection weight decays exponentially: `w = exp(-3 × confidence)` — context injection matters more early, fades as confidence grows.

#### MoERouter
Selects top-K agents per loop:
- Domain affinity table routes primary agents
- Secondary domain agents added if detected
- Circuit-broken agents excluded
- Priority = `last_confidence × rank_bonus`
- Weights: harmonic (1, 1/2, 1/3, ...)

#### ConflictDetector
5 known conflict pairs with domain-based resolution:
| Pair | Penalty | Domain bias |
|------|---------|-------------|
| DEX ↔ ARIA | 0.60 | ARIA wins in architecture/refactor |
| NOVA ↔ KAI | 0.80 | KAI wins in strategy |
| FELIX ↔ QUINN | 0.65 | FELIX wins in deploy |
| UMA ↔ DEX | 0.70 | UMA wins in design/mobile |
| DARA ↔ DEX | 0.72 | DARA wins in data |

#### HaltingUnit
Sigmoid halt probability per domain:
`p_halt = σ(steepness × (loop - midpoint))`

Plus knowledge bonus (avg agent confidence × 0.12) and quality bonus (EMA quality × 0.08).

#### ACT (Adaptive Computation Time)
Graves 2016 remainder update:
```
confidence += remainder × p_halt
remainder  *= (1 - p_halt)
```
Accumulates until `confidence >= 0.99`.

### Parallel Execution

Routed experts run via `asyncio.gather()` — all agents in a loop iteration execute simultaneously. ORION synthesizes after.

---

## Stage 3: CODA

**File:** `coda.py`

Runs once after the loop. Produces `CodaOutput`:
- Status: `validated` (≥95%) / `partial` (≥70%) / `low_confidence`
- Validation passes per domain (e.g. `typescript, integration, semantic`)
- Digital Twin risks (domain-specific + conflict tensions + quality warnings)
- WER estimate: `(1 - confidence) × 0.25 + (1 - quality) × 0.10`

---

## HiddenState

**File:** `routing.py`

Mutable dataclass (not Pydantic — needs mutation across loops):
- `knowledge`: dict of last agent signal/confidence per agent
- `confidence / remainder`: ACT accumulators
- `loop_history`: list of LoopResult
- `_ema_quality`: exponential moving average of loop quality (α=0.4)
- `circuit_failures`: per-agent failure counter (open at 3)

RMSNorm applied to agent confidence values before averaging into hidden state.

---

## Tool Use (v5)

Agents use structured JSON output instead of free text:
```json
{
  "analysis": "...",
  "recommendation": "...",
  "confidence": 0.87,
  "flags": ["high_impact"]
}
```
`tool_choice: {type: "tool", name: "agent_response"}` forces structured output.
Fallback to regex CONFIDENCE parsing if tool_use block absent.

---

## Session Memory

**File:** `memory.py`

SQLite (stdlib, WAL mode). Tables:
- `records(id, request, domain, loops, confidence, quality, ts)`
- `domain_stats(domain, calls, avg_loops, avg_confidence, avg_quality)`

Auto-migrates from `session_memory.json` on first run.
Calibrates `domain_curves` midpoints from observed avg_loops (10% nudge per calibration).
