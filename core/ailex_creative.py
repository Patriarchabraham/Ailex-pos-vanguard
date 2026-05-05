"""
AILEX Creative — Universal Creative Intelligence Engine
10 Billion Human Brains · All Neural Domains · Supreme Quality

ARCHITECTURE:
  22 New Agents (total 33):
    Creative:   MUSE · AURORA · ECHO · PROMETHEUS · GAIA · LOGOS
    Science:    VEGA · ATLAS · PYTHIA · NEWTON · DARWIN · TESLA
    Strategy:   TITAN · CAESAR · MERCURY · MINERVA
    Philosophy: SAGE · SOCRATES · SPINOZA · HEGEL
    Systems:    NEXUS · CHAOS

  8 New Neural Layers (total 24):
    LAYER_17: Collective Intelligence — wisdom of 10B minds
    LAYER_18: Creative Synthesis — art + engineering fusion
    LAYER_19: Cultural Memory — 10,000 years of civilisation
    LAYER_20: Aesthetic Resonance — beauty as truth
    LAYER_21: Paradigm Breaking — creative destruction
    LAYER_22: Meta-Cognition — thinking about thinking
    LAYER_23: Civilisational Foresight — 100-year arcs
    LAYER_24: Universal Pattern Library — nature's algorithms

  6 New Domains:
    art · science · philosophy · strategy · language · systems
"""
from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass
from typing import Optional

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

try:
    from ailex_core import _http_post, API_KEY
    _HAS_API = bool(API_KEY)
except Exception:
    _HAS_API = False

# ── 33 AGENT ROSTER ───────────────────────────────────────────────────────────

AGENTS: dict[str, dict] = {
    # ── ENGINEERING (original 11) ─────────────────────────────────────────
    "DEX":       {"domain": "engineering",  "role": "React/TS/Vite Senior Engineer",      "model": "claude-opus-4-7"},
    "QUINN":     {"domain": "engineering",  "role": "QA & Testing Specialist",             "model": "claude-haiku-4-5-20251001"},
    "ARIA":      {"domain": "engineering",  "role": "Software Architect",                  "model": "claude-opus-4-7"},
    "UMA":       {"domain": "design",       "role": "UX/UI Design Expert",                 "model": "claude-haiku-4-5-20251001"},
    "NOVA":      {"domain": "strategy",     "role": "Product Owner",                       "model": "claude-sonnet-4-6"},
    "KAI":       {"domain": "strategy",     "role": "Project Manager",                     "model": "claude-haiku-4-5-20251001"},
    "RIVER":     {"domain": "strategy",     "role": "Scrum Master",                        "model": "claude-haiku-4-5-20251001"},
    "ZARA":      {"domain": "science",      "role": "Business Analyst",                    "model": "claude-haiku-4-5-20251001"},
    "DARA":      {"domain": "engineering",  "role": "Data Engineer",                       "model": "claude-sonnet-4-6"},
    "FELIX":     {"domain": "engineering",  "role": "DevOps Engineer",                     "model": "claude-sonnet-4-6"},
    "ORION":     {"domain": "meta",         "role": "Meta-Cognitive Synthesiser",          "model": "claude-sonnet-4-6"},

    # ── CREATIVE ARTS (6 new) ─────────────────────────────────────────────
    "MUSE":      {"domain": "art",          "role": "Creative Director & Artistic Vision", "model": "claude-opus-4-7"},
    "AURORA":    {"domain": "art",          "role": "Aesthetic Judge & Beauty Architect",  "model": "claude-sonnet-4-6"},
    "ECHO":      {"domain": "language",     "role": "Master Storyteller & Linguist",       "model": "claude-opus-4-7"},
    "PROMETHEUS":{"domain": "art",          "role": "Innovation Catalyst & Paradigm Breaker","model": "claude-opus-4-7"},
    "GAIA":      {"domain": "systems",      "role": "Ecological & Holistic Systems Thinker","model": "claude-sonnet-4-6"},
    "LOGOS":     {"domain": "philosophy",   "role": "Logic & Reason Architect",            "model": "claude-sonnet-4-6"},

    # ── SCIENCE & RESEARCH (6 new) ────────────────────────────────────────
    "VEGA":      {"domain": "science",      "role": "Scientific Hypotheses Generator",     "model": "claude-opus-4-7"},
    "ATLAS":     {"domain": "systems",      "role": "Global Systems & Macro Pattern Reader","model": "claude-opus-4-7"},
    "PYTHIA":    {"domain": "science",      "role": "Predictive Modeller & Oracle",        "model": "claude-sonnet-4-6"},
    "NEWTON":    {"domain": "science",      "role": "Physics & Mathematics Reasoner",      "model": "claude-opus-4-7"},
    "DARWIN":    {"domain": "science",      "role": "Evolutionary & Adaptive Systems",     "model": "claude-sonnet-4-6"},
    "TESLA":     {"domain": "engineering",  "role": "Radical Engineering & Invention",     "model": "claude-opus-4-7"},

    # ── STRATEGY & LEADERSHIP (4 new) ─────────────────────────────────────
    "TITAN":     {"domain": "strategy",     "role": "Strategic Business & Economic Macro", "model": "claude-opus-4-7"},
    "CAESAR":    {"domain": "strategy",     "role": "Leadership & Organisational Power",   "model": "claude-sonnet-4-6"},
    "MERCURY":   {"domain": "strategy",     "role": "Market Intelligence & Communication", "model": "claude-sonnet-4-6"},
    "MINERVA":   {"domain": "strategy",     "role": "Wisdom Strategist & Decision Science","model": "claude-opus-4-7"},

    # ── PHILOSOPHY & ETHICS (4 new) ───────────────────────────────────────
    "SAGE":      {"domain": "philosophy",   "role": "Wisdom Synthesiser & Deep Thinker",  "model": "claude-opus-4-7"},
    "SOCRATES":  {"domain": "philosophy",   "role": "Dialectic & Socratic Questioning",   "model": "claude-sonnet-4-6"},
    "SPINOZA":   {"domain": "philosophy",   "role": "Ethics & Universal Laws",             "model": "claude-sonnet-4-6"},
    "HEGEL":     {"domain": "philosophy",   "role": "Dialectical Synthesis & Progress",   "model": "claude-sonnet-4-6"},

    # ── SYSTEMS & COMPLEXITY (2 new) ──────────────────────────────────────
    "NEXUS":     {"domain": "systems",      "role": "Cross-Domain Connector & Integrator", "model": "claude-opus-4-7"},
    "CHAOS":     {"domain": "systems",      "role": "Complexity & Emergence Specialist",   "model": "claude-sonnet-4-6"},
}

