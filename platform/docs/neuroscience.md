# AILEX — Neuroscience Layers Reference

Complete reference for all 17 neuroscience-grounded layers in AILEX v6.

---

## Overview

AILEX v6 implements 17 layers based on peer-reviewed neuroscience research.
These are original AI implementations of *principles* — not simulations of biology.

```
Request → Prelude → [17 Neuro Layers] → RecurrentCore → CHAOS → Coda → Output
```

### Layer Map

| Layer | Module | Scientific Basis | Role in AILEX |
|-------|--------|-----------------|---------------|
| L9 | `neural_layers.py` | O'Keefe & Moser (Nobel 2014) | Episodic pattern retrieval |
| L10 | `neural_layers.py` | Bush et al. 2000 | Conflict detection pre-routing |
| L11 | `neural_layers.py` | Wolpert 1998 | Forward cascade simulation |
| L12 | `neural_layers.py` | Raichle 2001 | Alternative framings (DMN) |
| L13 | `neural_layers.py` | Schultz 1997 | Reward-calibrated agent weighting |
| L14 | `neural_layers.py` | Premack & Woodruff 1978 | ORION knowledge gap detection |
| L15 | `neural_layers.py` | Friston 2010 | Root cause vs symptom detection |
| L16 | `neural_layers.py` | Craig 2009 | Dynamic ACT threshold |
| NE | `neural_efficiency.py` | Haier et al. | Prune weak agents, early halt |
| PFIT | `integration_layer.py` | Jung & Haier 2007 | Parietal+frontal stream merge |
| WM | `working_memory.py` | Baddeley, Engle | Active forgetting, rehearsal |
| DMN | `default_mode.py` | Raichle 2001 | Spontaneous cross-domain insights |
| AG | `attentional_gate.py` | Broadbent, Kahneman | 4-stage signal filter |
| Φ | `neural_complexity.py` | Tononi IIT 2004 | Integration measurement |
| APDOF | `apdof.py` | Bernstein 1967, Latash 2012 | Adaptive degrees of freedom |
| NDI | `neural_depth_intensity.py` | Weiler 2022, Craik 1972 | Depth-intensity routing |
| CONN | `neural_connectivity.py` | Sporns 2011, Friston 1994 | Hub/connectivity mapping |

---

## L9–L16: Original Neural Layers (`neural_layers.py`)

