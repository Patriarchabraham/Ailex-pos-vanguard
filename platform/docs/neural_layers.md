# AILEX-MYTHOS v6 — Neural Layers (L9-L16)

8 neuroscience-grounded layers that augment the pipeline before, during, and after the recurrent loop.

---

## Overview

| Layer | Brain Region | Research Basis | When Active |
|-------|-------------|----------------|-------------|
| L9 | Hippocampus | O'Keefe & Moser, Nobel 2014 | Pre-loop |
| L10 | Anterior Cingulate Cortex | Bush et al., 2000 | Pre-loop |
| L11 | Cerebellum | Wolpert, 1998 | Pre-loop |
| L12 | Default Mode Network | Raichle, 2001 | Pre-loop |
| L13 | Dopaminergic system | Schultz, 1997 | Pre-loop |
| L14 | Theory of Mind areas | Premack & Woodruff, 1978 | Post-ORION |
| L15 | Predictive Coding | Friston, 2010 | Post-ORION |
| L16 | Insular Cortex | Craig, 2009 | Pre-loop |

---

## L9 — HippocampalLayer

**Brain function:** Episodic memory encoding and retrieval. Pattern completion — partial cue → full memory.
**AILEX function:** Retrieves past successful requests most similar to current one (Jaccard similarity).
**Surpasses IQ 250:** Perfect recall from SQLite — zero reconstruction error, no interference from other memories.

```python
seeds, similar_req, past_quality = L9.process(request, domain)
# seeds: ["Similar past: 'fix broken auth' (conf=0.99)", ...]
# similar_req: "fix broken auth login"  (if similarity > 0.4)
# past_quality: 0.695  (quality of that past run)
```

**Effect on pipeline:** Seeds the recurrent core context with successful past patterns. If similarity > 0.4, loop starts with prior quality as baseline.

---

## L10 — ACCLayer

**Brain function:** Conflict monitoring. Activates when competing responses are detected — signals the need for more careful processing.
**AILEX function:** Detects conflict pairs among active agents before routing. Outputs tension score.
**Surpasses IQ 250:** Systematic pre-routing conflict detection — humans often detect conflicts only after synthesis.

```python
conflicts, tension_score = L10.process(active_agents)
# conflicts: [("DEX", "ARIA")]
# tension_score: 0.24  (0.0 = no tension, 1.0 = maximum)
```

**Effect on pipeline:** ORION receives pre-flagged conflicts. High tension → ORION instructed to resolve explicitly.

---

## L11 — CerebellarLayer

**Brain function:** Forward model — predicts sensory consequences of motor actions before they happen.
**AILEX function:** Simulates cascade risks from the request by scanning keyword patterns. Predicts affected file areas.
**Surpasses IQ 250:** Scans actual keyword patterns systematically — human mental simulation is limited by working memory.

```python
risks, affected_files = L11.process(request, domain)
# risks: ["Cascade risk: auth layer affected", "Security change: test in staging for 24h"]
# affected_files: ["*/auth.*", "*/useAuth*"]
```

**Effect on pipeline:** Risks added to Digital Twin in CODA. Affected files suggested in ORION context.

---

## L12 — DefaultModeLayer

**Brain function:** Self-referential, spontaneous thought. Active at rest — generates creative associations and alternative framings.
**AILEX function:** Produces alternative problem framings that weren't explicitly requested.
**Surpasses IQ 250:** No anchoring to the original framing. Generates multiple angles simultaneously without effort.

```python
framings = L12.process(request, domain)
# ["Is this a symptom of a deeper architectural problem?",
#  "Could this be prevented at the type system level?"]
```

**Effect on pipeline:** Alternative framings added to ORION context. Prevents tunnel vision on the stated problem.

---

## L13 — DopamineLayer

**Brain function:** Reward prediction error. Calibrates which behaviors to repeat based on past outcomes.
**AILEX function:** Tracks historical agent performance per domain from SQLite. Boosts high-performing agents.
**Surpasses IQ 250:** Perfect calibration from complete history. No memory decay, no recency bias.