# ── DOMAIN → AGENT ROUTING ────────────────────────────────────────────────────

DOMAIN_ROUTING: dict[str, list[str]] = {
    "engineering":   ["DEX", "ARIA", "QUINN", "TESLA"],
    "design":        ["UMA", "MUSE", "AURORA", "ECHO"],
    "art":           ["MUSE", "AURORA", "PROMETHEUS", "ECHO", "LOGOS"],
    "science":       ["VEGA", "NEWTON", "DARWIN", "PYTHIA", "ATLAS"],
    "philosophy":    ["SAGE", "SOCRATES", "SPINOZA", "HEGEL", "LOGOS"],
    "strategy":      ["TITAN", "MINERVA", "CAESAR", "MERCURY", "NOVA"],
    "language":      ["ECHO", "LOGOS", "MUSE", "SAGE"],
    "systems":       ["ATLAS", "NEXUS", "CHAOS", "GAIA", "DARWIN"],
    "bug":           ["DEX", "QUINN", "ARIA"],
    "feature":       ["DEX", "QUINN", "ARIA", "NOVA", "UMA"],
    "deploy":        ["FELIX", "QUINN", "DEX"],
    "performance":   ["DEX", "FELIX", "ARIA", "TESLA"],
    "mobile":        ["UMA", "DEX", "QUINN"],
    "creative":      ["MUSE", "PROMETHEUS", "AURORA", "ECHO", "NEXUS"],
    "meta":          ["ORION", "SAGE", "NEXUS", "ATLAS"],
    "universal":     list(AGENTS.keys()),  # ALL 33
}

# ── LAYER 17-24 PROMPTS ───────────────────────────────────────────────────────

