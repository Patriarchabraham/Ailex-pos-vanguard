"""
AILEX-MYTHOS v4 — Complete Cognitive AI Framework
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

What changed from v3:
  ✦ Real LLM reasoning  — Anthropic API calls per agent (claude-haiku-4-5)
  ✦ Working Memory      — capacity-limited (7±2), attention-based eviction
  ✦ Beam Search         — K=3 reasoning trajectories, prune worst at each loop
  ✦ Debate Engine       — genuine argument/counter-argument between conflicting agents
  ✦ World Model         — scans project files, tracks state across pipeline runs
  ✦ Episodic Memory     — similarity recall of past experiences injected as context
  ✦ Meta-Cognition      — ORION detects circular reasoning, drift, inconsistency
  ✦ Global Workspace    — shared representation all agents read/write (Baars 1988)
  ✦ Hierarchical Loops  — conceptual → architectural → component → implementation → verification
  ✦ Re-entrant Verification — Coda failures re-enter Recurrent Core (max 2 cycles)
  ✦ Compute-Optimal     — budget allocation: f(domain_difficulty × ambiguity × secondary_domains)
  ✦ Causal Patterns     — known root-cause library injected into reasoning
  ✦ Cross-Loop Consistency — detect contradictions between loop conclusions
  ✦ Reward Tracking     — predicted vs. actual quality, updates router weights over time
"""

from .pipeline  import AILEXMythosPipeline
from .config    import MythosCognitiveConfig, VERSION
from .types     import HiddenState, BeamState, CodaOutput, PipelineResult, Domain
from .prelude   import PreludeOutput

__all__ = [
    "AILEXMythosPipeline",
    "MythosCognitiveConfig",
    "VERSION",
    "PreludeOutput",
    "HiddenState",
    "BeamState",
    "CodaOutput",
    "PipelineResult",
    "Domain",
]