### L9 — HippocampalLayer
**Science:** Place cells and episodic memory (O'Keefe & Moser, Nobel 2014).
**Function:** Retrieves past successful requests similar to current one (Jaccard similarity → semantic embeddings when sentence-transformers available).
**Output:** `hippocampal_seeds`, `similar_past_request`, `past_quality`
**AILEX benefit:** Seeds loop context with proven patterns — no reconstruction error.

### L10 — ACCLayer
**Science:** Anterior Cingulate Cortex conflict monitoring (Bush et al. 2000).
**Function:** Detects conflicting agent pairs *before* routing so ORION anticipates them.
**Output:** `acc_conflicts`, `acc_tension_score`
**AILEX benefit:** Pre-emptive conflict flagging — catches tensions humans miss.

### L11 — CerebellarLayer
**Science:** Forward model — predicts consequences before action (Wolpert 1998).
**Function:** Scans keyword patterns to predict cascade risks from the request.
**Output:** `cascade_risks`, `affected_files`
**AILEX benefit:** Flags downstream consequences before recommending.

### L12 — DefaultModeLayer
**Science:** Default Mode Network — spontaneous thought (Raichle 2001).
**Function:** Generates alternative problem framings without being asked.
**Output:** `alternative_framings` (up to 3)
**AILEX benefit:** Prevents anchoring to the stated problem framing.

### L13 — DopamineLayer
**Science:** Reward prediction error (Schultz 1997).
**Function:** Tracks historical agent performance per domain, boosts high-performers.
**Output:** `agent_boosts` dict, `exploration_bonus`
**AILEX benefit:** Agents with proven track records get priority routing.

### L14 — TheoryOfMindLayer
**Science:** Theory of Mind (Premack & Woodruff 1978).
**Function:** Models what ORION needs to know but may not have synthesised yet.
**Output:** `orion_knowledge_gaps` (up to 4)
**AILEX benefit:** Prevents synthesis that looks complete but misses critical unknowns.

### L15 — PredictiveCodingLayer
**Science:** Prediction error minimisation (Friston 2010).
**Function:** Detects when synthesis addresses symptom not root cause.
**Output:** `prediction_errors`, `root_cause_missing` bool
**AILEX benefit:** Systematic root-cause vs symptom detection.

### L16 — InsularLayer
**Science:** Interoception and uncertainty (Craig 2009).
**Function:** Calibrates ACT halt threshold based on domain familiarity × ambiguity.
**Output:** `dynamic_threshold`, `familiarity_score`
**AILEX benefit:** High ambiguity → requires more confidence before halting.

---

## Neural Efficiency (`neural_efficiency.py`)

**Science:** Neural Efficiency Hypothesis (Haier et al.) — high-IQ brains show *reduced* activation during complex tasks. Smarter = less compute, not more.

**Key insight:** AILEX was adding more agents to get better answers. Research says: cut the weak ones.

```python
from ailex_mythos_v6.neural_efficiency import NeuralEfficiencyOptimiser

eff = NeuralEfficiencyOptimiser()

# Prune low-value agents (confidence < 0.35 or low SNR)
kept, pruned = eff.prune_contributions(contribs, domain="bug")

# Halt early if top-3 agents strongly agree (avg conf ≥ 0.92, variance < 0.01)
if eff.check_early_consensus(kept):
    break

# Measure efficiency grade
metrics = eff.compute_efficiency(kept, tokens_used=8000, quality=0.72, pruned_count=2)
print(f"Grade: {metrics.efficiency_grade}")  # A-F
print(f"Quality/K-tokens: {metrics.quality_per_token:.4f}")
```

---

## P-FIT Integration (`integration_layer.py`)

**Science:** Parieto-Frontal Integration Theory (Jung & Haier 2007, 2100+ citations).
Intelligence arises from *integration* between parietal (data analysis) and frontal (action planning) regions.

**Parietal agents:** NEWTON, VEGA, LOGOS, QUINN, DARA, ZARA, DARWIN
**Frontal agents:** ARIA, DEX, TITAN, MINERVA, FELIX, CAESAR, NOVA

```python
from ailex_mythos_v6.integration_layer import PFITIntegrationLayer

pfit = PFITIntegrationLayer()
result = pfit.integrate(contribs, domain="architecture", request="redesign auth")

print(f"Integration score: {result.integration_score:.0%}")
print(f"Parietal: {result.parietal_summary[:100]}")
print(f"Frontal:  {result.frontal_summary[:100]}")
print(f"Tensions: {result.tension_points}")
```

**Output includes tension detection:** e.g. "Security analysis flags risk but action plan proceeds"

---

## Working Memory (`working_memory.py`)

**Science:** Working Memory = g-factor (Baddeley, Conway, Engle). WM actively: focuses, rehearses, transforms, and *forgets*.

**Key insight:** Active forgetting is not a bug — it's how intelligence manages capacity.

```python
from ailex_mythos_v6.working_memory import WorkingMemoryOptimiser

wm = WorkingMemoryOptimiser(capacity=7)  # Miller's Law

# Update after each loop — with active forgetting
h.knowledge = wm.update(h.knowledge, loop=t, quality=0.72)

# Check what's in focus (top-5 by weight × reinforced)
focus = wm.get_active_focus()

# Explicitly rehearse a key insight
wm.rehearse_key_insight("Session tokens must be invalidated on role change")

print(wm.summary())
# Working Memory: 6/7 slots used
#   ORION      conf=0.95 weight=0.95 reinforced=3x
#   DEX        conf=0.91 weight=0.88 reinforced=2x
```

---

## Default Mode Network (`default_mode.py`)

**Science:** DMN (Raichle 2001) — generates insight spontaneously, without task demand.

```python
from ailex_mythos_v6.default_mode import DefaultModeNetwork

dmn = DefaultModeNetwork(session_memory=memory)

insights = dmn.generate(
    request="fix broken login",
    domain="bug",
    synthesis=orion_output,
    hidden_state=h,
)

for insight in insights:
    print(f"[{insight.kind}] {insight.content}")
# [cross_domain] Cross-domain: This bug may be a symptom of a deeper architectural problem
# [counter]      Counter-question: What if the fix creates new problems downstream?
# [alternative]  Narrative gap: synthesis may be missing root cause, next steps

# Inject into ORION context for next loop
context_addition = dmn.inject_into_orion_context(insights)
```

---

## Attentional Gate (`attentional_gate.py`)

**Science:** Attentional bottleneck (Broadbent, Treisman, Kahneman). Selective attention filters noise before central processing.

**4 gates:**
1. **Relevance:** keyword overlap with request ≥ 0.15
2. **Confidence:** ≥ 0.40, no error flags
3. **Novelty:** < 0.70 similarity to previous signals
4. **Quality:** coherent, ≥ 30 chars, no error markers

```python
from ailex_mythos_v6.attentional_gate import AttentionalGate

gate = AttentionalGate()
passed, results = gate.filter(contribs, request, domain)

print(gate.attention_report(results))
# Attention Gate: 4 passed / 2 blocked
#   relevance  : blocked 1
#   novelty    : blocked 1
```

---

## Neural Complexity Φ (`neural_complexity.py`)

**Science:** Integrated Information Theory (Tononi 2004) + Small-world networks (Watts & Strogatz 1998).

**Φ (phi):** measures how much the system is MORE than the sum of its parts.
- Φ = 0 → agents working in silos, no real integration
- Φ = 1 → fully integrated, every agent affects all others

**Small-world index > 1:** optimal topology (high clustering + short paths)

```python
from ailex_mythos_v6.neural_complexity import NeuralComplexityAnalyser

nc = NeuralComplexityAnalyser()
m  = nc.measure(contribs, h, domain="architecture")

print(nc.format(m))
# Neural Complexity
#   Φ (phi):          0.3421  (integrated information)
#   Clustering:       0.7823
#   Path length:      2.1043
#   Small-world idx:  2.3412  (>1 = optimal)
#   Integration:      0.3200
#   Segregation:      0.6800
#   Complexity score: 0.8704
#   → Good: balanced integration and specialisation

# Complexity gradient across loops
gradient = nc.gradient(loop_measures)  # positive = improving integration
```

---

## APDOF (`apdof.py`)

**Science:** Degrees of Freedom (Bernstein 1967) + Adaptive DOF (Latash 2012) + Bayesian cognition (Knill & Pouget 2004).

**Key principle:** In familiar contexts, reduce DOF (efficiency). In novel contexts, expand DOF (exploration).

**Modes:**
- `explore` — low confidence or high ambiguity: use ALL agents
- `exploit` — balanced: use effective-N agents
- `compress` — high confidence + redundancy: reduce to essential agents only

```python
from ailex_mythos_v6.apdof import APDOFEngine

apdof = APDOFEngine()
state = apdof.compute(contribs, h, domain="bug", ambiguity=0.3, loop=2)

print(apdof.format(state))
# APDOF [EXPLOIT]
#   Active DOF:   4/6  [██████████] 67%
#   Entropy:      0.8234  (0=certain, 1=maximum uncertainty)
#   Effective N:  3.21  independent agents
#   Redundancy:   12%
#   Novel dims:   3
#   → Exploit: focus on 4/6 effective agents

# Apply routing — compress if appropriate
filtered = apdof.adjust_routing(state, contribs)
```

---

## Neural Depth Intensity (`neural_depth_intensity.py`)

**Science:** Cortical depth processing (Weiler et al. 2022) + Deep processing theory (Craik & Lockhart 1972).

**4 processing layers:**

| Layer | Level | Agents | Function |
|-------|-------|--------|---------|
| Surface | L0 | QUINN, DARWIN, MERCURY, ECHO | Fast detection, classification |
| Analysis | L1 | DEX, DARA, VEGA, LOGOS, NEWTON | Deep pattern analysis |
| Integration | L2 | ARIA, FELIX, NOVA, ZARA, UMA | Cross-signal synthesis |
| Meta | L3 | ORION, CHAOS, TITAN, SAGE, MINERVA | Abstract reasoning |

**Domain → depth:**
- documentation: 1 layer
- bug/code/deploy: 2 layers
- feature/security/data: 3 layers
- architecture/vague: 4 layers (all levels active)

```python
from ailex_mythos_v6.neural_depth_intensity import NeuralDepthIntensity

ndi = NeuralDepthIntensity()
profile = ndi.profile(domain="architecture", ambiguity=0.4, loop=3)

print(ndi.format(profile))
# Neural Depth: 4 layers | Avg intensity: 90%
# Domain: architecture | Peak layer: L3
#   L0 [surface    ] ████       54% agents=QUINN,DARWIN,MERCURY
#   L1 [analysis   ] ██████     72% agents=DEX,DARA,VEGA
#   L2 [integration] ████████   90% agents=ARIA,FELIX,NOVA
#   L3 [meta       ] ██████████ 100% agents=ORION,CHAOS,TITAN
#   → Maximum depth activated — meta-reasoning engaged

# Route agents by depth layer
by_layer = ndi.route_agents_by_layer(contribs, profile)
```

---

## Neural Connectivity (`neural_connectivity.py`)

**Science:** Structural connectivity (Sporns 2011) + Functional connectivity (Friston 1994) + Rich-club organization (van den Heuvel & Sporns 2011).

**Connection types:**
- **Structural:** always-on anatomical connections (ORION↔DEX, DEX↔ARIA, etc.)
- **Functional:** content-based — Jaccard overlap of agent signals > 0.15

**Network metrics:**
- **Hubs:** agents with highest degree centrality (most connections)
- **Rich club:** hubs that preferentially connect to each other
- **Bottlenecks:** agents with high betweenness (bridge disconnected parts)
- **Info flow:** how much information passes through each agent

```python
from ailex_mythos_v6.neural_connectivity import NeuralConnectivityMap

conn_map = NeuralConnectivityMap()
conn = conn_map.map(contribs, h, domain="security")

print(conn_map.format(conn))
# Neural Connectivity: 8 edges | density=53%
# Avg degree: 2.14
# Hubs (most connected):
#   ORION      [████████] 100%
#   ARIA       [██████  ] 76%
#   DEX        [████████] 87%
# Rich club: ORION, ARIA, DEX
# Bottlenecks: ORION

# Optimise agent execution order by information flow
ordered_contribs = conn_map.optimise_routing(conn, contribs)
```

---

## Reading Neural Insights from Pipeline Output

Every loop stores all 17 layer outputs in `neural_insights`:

```python
from ailex_mythos_v6 import AILEXMythosPipeline

pipeline = AILEXMythosPipeline()
p, h, coda = pipeline.process("redesign auth for HIPAA compliance")

# Access neural insights from last loop
last_loop = h.loop_history[-1]
ni = last_loop.neural_insights

print(f"L9 similar: {ni.get('similar_past_request')}")
print(f"L10 tensions: {ni.get('acc_tension_score')}")
print(f"L15 root cause ok: {ni.get('root_cause_ok')}")
print(f"L16 threshold: from default 0.99 → {ni.get('dynamic_threshold', 0.99)}")
print(f"Neural Efficiency pruned: {ni.get('pruned_agents', [])}")
print(f"P-FIT score: {ni.get('pfit_score'):.0%}")
print(f"Φ (phi): {ni.get('phi')}")
print(f"APDOF mode: {ni.get('apdof_mode')} | active: {ni.get('apdof_active')}/{len(last_loop.active_agents)}")
print(f"Depth: {ni.get('depth_layers')} layers at {ni.get('depth_intensity'):.0%} intensity")
print(f"Network density: {ni.get('network_density'):.0%}")
print(f"Hubs: {ni.get('hubs', [])}")
print(f"Rich club: {ni.get('rich_club', [])}")
```

---

## Research References

| Finding | Authors | Journal | Year |
|---------|---------|---------|------|
| Place cells and episodic memory | O'Keefe, Moser | Nobel Lecture | 2014 |
| Anterior cingulate conflict monitoring | Bush et al. | Nature Neuroscience | 2000 |
| Cerebellar forward models | Wolpert | Trends in Cognitive Sciences | 1998 |
| Default Mode Network | Raichle et al. | PNAS | 2001 |
| Dopamine reward prediction | Schultz | Journal of Neurophysiology | 1997 |
| Theory of Mind | Premack & Woodruff | Behavioral and Brain Sciences | 1978 |
| Predictive coding | Friston | Philosophical Transactions | 2010 |
| Insular cortex uncertainty | Craig | Nature Reviews Neuroscience | 2009 |
| Neural efficiency hypothesis | Haier et al. | Intelligence | Multiple |
| P-FIT theory | Jung & Haier | Behavioral and Brain Sciences | 2007 |
| Working memory = g-factor | Baddeley; Engle | Multiple | Multiple |
| Integrated Information Theory | Tononi | BMC Neuroscience | 2004 |
| Small-world networks | Watts & Strogatz | Nature | 1998 |
| Neural cortical depth | Weiler et al. | Nature Neuroscience | 2022 |
| Deep processing | Craik & Lockhart | Journal of Verbal Learning | 1972 |
| Brain networks | Sporns | MIT Press | 2011 |
| Functional connectivity | Friston | Human Brain Mapping | 1994 |
| Rich-club organization | van den Heuvel & Sporns | Journal of Neuroscience | 2011 |
| Degrees of freedom problem | Bernstein | Pergamon Press | 1967 |
| Adaptive DOF | Latash | Motor Control | 2012 |
| Bayesian brain | Knill & Pouget | Trends in Neurosciences | 2004 |
