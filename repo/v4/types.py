"""v4 — All data types"""
from __future__ import annotations
import math
import time
from dataclasses import dataclass, field
from typing import Literal, Optional

Domain    = Literal["code","bug","feature","architecture","design","deploy",
                    "data","strategy","performance","security","testing",
                    "refactor","documentation","mobile","vague"]
LoopMode  = Literal["conceptual","scope","architectural","component","implementation","verification"]
LoopPhase = Literal["exploration","refinement","precision"]


# ── Abstraction levels per loop progress ──────────────────────────────────────
def abstraction_level(loop: int, max_loops: int) -> LoopMode:
    p = loop / max(max_loops, 1)
    if p < 0.15: return "conceptual"
    if p < 0.30: return "scope"
    if p < 0.50: return "architectural"
    if p < 0.70: return "component"
    if p < 0.85: return "implementation"
    return "verification"


def loop_phase(loop: int, max_loops: int) -> LoopPhase:
    p = loop / max(max_loops, 1)
    if p < 0.33: return "exploration"
    if p < 0.67: return "refinement"
    return "precision"


# ── Agent contribution ─────────────────────────────────────────────────────────
@dataclass
class AgentContribution:
    agent:            str
    loop:             int
    phase:            LoopPhase
    abstraction:      LoopMode
    domain:           str
    reasoning:        str      # actual LLM-generated reasoning (not a template)
    confidence:       float    # agent's self-assessed confidence 0–1
    key_insight:      str      # one-line summary of the main insight
    risks:            list[str]
    flags:            list[str]
    weight:           float    = 1.0
    tokens_used:      int      = 0
    llm_generated:    bool     = False  # True = real LLM call, False = simulated


# ── Debate ─────────────────────────────────────────────────────────────────────
@dataclass
class DebateExchange:
    round_n:         int
    agent_a:         str
    agent_b:         str
    a_argument:      str
    b_rebuttal:      str
    a_counter:       str
    orion_synthesis: str
    resolution:      str       # agreed position after debate


# ── Working Memory ─────────────────────────────────────────────────────────────
@dataclass
class MemoryItem:
    key:        str
    content:    dict
    relevance:  float   = 1.0
    loop:       int     = 0
    agent:      str     = ""
    created_at: float   = field(default_factory=time.time)


class WorkingMemory:
    """
    Capacity-limited memory (Miller's 7±2).
    Attention-based eviction: least relevant item is removed when capacity exceeded.
    """
    def __init__(self, capacity: int = 7):
        self.capacity = capacity
        self.items: list[MemoryItem] = []

    def store(self, key: str, content: dict, loop: int, agent: str,
              current_domain: str) -> None:
        item = MemoryItem(key=key, content=content, loop=loop, agent=agent)
        # Evict if at capacity
        if len(self.items) >= self.capacity:
            scored = [(self._attention(i, loop, current_domain), i) for i in self.items]
            scored.sort(key=lambda x: x[0])
            self.items.remove(scored[0][1])  # evict lowest attention
        # Update if key exists
        existing = next((i for i in self.items if i.key == key), None)
        if existing:
            self.items.remove(existing)
        self.items.append(item)

    def recall(self, query_keys: list[str], current_loop: int, domain: str,
               top_k: int = 4) -> list[MemoryItem]:
        if not self.items:
            return []
        scored = [
            (self._attention(i, current_loop, domain, query_keys), i)
            for i in self.items
        ]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in scored[:top_k]]

    def _attention(self, item: MemoryItem, current_loop: int, domain: str,
                   query_keys: list[str] = None) -> float:
        recency   = 1.0 / (1.0 + max(0, current_loop - item.loop))
        relevance = item.content.get("confidence", 0.5)
        domain_match = 1.0 if item.content.get("domain") == domain else 0.6
        key_match = 1.2 if (query_keys and item.key in query_keys) else 1.0
        return recency * 0.25 + relevance * 0.40 + domain_match * 0.25 * key_match

    def to_context_str(self) -> str:
        if not self.items:
            return "(working memory empty)"
        parts = []
        for item in self.items:
            insight = item.content.get("key_insight", item.content.get("signal", ""))
            parts.append(f"[{item.agent} T={item.loop}] {insight}")
        return " | ".join(parts)

    @property
    def size(self) -> int:
        return len(self.items)


# ── Global Workspace (Baars 1988) ──────────────────────────────────────────────
@dataclass
class GlobalWorkspace:
    """
    Shared representation accessible to all agents.
    Only ORION writes to it (based on consensus).
    All agents can read it to align their contributions.
    """
    current_best_understanding: str = ""
    consensus_points:           list[str] = field(default_factory=list)
    open_questions:             list[str] = field(default_factory=list)
    resolved_conflicts:         list[str] = field(default_factory=list)
    last_updated_loop:          int = 0

    def update(self, understanding: str, consensus: list[str],
               questions: list[str], loop: int) -> None:
        self.current_best_understanding = understanding
        self.consensus_points           = consensus[:5]
        self.open_questions             = questions[:3]
        self.last_updated_loop          = loop

    def to_context_str(self) -> str:
        parts = []
        if self.current_best_understanding:
            parts.append(f"BEST UNDERSTANDING: {self.current_best_understanding}")
        if self.consensus_points:
            parts.append(f"CONSENSUS: {'; '.join(self.consensus_points[:3])}")
        if self.open_questions:
            parts.append(f"OPEN QUESTIONS: {'; '.join(self.open_questions[:2])}")
        return " | ".join(parts) if parts else "(workspace empty)"


