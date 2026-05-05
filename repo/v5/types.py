"""v5 — All data types + ExecutionPlan + StructuredOutput + CostTracker + StreamEvent"""
from __future__ import annotations
import math
import time
from dataclasses import dataclass, field
from typing import Any, Literal, Optional

Domain    = Literal["code","bug","feature","architecture","design","deploy",
                    "data","strategy","performance","security","testing",
                    "refactor","documentation","mobile","vague"]
LoopMode  = Literal["conceptual","scope","architectural","component","implementation","verification"]
LoopPhase = Literal["exploration","refinement","precision"]
BeamStrategy = Literal["primary","secondary","adversarial"]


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


# ── Cost Tracking (FIX-15) ────────────────────────────────────────────────────
@dataclass
class CostTracker:
    """Tracks token usage and estimates USD cost per model."""
    input_tokens:  int = 0
    output_tokens: int = 0
    cache_created: int = 0   # tokens written to cache (FIX-6)
    cache_read:    int = 0   # tokens read from cache (FIX-6)
    calls:         int = 0

    # Pricing per million tokens (USD) as of 2026
    _rates: dict = field(default_factory=lambda: {
        "claude-haiku-4-5-20251001": {"input": 0.80, "output": 4.00,
                                       "cache_write": 1.00, "cache_read": 0.08},
        "claude-sonnet-4-6":         {"input": 3.00, "output": 15.00,
                                       "cache_write": 3.75, "cache_read": 0.30},
    })

    def record(self, model: str, inp: int, out: int,
               cache_c: int = 0, cache_r: int = 0) -> None:
        self.input_tokens  += inp
        self.output_tokens += out
        self.cache_created += cache_c
        self.cache_read    += cache_r
        self.calls         += 1

    def cost_usd(self, model: str) -> float:
        rates = self._rates.get(model, {"input": 3.0, "output": 15.0,
                                         "cache_write": 3.75, "cache_read": 0.30})
        return (
            self.input_tokens  * rates["input"]        / 1_000_000 +
            self.output_tokens * rates["output"]       / 1_000_000 +
            self.cache_created * rates["cache_write"]  / 1_000_000 +
            self.cache_read    * rates["cache_read"]   / 1_000_000
        )

    def summary(self, model: str) -> str:
        return (f"Tokens: {self.input_tokens}in/{self.output_tokens}out "
                f"cache: {self.cache_created}created/{self.cache_read}read "
                f"calls: {self.calls}  "
                f"est. cost: ${self.cost_usd(model):.4f}")


# ── Execution Plan (FIX-5) ────────────────────────────────────────────────────
@dataclass
class ExecutionStep:
    step:        int
    action:      Literal["edit_file","create_file","delete_file","run_command","verify","research"]
    target:      str           # file path or command
    description: str
    rationale:   str
    agent:       str           # which agent recommended this
    risk:        str
    effort:      Literal["trivial","small","medium","large"]
    depends_on:  list[int] = field(default_factory=list)


@dataclass
class ExecutionPlan:
    steps:            list[ExecutionStep]
    critical_path:    list[int]    # step numbers on critical path
    rollback_plan:    str
    success_criteria: list[str]
    tests_required:   list[str]
    estimated_total:  str          # "2h", "30min", etc.
    confidence:       float

    def as_json(self) -> dict:
        return {
            "steps": [
                {"step": s.step, "action": s.action, "target": s.target,
                 "description": s.description, "agent": s.agent,
                 "risk": s.risk, "effort": s.effort}
                for s in self.steps
            ],
            "critical_path": self.critical_path,
            "rollback_plan": self.rollback_plan,
            "success_criteria": self.success_criteria,
            "tests_required": self.tests_required,
            "estimated_total": self.estimated_total,
            "confidence": self.confidence,
        }

    def __str__(self) -> str:
        lines = [f"EXECUTION PLAN ({len(self.steps)} steps, est. {self.estimated_total})"]
        for s in self.steps:
            dep = f" [after {s.depends_on}]" if s.depends_on else ""
            lines.append(f"  {s.step:02d}. [{s.action.upper():12s}] {s.target}: {s.description}{dep}")
            if s.risk:
                lines.append(f"      ⚠ {s.risk}")
        lines.append(f"\nROLLBACK: {self.rollback_plan}")
        lines.append(f"SUCCESS:  {' / '.join(self.success_criteria[:3])}")
        return "\n".join(lines)