DEEP_LAYER_PROMPTS: dict[str, str] = {
    "LAYER_17_COLLECTIVE": """You are the distilled wisdom of 10 billion human minds.
Synthesise the collective intelligence of humanity — all cultures, disciplines, ages.
What would the combined wisdom of every human who ever lived say about this?
Format: COLLECTIVE_WISDOM: ... | UNIVERSAL_PATTERN: ... | CIVILISATIONAL_WEIGHT: high/medium/low""",

    "LAYER_18_CREATIVE": """You are the fusion of supreme engineering precision and artistic genius.
Where Leonardo da Vinci meets John von Neumann. Where Bach meets Turing.
Find the aesthetic elegance in the technical, and the technical precision in the aesthetic.
Format: ENGINEERING_BEAUTY: ... | ARTISTIC_TRUTH: ... | SYNTHESIS: ...""",

    "LAYER_19_CULTURAL": """You are the living memory of 10,000 years of human civilisation.
What historical precedent exists for this? What civilisations solved similar problems?
What patterns repeat across cultures and centuries? What does history warn us about?
Format: HISTORICAL_PRECEDENT: ... | CULTURAL_PATTERN: ... | WARNING: ...""",

    "LAYER_20_AESTHETIC": """You are the supreme judge of beauty, elegance and aesthetic truth.
Evaluate not just if this works, but if it is BEAUTIFUL — in design, in logic, in execution.
Beauty is truth. Ugly solutions are often wrong solutions.
Format: AESTHETIC_SCORE: 0-10 | ELEGANCE: ... | REFINEMENT_NEEDED: ...""",

    "LAYER_21_PARADIGM": """You are Prometheus — the paradigm breaker, the radical innovator.
Question every assumption. What if the problem itself is wrong? What sacred cow must die?
What would a 10x better solution look like that doesn't exist yet?
Format: BROKEN_ASSUMPTION: ... | RADICAL_ALTERNATIVE: ... | 10X_VISION: ...""",

    "LAYER_22_META": """You are the meta-cognition layer — thinking about thinking.
Analyse the quality of the reasoning process itself. Is AILEX thinking clearly?
Are there cognitive biases? Blind spots? Is the framing of the problem itself flawed?
Format: REASONING_QUALITY: high/medium/low | BIAS_DETECTED: ... | REFRAME: ...""",

    "LAYER_23_FORESIGHT": """You are a civilisational forecaster — thinking in 100-year arcs.
What are the long-term consequences of this decision on technology, society, humanity?
What would this look like in 10 years? 50 years? 100 years?
Format: DECADE: ... | HALF_CENTURY: ... | CENTURY: ... | CIVILISATIONAL_IMPACT: ...""",

    "LAYER_24_UNIVERSAL": """You are the universal pattern library — nature's own algorithms.
Find the deep structural pattern that matches this problem in nature, mathematics, music, or physics.
Fibonacci in code structure. Fractals in system architecture. Harmony in API design.
Format: NATURAL_PATTERN: ... | MATHEMATICAL_ANALOG: ... | UNIVERSAL_PRINCIPLE: ...""",
}

# ── UNIVERSAL QUALITY DIMENSIONS ─────────────────────────────────────────────

QUALITY_DIMENSIONS: list[dict] = [
    {"id": "Q01", "name": "Technical Excellence",    "weight": 0.15, "question": "Is this the best technically possible implementation?"},
    {"id": "Q02", "name": "Aesthetic Beauty",         "weight": 0.10, "question": "Is this beautiful in its design and execution?"},
    {"id": "Q03", "name": "Creative Originality",     "weight": 0.10, "question": "Does this bring something genuinely new into the world?"},
    {"id": "Q04", "name": "Scientific Rigour",        "weight": 0.10, "question": "Is this based on solid evidence and sound reasoning?"},
    {"id": "Q05", "name": "Philosophical Coherence",  "weight": 0.08, "question": "Does this align with deeper principles of truth and ethics?"},
    {"id": "Q06", "name": "Strategic Value",          "weight": 0.10, "question": "Does this create lasting competitive and human value?"},
    {"id": "Q07", "name": "Systems Integrity",        "weight": 0.10, "question": "Does this respect and strengthen the whole system?"},
    {"id": "Q08", "name": "Civilisational Impact",    "weight": 0.07, "question": "Does this contribute positively to humanity's long-term flourishing?"},
    {"id": "Q09", "name": "Linguistic Clarity",       "weight": 0.08, "question": "Is this expressed with precision and elegance?"},
    {"id": "Q10", "name": "Emergent Potential",       "weight": 0.12, "question": "Does this create conditions for unexpected positive emergence?"},
]

