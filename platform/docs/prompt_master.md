# Omniscient Prompt Master

Complete reference for the prompt engineering, context engineering, and harness engineering system.

## Overview

Five integrated systems that operate at the level of a group of Teslas, Einsteins, and 1,000,000 brains — never sleeping, never losing precision, IQ 300 in every human subject:

| System | Module | Purpose |
|--------|--------|---------|
| OntologyEngine | `prompt_master.py` | Formal knowledge graph of every domain |
| TerminologyMaster | `prompt_master.py` | Precise vocabulary — no approximations |
| ContextEngineer | `prompt_master.py` | Optimal context window construction |
| HarnessEngineer | `prompt_master.py` | Perfect AI harness per task |
| PromptArchitect | `prompt_master.py` | Synthesise perfect prompt for any request |
| OmniscientSynthesiser | `prompt_master.py` | Cross-domain integration at maximum depth |

---

## CLI

```bash
# Craft optimal prompt
python -m ailex_pilot.prompt_master_cli craft "fix broken login" \
    --domain software_engineering \
    --technique tree_of_thought

# Omniscient cross-domain synthesis
python -m ailex_pilot.prompt_master_cli synthesise \
    "why do distributed systems fail at scale" \
    --domain software_engineering

# Generate optimal harness config
python -m ailex_pilot.prompt_master_cli harness \
    --task reasoning --domain architecture --complexity 0.9

# Show domain ontology (axioms, primitives, relationships)
python -m ailex_pilot.prompt_master_cli ontology --domain mathematics
python -m ailex_pilot.prompt_master_cli ontology --domain neuroscience
python -m ailex_pilot.prompt_master_cli ontology --domain philosophy

# Show precise terminology
python -m ailex_pilot.prompt_master_cli terminology --domain prompt_engineering
python -m ailex_pilot.prompt_master_cli terminology --domain context_engineering
python -m ailex_pilot.prompt_master_cli terminology --domain harness_engineering

# List all domains
python -m ailex_pilot.prompt_master_cli domains
```

---

## Ontology Domains

9 domains with formal knowledge structures:

| Domain | Axioms | Primitives |
|--------|--------|-----------|
| software_engineering | 5 | function, class, module, interface, contract |
| mathematics | 4 | set, function, relation, number, proof, theorem |
| physics | 5 | energy, force, field, particle, spacetime, entropy |
| neuroscience | 5 | neuron, synapse, action_potential, circuit |
| philosophy | 4 | epistemology, ontology, ethics, logic |
| economics | 5 | scarcity, preference, incentive, price, utility |
| biology | 5 | gene, cell, organism, population, fitness |
| linguistics | 4 | phonology, morphology, syntax, semantics |
| artificial_intelligence | 5 | model, training, inference, loss, gradient |

---

## Terminology Domains

3 domains with 40 precisely defined terms:

### prompt_engineering (18 terms)
few-shot · chain-of-thought · self-consistency · tree-of-thought · meta-prompt ·
system_prompt · grounding · calibration · jailbreak · injection · persona ·
tool_use · RLHF · constitutional_AI · context_window · temperature · top_p · logprobs

### context_engineering (10 terms)
context_budget · context_compression · relevance_ranking · sliding_window ·
hierarchical_context · episodic_context · semantic_context · structural_context ·
temporal_context · interleaved_context

### harness_engineering (12 terms)
harness · eval_harness · pipeline · scaffolding · sampling_strategy ·
retry_policy · output_parser · guardrails · routing · batching · caching · streaming

---

## Prompt Techniques

9 techniques automatically selected by task+domain+complexity:

| Technique | When used | Effect |
|-----------|-----------|--------|
| `chain_of_thought` | reasoning tasks | Step-by-step explicit reasoning |
| `tree_of_thought` | high complexity | 3 approaches evaluated |
| `self_consistency` | uncertain domains | 3 independent angles compared |
| `socratic` | assumption-heavy | Forces uncertainty acknowledgment |
| `dialectical` | strategy/philosophy | Thesis → antithesis → synthesis |
| `first_principles` | architecture/maths | Build from axioms upward |
| `adversarial` | critique tasks | Argue opposite first |
| `rubber_duck` | unclear problems | Explain → reveals answer |
| `counterfactual` | confidence calibration | What would make this wrong? |

---

## HarnessEngineer Configuration

Automatic model + parameter selection:

```python
from ailex_pilot.prompt_master import HarnessEngineer

eng = HarnessEngineer()

# High-complexity architecture reasoning
cfg = eng.configure("reasoning", "architecture", complexity=0.9)
# → model=opus, temperature=1.0, thinking=True, sampling=best_of_3

# Simple documentation
cfg = eng.configure("extraction", "documentation", complexity=0.2)
# → model=haiku, temperature=0.0, thinking=False, sampling=single

# Creative generation
cfg = eng.configure("creative", "design", complexity=0.5)
# → model=sonnet, temperature=0.9, thinking=False, sampling=diverse_beam

print(f"Model: {cfg.model}")
print(f"Thinking: {cfg.use_thinking} (budget={cfg.thinking_budget})")
print(f"Sampling: {cfg.sampling_strategy}")
print(f"Cost est: ${cfg.estimated_cost_usd:.5f}")
```

---

## OmniscientSynthesiser

Cross-domain synthesis — never operates in a single domain:

```python
from ailex_pilot.prompt_master import OmniscientSynthesiser
import anthropic

synth  = OmniscientSynthesiser(client=anthropic.Anthropic())
result = synth.synthesise(
    "why does authentication fail silently in distributed systems",
    domain="software_engineering",
)

print(synth.format(result))
# ═══════════════════════════════════════════
# OMNISCIENT SYNTHESIS  conf=94%
# Domains: software_engineering, mathematics, linguistics, neuroscience
# ═══════════════════════════════════════════
# PRIMARY: Session state is inherently distributed...
# ONTOLOGICAL: This is a consistency problem in a CAP theorem context...
# CROSS-DOMAIN INSIGHTS:
#   • From mathematics: this is a consensus problem (Byzantine generals)
#   • From neuroscience: analogous to split-brain syndrome
#   • From linguistics: the failure is a pragmatic breakdown
# SECOND-ORDER EFFECTS:
#   → Silent failures accumulate technical debt exponentially
# COUNTERARGUMENT: Stateless auth (JWT) avoids this entirely
# ═══════════════════════════════════════════
# SYNTHESIS: Use distributed session store with explicit consistency...
```

Output structure:
- `primary_answer` — direct domain answer
- `cross_domain` — insights from 3 adjacent domains
- `ontological` — formal framing of what's actually being asked
- `second_order` — non-obvious implications
- `uncertainty` — what is unknown and unknowable
- `counterargument` — strongest objection
- `synthesis` — unified answer incorporating all
- `confidence` — 0.0-1.0