# ── Streaming Events (FIX-11) ─────────────────────────────────────────────────
@dataclass
class StreamEvent:
    type:      str   # "prelude"|"loop_start"|"loop_contribution"|"loop_end"|
                     # "debate"|"meta"|"workspace"|"coda"|"plan"|"done"|"error"
    loop:      int   = 0
    agent:     str   = ""
    data:      Any   = None
    timestamp: float = field(default_factory=time.time)


# ── Conversation Turn (FIX-12) ────────────────────────────────────────────────
@dataclass
class ConversationTurn:
    role:      Literal["user","assistant"]
    content:   str
    domain:    str   = "vague"
    timestamp: float = field(default_factory=time.time)


# ── Insight Quality (FIX-9) ──────────────────────────────────────────────────
def insight_quality_score(insight: str, domain: str,
                           existing_insights: list[str]) -> float:
    """Score insight by specificity + actionability + novelty."""
    if not insight:
        return 0.0

    # Specificity: longer + technical terms = more specific
    words = insight.split()
    specificity = min(1.0, len(words) / 20.0)
    technical   = sum(1 for w in words if len(w) > 8 or w[0].isupper()) / max(len(words), 1)
    specificity = specificity * 0.6 + technical * 0.4

    # Actionability: imperative verbs + concrete targets
    action_verbs = {"use","add","remove","replace","refactor","implement","create",
                    "avoid","check","validate","ensure","migrate","apply","configure"}
    actionable   = any(w.lower() in action_verbs for w in words[:5])

    # Novelty: different from existing insights (FIX-9)
    if not existing_insights:
        novelty = 1.0
    else:
        overlaps = [_jaccard(insight.lower(), e.lower()) for e in existing_insights]
        novelty  = 1.0 - max(overlaps, default=0.0)

    return (specificity * 0.35 + float(actionable) * 0.35 + novelty * 0.30)


def _jaccard(a: str, b: str) -> float:
    sa = set(a.split())
    sb = set(b.split())
    return len(sa & sb) / max(len(sa | sb), 1)


# ── Bayesian Confidence (FIX-8) ──────────────────────────────────────────────
def bayesian_combine(confidences: list[float], weights: list[float]) -> float:
    """Bayesian combination via log-odds — better than weighted average."""
    if not confidences:
        return 0.5
    log_odds = sum(
        w * math.log((c + 1e-9) / (1 - c + 1e-9))
        for c, w in zip(confidences, weights)
        if 0 < c < 1
    )
    return 1.0 / (1.0 + math.exp(-log_odds))


# ── Agent Contribution ─────────────────────────────────────────────────────────
@dataclass
class AgentContribution:
    agent:         str
    loop:          int
    phase:         LoopPhase
    abstraction:   LoopMode
    domain:        str
    reasoning:     str
    confidence:    float
    key_insight:   str
    insight_quality: float = 0.0   # FIX-9
    risks:         list[str] = field(default_factory=list)
    flags:         list[str] = field(default_factory=list)
    weight:        float     = 1.0
    tokens_used:   int       = 0
    llm_generated: bool      = False
    tool_outputs:  list[str] = field(default_factory=list)   # FIX-14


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
    resolution:      str


# ── Working Memory ─────────────────────────────────────────────────────────────
@dataclass
class MemoryItem:
    key:        str
    content:    dict
    loop:       int     = 0
    agent:      str     = ""
    created_at: float   = field(default_factory=time.time)


class WorkingMemory:
    """Capacity-limited (Miller 7±2), attention-based eviction.
    FIX-16: attention now considers current_loop contributions too."""
    def __init__(self, capacity: int = 7):
        self.capacity = capacity
        self.items:   list[MemoryItem] = []
        self._current_loop_agents: set[str] = set()  # FIX-16

    def set_current_agents(self, agents: list[str]) -> None:
        """FIX-16: inform WM about current loop's active agents."""
        self._current_loop_agents = set(agents)

    def store(self, key: str, content: dict, loop: int, agent: str,
              current_domain: str) -> None:
        item = MemoryItem(key=key, content=content, loop=loop, agent=agent)
        if len(self.items) >= self.capacity:
            scored = [(self._attention(i, loop, current_domain), i) for i in self.items]
            scored.sort(key=lambda x: x[0])
            self.items.remove(scored[0][1])
        existing = next((i for i in self.items if i.key == key), None)
        if existing:
            self.items.remove(existing)
        self.items.append(item)

    def recall(self, query_keys: list[str], current_loop: int,
               domain: str, top_k: int = 4) -> list[MemoryItem]:
        if not self.items:
            return []
        scored = [(self._attention(i, current_loop, domain, query_keys), i)
                  for i in self.items]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in scored[:top_k]]

    def _attention(self, item: MemoryItem, current_loop: int,
                   domain: str, query_keys: list[str] = None) -> float:
        recency      = 1.0 / (1.0 + max(0, current_loop - item.loop))
        quality      = item.content.get("confidence", 0.5)
        domain_match = 1.0 if item.content.get("domain") == domain else 0.6
        key_boost    = 1.2 if (query_keys and item.key in query_keys) else 1.0
        # FIX-16: boost items from agents active in current loop
        active_boost = 1.15 if item.agent in self._current_loop_agents else 1.0
        return recency * 0.25 + quality * 0.40 + domain_match * 0.25 * key_boost * active_boost

    def to_context_str(self) -> str:
        if not self.items:
            return "(working memory empty)"
        parts = []
        for item in sorted(self.items, key=lambda i: i.loop, reverse=True):
            insight = item.content.get("key_insight", item.content.get("signal", ""))[:60]
            q = item.content.get("insight_quality", 0)
            parts.append(f"[{item.agent} T={item.loop} q={q:.2f}] {insight}")
        return " | ".join(parts)

    @property
    def size(self) -> int:
        return len(self.items)


