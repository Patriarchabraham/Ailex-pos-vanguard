"""
AILEX-MYTHOS v5 — types.py
Pydantic v2 BaseModels for all pipeline data structures.
"""
from __future__ import annotations

from typing import Any, List, Literal, Optional

try:
    from pydantic import BaseModel, Field, field_validator
    PYDANTIC_AVAILABLE = True
    PYDANTIC_V2 = True
except ImportError:
    from dataclasses import dataclass, field
    PYDANTIC_AVAILABLE = False
    PYDANTIC_V2 = False

Domain = Literal[
    "code", "bug", "feature", "architecture", "design",
    "deploy", "data", "strategy", "performance", "security",
    "testing", "refactor", "documentation", "mobile", "vague",
]

LoopMode  = Literal["exploration", "refinement", "precision"]
OutputFmt = Literal["full", "concise", "json", "trace_only"]

DOMAINS: List[str] = [
    "code", "bug", "feature", "architecture", "design",
    "deploy", "data", "strategy", "performance", "security",
    "testing", "refactor", "documentation", "mobile", "vague",
]


if PYDANTIC_AVAILABLE:

    class AgentResponsePayload(BaseModel):
        """Structured output from tool_use — replaces regex CONFIDENCE parsing."""
        analysis:       str
        recommendation: str
        confidence:     float = Field(ge=0.0, le=1.0)
        flags:          List[str] = []

        @field_validator("confidence")
        @classmethod
        def clamp_confidence(cls, v: float) -> float:
            return max(0.0, min(1.0, v))

    class AgentContribution(BaseModel):
        agent:      str
        loop:       int
        mode:       str
        domain:     str
        signal:     str
        confidence: float = Field(ge=0.0, le=1.0)
        flags:      List[str] = []
        weight:     float = 1.0

        @field_validator("confidence")
        @classmethod
        def clamp_confidence(cls, v: float) -> float:
            return max(0.30, min(0.97, v))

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
        domain_scores:     dict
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
        version:             str  = "5.0.0"

        def model_dict(self) -> dict:
            return self.model_dump()

else:
    from dataclasses import dataclass, field

    @dataclass
    class AgentResponsePayload:
        analysis:       str
        recommendation: str
        confidence:     float
        flags:          list = field(default_factory=list)

    @dataclass
    class AgentContribution:
        agent:      str
        loop:       int
        mode:       str
        domain:     str
        signal:     str
        confidence: float
        flags:      list = field(default_factory=list)
        weight:     float = 1.0

    @dataclass
    class LoopResult:
        loop:          int
        mode:          str
        active_agents: list
        contributions: list
        halt_prob:     float
        cumulative:    float
        quality_score: float
        conflicts:     list
        halted:        bool
        backtracked:   bool = False
        arbitration:   Optional[str] = None

    @dataclass
    class PreludeOutput:
        raw_input:         str
        target:            str
        action:            str
        domain:            str
        secondary_domains: list
        confidence:        float
        explicit:          str
        implicit:          list
        spec:              str
        ambiguity:         float
        domain_scores:     dict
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

    @dataclass
    class CodaOutput:
        status:              str
        loops_run:           int
        final_confidence:    float
        avg_quality:         float
        agents_activated:    list
        domain:              str
        secondary_domains:   list
        validation_passes:   list
        conflicts_resolved:  list
        arbitrations:        list
        impact_simulated:    bool
        digital_twin_risks:  list
        response_error_rate: float
        tokens_used:         int
        early_exit:          bool
        real_api:            bool = False
        version:             str  = "5.0.0"

        def model_dict(self) -> dict:
            from dataclasses import asdict
            return asdict(self)
