"""
AILEX-MYTHOS v6 — types.py
Pydantic v2 types — extends v5 with neural layer output and critique results.
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

Domain   = Literal["code","bug","feature","architecture","design","deploy","data",
                   "strategy","performance","security","testing","refactor",
                   "documentation","mobile","vague"]
LoopMode = Literal["exploration","refinement","precision"]
DOMAINS: List[str] = list(Domain.__args__)  # type: ignore


class AgentResponsePayload(BaseModel):
    analysis:       str
    recommendation: str
    confidence:     float = Field(ge=0.0, le=1.0)
    flags:          List[str] = []

    @field_validator("confidence")
    @classmethod
    def clamp(cls, v: float) -> float:
        return max(0.0, min(1.0, v))


class AgentContribution(BaseModel):
    agent:       str
    loop:        int
    mode:        str
    domain:      str
    signal:      str
    confidence:  float = Field(ge=0.0, le=1.0)
    flags:       List[str] = []
    weight:      float = 1.0
    specialists: List["AgentContribution"] = []  # sub-specialist outputs

    @field_validator("confidence")
    @classmethod
    def clamp(cls, v: float) -> float:
        return max(0.30, min(0.97, v))

    model_config = {"arbitrary_types_allowed": True}


class LoopResult(BaseModel):
    loop:          int
    mode:          str
    active_agents: List[str]
    contributions: List[AgentContribution]
    halt_prob:     float
    cumulative:    float
    quality_score: float
    conflicts:     List[Any]
    halted:        bool
    backtracked:   bool = False
    arbitration:   Optional[str] = None
    neural_insights: Dict[str, Any] = {}   # v6: neural layer outputs per loop

    model_config = {"arbitrary_types_allowed": True}


class PreludeOutput(BaseModel):
    raw_input:         str
    target:            str
    action:            str
    domain:            str
    secondary_domains: List[str]
    confidence:        float
    explicit:          str
    implicit:          List[str]
    spec:              str
    ambiguity:         float
    domain_scores:     Dict[str, float]
    detected_lang:     str

    def to_embedding(self) -> dict:
        return {
            "target":            self.target,
            "action":            self.action,
            "domain":            self.domain,
            "secondary_domains": ",".join(self.secondary_domains),
            "confidence":        self.confidence,
            "spec":              self.spec,
            "implicit_count":    float(len(self.implicit)),
            "ambiguity":         self.ambiguity,
            "lang":              self.detected_lang,
        }


class CritiqueResult(BaseModel):
    """Output of CHAOS constitutional critic."""
    violated_principle: int = 0           # 1-5, 0 = none
    flaw:               str = ""
    severity:           str = "NONE"      # CRITICAL | MAJOR | MINOR | NONE
    confidence:         float = 0.0
    triggered_revision: bool = False
    revised_synthesis:  Optional[str] = None
    rounds_taken:       int = 1


class CodaOutput(BaseModel):
    status:              str
    loops_run:           int
    final_confidence:    float
    avg_quality:         float
    agents_activated:    List[str]
    domain:              str
    secondary_domains:   List[str]
    validation_passes:   List[str]
    conflicts_resolved:  List[Any]
    arbitrations:        List[str]
    impact_simulated:    bool
    digital_twin_risks:  List[str]
    response_error_rate: float
    tokens_used:         int
    early_exit:          bool
    real_api:            bool = False
    version:             str  = "6.0.0"
    critique:            Optional[CritiqueResult] = None   # v6: CHAOS result
    specialists_run:     int = 0                           # v6: total specialist calls
    neural_layers_used:  List[str] = []                    # v6: active neural layers

    def model_dict(self) -> dict:
        return self.model_dump()


AgentContribution.model_rebuild()
