# AILEX-MYTHOS v6 — CHAOS Constitutional Critic

The adversarial quality gate that runs after ORION synthesis.

---

## What is CHAOS?

CHAOS is an Opus-tier agent that evaluates every ORION synthesis against 5 constitutional principles. It has no ego, no investment in the answer being correct, and no tendency to rationalize. When it finds a CRITICAL or MAJOR flaw, it forces ORION to revise — up to 3 rounds.

> "A brain with IQ 250 can rationalize a weak answer as good enough. CHAOS cannot."

---

## The 5 Constitutional Principles

| # | Principle | What CHAOS asks |
|---|-----------|-----------------|
| 1 | **Root Cause** | Does it address the root cause or just the symptom? |
| 2 | **Hidden Assumptions** | Are there production assumptions that could break silently? |
| 3 | **Failure Mode** | What is the most likely failure mode not mentioned? |
| 4 | **Scope** | Is it over-engineered? Could a simpler solution work? |
| 5 | **Future Regret** | Would a senior engineer curse this decision in 6 months? |

---

## Severity Levels

| Severity | Meaning | Action |
|----------|---------|--------|
| `NONE` | Synthesis passes all principles | No revision |
| `MINOR` | Small issue, not blocking | No revision |
| `MAJOR` | Significant flaw | Trigger ORION revision |
| `CRITICAL` | Fundamental problem | Trigger ORION revision |

---

## The Revision Loop

```
ORION synthesis
      │
      ▼
CHAOS evaluates (extended thinking, Opus)
      │
      ├─ NONE/MINOR ──────────────────► Final synthesis
      │
      └─ MAJOR/CRITICAL
              │
              ▼
        ORION revises (with CHAOS feedback + extended thinking)
              │
              ▼
        CHAOS re-evaluates
              │
              ├─ NONE/MINOR ──────────► Final synthesis
              └─ MAJOR/CRITICAL
                      │
                      ▼
              ORION revises (round 3)
                      │
                      ▼
              Final synthesis (regardless of severity)
```

Maximum 3 rounds. After round 3, the latest synthesis is accepted even if CHAOS still has concerns.

---

## Output: CritiqueResult

```python
@dataclass
class CritiqueResult:
    violated_principle: int      # 1-5 (0 = none violated)
    flaw:               str      # Specific description of the flaw
    severity:           str      # CRITICAL | MAJOR | MINOR | NONE
    confidence:         float    # CHAOS's confidence in its critique
    triggered_revision: bool     # True if MAJOR or CRITICAL
    revised_synthesis:  str      # CHAOS's suggested revision (if severe)
    rounds_taken:       int      # How many rounds were needed
```

---

## In the Pipeline Output

```
CHAOS CRITIQUE  severity=MAJOR | principle=1 | rounds=2 | conf=0.88
  Flaw: Addresses symptom (login handler error) not root cause
        (session management — token not being invalidated on expiry)
```

CHAOS results are also surfaced in Digital Twin risks:
```
Digital Twin:
  CHAOS flagged MAJOR: Addresses symptom not root cause...
```

---

## Configuring CHAOS

```python
from ailex_mythos_v6 import AILEXMythosPipeline, MythosCognitiveConfig

# Full CHAOS (default)
cfg = MythosCognitiveConfig(
    use_constitutional=True,
    constitutional_rounds=3,
)

# Lighter CHAOS (1 round only)
cfg = MythosCognitiveConfig(
    use_constitutional=True,
    constitutional_rounds=1,
)

# Disable CHAOS (faster, cheaper)
cfg = MythosCognitiveConfig(use_constitutional=False)
```

---

## Using CHAOS Standalone

```python
import asyncio
from ailex_mythos_v6.constitutional_critic import run_critique, run_critique_loop
from ailex_mythos_v6.types import AgentContribution
from ailex_mythos_v6.config import MythosCognitiveConfig
import anthropic

async def main():
    client = anthropic.AsyncAnthropic()
    cfg    = MythosCognitiveConfig()
    
    synthesis = "Fix the login by catching the exception in the handler."
    
    # Single critique pass
    critique = await run_critique(
        synthesis=synthesis,
        request="fix broken login",
        domain="bug",
        client=client,
        cfg=cfg,
    )
    print(f"Severity: {critique.severity}")
    print(f"Flaw: {critique.flaw}")
    
    # Full revision loop
    orion_contrib = AgentContribution(
        agent="ORION", loop=4, mode="precision", domain="bug",
        signal=synthesis, confidence=0.87, flags=["orchestrator"],
    )
    updated, final = await run_critique_loop(
        orion_contrib, "fix broken login", "bug", client, cfg, max_rounds=3
    )
    print(f"After {final.rounds_taken} rounds: {final.severity}")
    print(f"Final synthesis: {updated.signal[:200]}")

asyncio.run(main())
```