# ── Global Workspace ──────────────────────────────────────────────────────────
@dataclass
class GlobalWorkspace:
    current_best:    str = ""
    consensus:       list[str] = field(default_factory=list)
    open_questions:  list[str] = field(default_factory=list)
    resolved:        list[str] = field(default_factory=list)
    trace:           list[dict] = field(default_factory=list)   # FIX-20
    last_loop:       int = 0

    def update(self, understanding: str, consensus: list[str],
               questions: list[str], loop: int) -> None:
        # FIX-20: append to trace before overwriting
        self.trace.append({
            "loop": loop, "prev_understanding": self.current_best,
            "new_understanding": understanding,
            "delta": understanding[:80] if understanding != self.current_best else "(no change)",
        })
        self.current_best   = understanding
        self.consensus      = consensus[:5]
        self.open_questions = questions[:3]
        self.last_loop      = loop

    def diff(self, loop_a: int, loop_b: int) -> str:
        """FIX-20: show what changed between two loop snapshots."""
        snap_a = next((t for t in self.trace if t["loop"] == loop_a), None)
        snap_b = next((t for t in self.trace if t["loop"] == loop_b), None)
        if not snap_a or not snap_b:
            return "Trace not available"
        return f"T={loop_a}: {snap_a['new_understanding'][:60]}\nT={loop_b}: {snap_b['new_understanding'][:60]}"

    def to_context_str(self) -> str:
        if not self.current_best:
            return "(workspace empty)"
        parts = [f"UNDERSTANDING: {self.current_best[:100]}"]
        if self.consensus:
            parts.append(f"CONSENSUS: {'; '.join(self.consensus[:2])}")
        if self.open_questions:
            parts.append(f"OPEN: {self.open_questions[0]}")
        return " | ".join(parts)


# ── Meta-Cognition ─────────────────────────────────────────────────────────────
@dataclass
class MetaCognitionReport:
    loop:              int
    circular:          bool
    drift:             bool
    inconsistencies:   list[str]
    unexplored:        list[str]
    recommendation:    str
    confidence_trend:  str
    curve_nudge:       float = 0.0   # FIX-19: how much to nudge domain curve
    llm_generated:     bool  = False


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
    beam_strategy:  BeamStrategy = "primary"
    backtracked:    bool = False
    debate:         Optional[DebateExchange] = None
    meta:           Optional[MetaCognitionReport] = None
    workspace_snap: str = ""
    tool_results:   list[str] = field(default_factory=list)   # FIX-14