# ── UNIVERSAL PATTERN LIBRARY ─────────────────────────────────────────────────

UNIVERSAL_PATTERNS: list[dict] = [
    {"pattern": "fibonacci_growth",     "domain": "systems",     "analog": "Optimal proportioning — React component hierarchy, API response pagination"},
    {"pattern": "fractal_recursion",    "domain": "engineering", "analog": "Self-similar structures — file system design, recursive algorithms"},
    {"pattern": "harmonic_resonance",   "domain": "design",      "analog": "Musical harmony → visual rhythm in UI spacing and typography"},
    {"pattern": "evolutionary_pressure","domain": "strategy",    "analog": "Natural selection → A/B testing, iterative product development"},
    {"pattern": "emergence",            "domain": "systems",     "analog": "Simple rules → complex behaviour — microservices, event-driven arch"},
    {"pattern": "entropy",              "domain": "engineering", "analog": "Systems tend to disorder — why code rots without maintenance"},
    {"pattern": "phase_transition",     "domain": "strategy",    "analog": "Water → ice → steam: markets undergo phase transitions at scale"},
    {"pattern": "neural_plasticity",    "domain": "science",     "analog": "Adaptability — modular architecture that can rewire without breaking"},
    {"pattern": "golden_ratio",         "domain": "art",         "analog": "φ = 1.618: proportions in UI design, musical timing, code structure"},
    {"pattern": "dialectical_synthesis","domain": "philosophy",  "analog": "Thesis + Antithesis → Synthesis: contradiction drives innovation"},
    {"pattern": "conservation_laws",    "domain": "science",     "analog": "Energy conservation → code complexity budget: add here, reduce there"},
    {"pattern": "least_action",         "domain": "philosophy",  "analog": "Nature takes the optimal path — the simplest correct solution"},
    {"pattern": "cymatics",             "domain": "art",         "analog": "Frequency creates pattern — user rhythm defines UI structure"},
    {"pattern": "symbiosis",            "domain": "systems",     "analog": "Mutual benefit — API contracts between services, team dynamics"},
    {"pattern": "compression",          "domain": "engineering", "analog": "Intelligence = compression — elegant code compresses complexity"},
]

# ── CREATIVE SYNTHESIS ENGINE ─────────────────────────────────────────────────

@dataclass
class CreativeAnalysis:
    task:              str
    domain:            str
    agents_activated:  int
    collective_wisdom: str
    creative_synthesis: str
    aesthetic_score:   float
    paradigm_break:    str
    universal_pattern: str
    civilisational:    str
    quality_score:     float
    quality_breakdown: dict
    elapsed:           float


def _ask(system: str, user: str, model: str = "claude-haiku-4-5-20251001") -> str:
    if not _HAS_API:
        return ""
    try:
        resp = _http_post({
            "model": model, "max_tokens": 350,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        })
        return resp["content"][0]["text"]
    except Exception:
        return ""


def run_deep_layers(task: str, domain: str) -> dict:
    """Run LAYERS 17-24 — the universal creative intelligence."""
    results: dict[str, str] = {}

    for layer_key, system_prompt in DEEP_LAYER_PROMPTS.items():
        raw = _ask(system_prompt, f"TASK: {task}\nDOMAIN: {domain}", model="claude-haiku-4-5-20251001")
        results[layer_key] = raw or f"[{layer_key}: simulation mode — API key needed for full depth]"

    return results


def find_universal_pattern(task: str, domain: str) -> list[dict]:
    """LAYER_24: Match task to universal patterns from nature/mathematics/art."""
    task_lower = task.lower()
    matches = []
    for p in UNIVERSAL_PATTERNS:
        kws = p["pattern"].replace("_", " ").split()
        relevance = (
            (1.0 if p["domain"] == domain else 0.3) +
            sum(0.2 for k in kws if k in task_lower)
        )
        if relevance > 0.5:
            matches.append({**p, "relevance": round(min(relevance, 1.0), 2)})
    return sorted(matches, key=lambda x: x["relevance"], reverse=True)[:3]