```python
boosts, exploration_bonus = L13.process(domain, candidate_agents)
# boosts: {"DEX": 1.12, "ARIA": 1.08}  (for high-quality domains)
# exploration_bonus: 0.3  (low = exploit known good agents; high = explore)
```

**Effect on pipeline:** `MoERouter` applies `neural_boosts` to agent priority scores. Exploitation vs exploration calibrated from domain familiarity.

---

## L14 — TheoryOfMindLayer

**Brain function:** Models what others know, believe, and need to understand. Essential for communication.
**AILEX function:** Identifies what ORION needs to know from agent outputs but may not have synthesized yet.
**Surpasses IQ 250:** Systematic gap detection against known domain requirements — humans assume shared understanding.

```python
gaps = L14.process(domain, contribs, h)
# ["ORION needs to resolve: DEX (pragmatic) vs ARIA (principled) tension",
#  "ORION must address: migration path + backwards compatibility"]
```

**Effect on pipeline:** Gaps injected into ORION synthesis context. Prevents synthesis that looks complete but misses critical unknowns.

---

## L15 — PredictiveCodingLayer

**Brain function:** Prediction error minimization. The brain constantly predicts and updates when wrong.
**AILEX function:** Detects when ORION's synthesis addresses symptoms rather than root causes.
**Surpasses IQ 250:** Systematic pattern matching against known symptom/root cause patterns — no motivated reasoning.

```python
errors, root_missing = L15.process(request, orion_signal)
# errors: ["Synthesis may address symptom, not root cause — verify underlying issue",
#          "Bug fix without test coverage mentioned — regression risk unaddressed"]
# root_missing: True
```

**Effect on pipeline:** Errors added to Digital Twin risks. If `root_missing=True`, flagged prominently in CODA.

---

## L16 — InsularLayer

**Brain function:** Interoception — internal body state monitoring. Uncertainty, risk, and emotional salience.
**AILEX function:** Dynamically calibrates the ACT halt threshold based on domain familiarity and request ambiguity.
**Surpasses IQ 250:** Explicit, quantified uncertainty calibration. Humans often can't articulate their confidence accurately.

```python
dynamic_threshold, familiarity = L16.process(domain, ambiguity, base_threshold=0.99)
# dynamic_threshold: 0.997  (ambiguity 0.6 → requires more confidence before halting)
# familiarity: 0.72  (domain well-known from history)
```

**Effect on pipeline:** Replaces hardcoded `act_threshold=0.99`. High ambiguity → harder to halt (requires more certainty). Low familiarity → stays in exploration longer.

---

## NeuralLayerBundle

The bundle orchestrates all layers:

```python
from ailex_mythos_v6.neural_layers import NeuralLayerBundle
from ailex_mythos_v6.agents import CONFLICT_PAIRS
from ailex_mythos_v6.config import MEMORY_DB

bundle = NeuralLayerBundle(MEMORY_DB, CONFLICT_PAIRS)

# Before the recurrent loop
pre_out = bundle.process_pre_loop(
    request="fix broken login",
    domain="bug",
    ambiguity=0.3,
    active_agents=["DEX", "ARIA", "QUINN"],
    base_threshold=0.99
)
print(pre_out.active_layers)      # ["L10", "L11", "L12", "L16"]
print(pre_out.dynamic_threshold)  # 0.993
print(pre_out.cascade_risks)      # ["Cascade risk: auth layer affected"]

# After ORION synthesizes
post_out = bundle.process_post_orion(
    request, domain, contribs, hidden_state, orion_contribution
)
print(post_out.prediction_errors)  # ["Bug fix without test coverage..."]
```

---

## Enabling/Disabling Neural Layers

```python
from ailex_mythos_v6 import AILEXMythosPipeline, MythosCognitiveConfig

# Disable all neural layers (faster, cheaper)
cfg = MythosCognitiveConfig(use_neural_layers=False)
pipeline = AILEXMythosPipeline(cfg=cfg)
```