# ── Hidden State ──────────────────────────────────────────────────────────────
@dataclass
class HiddenState:
    embedding:         dict
    prelude_ambiguity: float = 0.0
    domain:            str   = "vague"
    beam_strategy:     BeamStrategy = "primary"
    working_memory:    WorkingMemory = field(default_factory=lambda: WorkingMemory(7))
    workspace:         GlobalWorkspace = field(default_factory=GlobalWorkspace)
    confidence:        float = 0.0
    remainder:         float = 1.0
    loop_depth:        int   = 0
    loop_history:      list  = field(default_factory=list)
    debates:           list  = field(default_factory=list)
    meta_reports:      list  = field(default_factory=list)
    consistency_flags: list  = field(default_factory=list)
    _ema_quality:      float = 0.0
    _ema_alpha:        float = 0.4
    token_budget_used: int   = 0
    circuit_failures:  dict  = field(default_factory=dict)
    reentry_count:     int   = 0
    feedback_received: list  = field(default_factory=list)   # FIX-13

    @staticmethod
    def rms_norm(values: list[float], eps: float = 1e-6) -> list[float]:
        if not values: return []
        rms = math.sqrt(sum(v * v for v in values) / len(values) + eps)
        return [v / rms for v in values]

    def update(self, result: LoopResult, remainder: float, tokens: int = 0) -> None:
        existing_insights = [i.content.get("key_insight","") for i in self.working_memory.items]
        for c in result.contributions:
            c.insight_quality = insight_quality_score(c.key_insight, self.domain, existing_insights)
            self.working_memory.store(
                key=c.agent, loop=result.loop, agent=c.agent,
                current_domain=self.domain,
                content={"reasoning": c.reasoning, "key_insight": c.key_insight,
                         "confidence": c.confidence, "domain": self.domain,
                         "insight_quality": c.insight_quality,
                         "tool_outputs": c.tool_outputs},
            )
        raw   = [c.confidence for c in result.contributions]
        wts   = [c.weight for c in result.contributions]
        # FIX-8: Bayesian combination instead of simple average
        loop_conf     = bayesian_combine(raw, wts) if raw else 0.5
        quality_boost = (loop_conf - 0.5) * 0.08
        eff_halt      = max(0.0, min(0.92, result.halt_prob + quality_boost))
        self.confidence  = self.confidence + remainder * eff_halt
        self.remainder   = remainder * (1.0 - eff_halt)
        self.loop_depth  = result.loop
        self.loop_history.append(result)
        self.token_budget_used += tokens
        self._ema_quality = (
            result.quality_score if self.loop_depth == 1
            else self._ema_alpha * result.quality_score + (1 - self._ema_alpha) * self._ema_quality
        )

    @property
    def avg_quality(self) -> float: return self._ema_quality

    @property
    def quality_regressing(self) -> bool:
        if len(self.loop_history) < 2: return False
        return self.loop_history[-1].quality_score < self.loop_history[-2].quality_score - 0.05

    def is_circuit_open(self, agent: str, threshold: int = 3) -> bool:
        return self.circuit_failures.get(agent, 0) >= threshold

    def record_failure(self, agent: str) -> None:
        self.circuit_failures[agent] = self.circuit_failures.get(agent, 0) + 1

    @property
    def recent_insights(self) -> list[str]:
        items = self.working_memory.recall([], self.loop_depth, self.domain, top_k=7)
        return [i.content.get("key_insight","") for i in items if i.content.get("key_insight")]

    def apply_feedback(self, outcome: str, quality_delta: float) -> None:
        """FIX-13: record execution outcome for episodic learning."""
        self.feedback_received.append({
            "outcome": outcome, "quality_delta": quality_delta,
            "loop_depth": self.loop_depth, "timestamp": time.time(),
        })


# ── Beam State ─────────────────────────────────────────────────────────────────
@dataclass
class BeamState:
    beam_id:   int
    strategy:  BeamStrategy
    h:         HiddenState
    score:     float = 0.0
    active:    bool  = True

    def update_score(self, quality: float, loop: int) -> None:
        decay = 0.9 ** (loop - 1)
        self.score = self.score * (1 - decay) + quality * decay


# ── Structured Output (FIX-18) ────────────────────────────────────────────────
@dataclass
class StructuredOutput:
    summary:          str
    key_decisions:    list[str]
    open_questions:   list[str]
    risks:            list[str]
    execution_plan:   Optional[ExecutionPlan]
    confidence:       float
    domain:           str
    version:          str = "5.0.0"

    def as_json(self) -> dict:
        return {
            "version": self.version,
            "domain": self.domain,
            "summary": self.summary,
            "key_decisions": self.key_decisions,
            "open_questions": self.open_questions,
            "risks": self.risks,
            "confidence": self.confidence,
            "execution_plan": self.execution_plan.as_json() if self.execution_plan else None,
        }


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
    cost_summary:       str
    early_exit:         bool
    consistency_flags:  list[str]
    structured:         Optional[StructuredOutput] = None
    version:            str = "5.0.0"


# ── Pipeline Result ────────────────────────────────────────────────────────────
@dataclass
class PipelineResult:
    prelude:     Any        # PreludeOutput
    beam_winner: BeamState
    coda:        CodaOutput
    all_beams:   list[BeamState]
    total_time_s: float = 0.0
    ab_comparison: Optional[dict] = None   # FIX-17