# ── Meta-Cognition Report ──────────────────────────────────────────────────────
@dataclass
class MetaCognitionReport:
    loop:               int
    circular_detected:  bool
    drift_detected:     bool
    inconsistencies:    list[str]
    unexplored_aspects: list[str]
    recommendation:     str   # "continue" | "reframe" | "halt" | "expand_scope"
    confidence_trend:   str   # "rising" | "stable" | "falling"
    llm_generated:      bool  = False


# ── Hidden State ───────────────────────────────────────────────────────────────
@dataclass
class HiddenState:
    embedding:          dict
    prelude_ambiguity:  float = 0.0
    domain:             str   = "vague"
    working_memory:     WorkingMemory = field(default_factory=lambda: WorkingMemory(7))
    workspace:          GlobalWorkspace = field(default_factory=GlobalWorkspace)
    confidence:         float = 0.0
    remainder:          float = 1.0
    loop_depth:         int   = 0
    loop_history:       list  = field(default_factory=list)
    debates:            list[DebateExchange] = field(default_factory=list)
    meta_reports:       list[MetaCognitionReport] = field(default_factory=list)
    consistency_flags:  list[str] = field(default_factory=list)
    _ema_quality:       float = 0.0
    _ema_alpha:         float = 0.4
    token_budget_used:  int   = 0
    circuit_failures:   dict  = field(default_factory=dict)
    reentry_count:      int   = 0   # re-entrant verification cycle count

    @staticmethod
    def rms_norm(values: list[float], eps: float = 1e-6) -> list[float]:
        if not values: return []
        rms = math.sqrt(sum(v * v for v in values) / len(values) + eps)
        return [v / rms for v in values]

    def update(self, loop_result, remainder: float, tokens: int = 0) -> None:
        from .types import LoopResult  # avoid circular
        r: LoopResult = loop_result
        # Store contributions in working memory
        for c in r.contributions:
            self.working_memory.store(
                key=c.agent, loop=r.loop, agent=c.agent,
                current_domain=self.domain,
                content={
                    "reasoning":   c.reasoning,
                    "key_insight": c.key_insight,
                    "confidence":  c.confidence,
                    "domain":      self.domain,
                    "signal":      c.key_insight,
                }
            )
        raw = [c.confidence for c in r.contributions]
        if raw:
            normed     = self.rms_norm(raw)
            loop_conf  = sum(normed) / len(normed)
        else:
            loop_conf  = 0.0
        # Quality-adjusted halt
        quality_boost  = (loop_conf - 0.5) * 0.08
        eff_halt       = max(0.0, min(0.92, r.halt_prob + quality_boost))
        self.confidence = self.confidence + remainder * eff_halt
        self.remainder  = remainder * (1.0 - eff_halt)
        self.loop_depth = r.loop
        self.loop_history.append(r)
        self.token_budget_used += tokens
        # EMA quality
        self._ema_quality = (
            r.quality_score if self.loop_depth == 1
            else self._ema_alpha * r.quality_score + (1 - self._ema_alpha) * self._ema_quality
        )

    @property
    def avg_quality(self) -> float:
        return self._ema_quality

    @property
    def quality_regressing(self) -> bool:
        if len(self.loop_history) < 2:
            return False
        return (self.loop_history[-1].quality_score
                < self.loop_history[-2].quality_score - 0.05)

    def is_circuit_open(self, agent: str, threshold: int = 3) -> bool:
        return self.circuit_failures.get(agent, 0) >= threshold

    def record_failure(self, agent: str) -> None:
        self.circuit_failures[agent] = self.circuit_failures.get(agent, 0) + 1

    @property
    def recent_insights(self) -> list[str]:
        items = self.working_memory.recall([], self.loop_depth, self.domain, top_k=5)
        return [i.content.get("key_insight", "") for i in items if i.content.get("key_insight")]


# ── Beam State ─────────────────────────────────────────────────────────────────
@dataclass
class BeamState:
    beam_id:     int
    h:           HiddenState
    score:       float = 0.0    # cumulative beam quality score
    active:      bool  = True

    def update_score(self, loop_quality: float, loop: int) -> None:
        decay = 0.9 ** (loop - 1)  # earlier loops matter less
        self.score = self.score * (1 - decay) + loop_quality * decay


# ── Loop Result ────────────────────────────────────────────────────────────────
@dataclass
class LoopResult:
    loop:           int
    phase:          LoopPhase
    abstraction:    LoopMode
    active_agents:  list[str]
    contributions:  list[AgentContribution]
    halt_prob:      float
    cumulative:     float
    quality_score:  float
    conflicts:      list[tuple[str, str]]
    halted:         bool
    backtracked:    bool = False
    debate:         Optional[DebateExchange] = None
    meta:           Optional[MetaCognitionReport] = None
    workspace_state: str = ""


# ── Coda Output ────────────────────────────────────────────────────────────────
@dataclass
class CodaOutput:
    status:             str
    loops_run:          int
    reentry_cycles:     int
    final_confidence:   float
    avg_quality:        float
    agents_activated:   list[str]
    domain:             str
    secondary_domains:  list[str]
    validation_passes:  list[str]
    validation_results: dict[str, bool]
    conflicts_resolved: list[tuple[str, str]]
    debate_summaries:   list[str]
    meta_summary:       str
    workspace_final:    str
    digital_twin_risks: list[str]
    response_error_rate: float
    tokens_used:        int
    early_exit:         bool
    version:            str = "4.0.0"
    consistency_flags:  list[str] = field(default_factory=list)


# ── Full Pipeline Result ───────────────────────────────────────────────────────
@dataclass
class PipelineResult:
    prelude:  object  # PreludeOutput
    beam_winner: BeamState
    coda:     CodaOutput
    all_beams: list[BeamState]
    total_time_s: float = 0.0