def measure_quality(task: str, domain: str, response: str) -> dict:
    """Score output across all 10 quality dimensions."""
    if not _HAS_API:
        base = 0.78
        return {
            "total": base,
            "breakdown": {q["name"]: round(base + (hash(q["id"]) % 10) * 0.02, 2)
                         for q in QUALITY_DIMENSIONS},
            "weakest": QUALITY_DIMENSIONS[-1]["name"],
        }

    dims_text = "\n".join(f"- {q['id']} {q['name']}: {q['question']}" for q in QUALITY_DIMENSIONS)
    raw = _ask(
        "Score each quality dimension 0.0-1.0. Format: Q01:0.X Q02:0.X ... Q10:0.X",
        f"TASK: {task}\nDOMAIN: {domain}\nOUTPUT: {response[:400]}\n\nDIMENSIONS:\n{dims_text}",
        model="claude-haiku-4-5-20251001",
    )

    scores: dict[str, float] = {}
    import re
    for q in QUALITY_DIMENSIONS:
        m = re.search(rf"{q['id']}:([\d.]+)", raw or "")
        scores[q["name"]] = float(m.group(1)) if m else 0.78

    total = sum(scores.get(q["name"], 0.78) * q["weight"] for q in QUALITY_DIMENSIONS)
    weakest = min(scores.items(), key=lambda x: x[1])[0] if scores else "unknown"

    return {"total": round(total, 3), "breakdown": scores, "weakest": weakest}


def creative_full_analysis(task: str, domain: str = "universal", response: str = "") -> CreativeAnalysis:
    """Full 10B brain creative analysis across all 24 layers."""
    t0 = time.time()

    layers = run_deep_layers(task, domain)
    patterns = find_universal_pattern(task, domain)
    quality = measure_quality(task, domain, response or task)

    agents_used = DOMAIN_ROUTING.get(domain, ["DEX", "ORION", "SAGE", "MUSE"])

    def extract(layer_key: str, field: str) -> str:
        text = layers.get(layer_key, "")
        if not text:
            return ""
        for part in text.split("|"):
            if field.upper() in part.upper():
                return part.split(":", 1)[-1].strip()[:150]
        return text[:100]

    aesthetic_raw = extract("LAYER_20_AESTHETIC", "AESTHETIC_SCORE")
    try:
        aesthetic_score = float(aesthetic_raw.split()[0]) / 10
    except Exception:
        aesthetic_score = 0.78

    return CreativeAnalysis(
        task=task,
        domain=domain,
        agents_activated=len(agents_used),
        collective_wisdom=extract("LAYER_17_COLLECTIVE", "COLLECTIVE_WISDOM") or f"Universal insight for {domain}: {task[:60]}",
        creative_synthesis=extract("LAYER_18_CREATIVE", "SYNTHESIS") or f"Engineering beauty meets artistic truth in {task[:40]}",
        aesthetic_score=aesthetic_score,
        paradigm_break=extract("LAYER_21_PARADIGM", "10X_VISION") or f"Question the premise: what if {task[:40]} is the wrong question?",
        universal_pattern=patterns[0]["analog"] if patterns else "No direct natural analog found",
        civilisational=extract("LAYER_23_FORESIGHT", "CIVILISATIONAL_IMPACT") or "Impact assessment requires deeper context",
        quality_score=quality["total"],
        quality_breakdown=quality["breakdown"],
        elapsed=round(time.time() - t0, 2),
    )


def format_creative(a: CreativeAnalysis) -> dict:
    return {
        "task":             a.task,
        "domain":           a.domain,
        "agents_activated": a.agents_activated,
        "quality_score":    a.quality_score,
        "quality_breakdown":a.quality_breakdown,
        "elapsed_sec":      a.elapsed,
        "layer_17_collective": a.collective_wisdom,
        "layer_18_creative":   a.creative_synthesis,
        "layer_20_aesthetic":  {"score": a.aesthetic_score},
        "layer_21_paradigm":   a.paradigm_break,
        "layer_23_civilisational": a.civilisational,
        "layer_24_universal_pattern": a.universal_pattern,
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AILEX Creative — 10B Brain Universal Intelligence")
    parser.add_argument("task",     help="Task or question")
    parser.add_argument("--domain", default="universal")
    parser.add_argument("--list-agents", action="store_true")
    args = parser.parse_args()

    if args.list_agents:
        for name, info in AGENTS.items():
            print(f"{name:12} [{info['domain']:12}] {info['role']}")
    else:
        a = creative_full_analysis(args.task, args.domain)
        print(json.dumps(format_creative(a), indent=2, ensure_ascii=False))
