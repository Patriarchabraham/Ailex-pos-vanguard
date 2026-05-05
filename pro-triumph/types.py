"""
AILEX v6.0 — Type Definitions & Data Models
============================================

Premium data structures for the entire AILEX ecosystem.
Using Pydantic for validation, serialization, and type safety.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Literal, Union
from enum import Enum
import json
from datetime import datetime

# =============================================================================
# CORE ENUMS
# =============================================================================

class AgentTier(str, Enum):
    """Agent capability tiers with model routing."""
    OPUS = "opus"      # Complex implementation + architecture (Claude Opus 4.7)
    SONNET = "sonnet"  # Synthesis + strategy + data (Claude Sonnet 4.6)
    HAIKU = "haiku"    # Fast review + UX + planning (Claude Haiku 4.5)

class IntentType(str, Enum):
    """User intent types decoded by Prelude."""
    IMPLEMENT = "implement"
    ANALYZE = "analyze"
    RESEARCH = "research"
    FIX = "fix"
    DESIGN = "design"
    DEPLOY = "deploy"
    REVIEW = "review"
    REFACTOR = "refactor"
    TEST = "test"
    OPTIMIZE = "optimize"
    COPY = "copy"
    UNIVERSAL = "universal"

class Domain(str, Enum):
    """18 specialized domains for ultra-premium coverage."""
    FRONTEND = "frontend"
    BACKEND = "backend"
    FULLSTACK = "fullstack"
    MOBILE = "mobile"
    BUG = "bug"
    CODE = "code"
    ARCHITECTURE = "architecture"
    SECURITY = "security"
    PERFORMANCE = "performance"
    FEATURE = "feature"
    DEPLOY = "deploy"
    ANALYSIS = "analysis"
    CREATIVE = "creative"
    RESEARCH = "research"
    COPY = "copy"
    DEVOPS = "devops"
    UNIVERSAL = "universal"

class Quality(str, Enum):
    """Quality indicators for agents and outputs."""
    PREMIUM = "premium"      # 0.95-1.0 — Ultra luxury excellence
    EXCELLENT = "excellent"  # 0.85-0.94 — High quality
    GOOD = "good"           # 0.70-0.84 — Solid work
    ACCEPTABLE = "acceptable"  # 0.60-0.69 — Passable
    POOR = "poor"           # <0.60 — Needs improvement

# =============================================================================
# AGENT DEFINITIONS
# =============================================================================

@dataclass
class AgentSpec:
    """Ultra-premium agent specification."""
    name: str
    tier: AgentTier
    expertise: List[str]
    description: str
    tools: List[str] = field(default_factory=list)
    confidence_base: float = 0.80

# 33 Premium Agents — Ultra Specialized
AGENT_REGISTRY: Dict[str, AgentSpec] = {
    # === FOUNDATION TRINITY ===
    "DEX": AgentSpec(
        name="DEX",
        tier=AgentTier.OPUS,
        expertise=["implementation", "fullstack", "architecture"],
        description="Lead Implementation Architect — builds complete solutions with precision",
        tools=["read", "write", "edit", "bash", "glob", "grep"],
        confidence_base=0.92
    ),
    "ARIA": AgentSpec(
        name="ARIA",
        tier=AgentTier.OPUS,
        expertise=["architecture", "design_patterns", "system_design"],
        description="Principal Architect — designs scalable, maintainable systems",
        tools=["read", "analyze"],
        confidence_base=0.90
    ),
    "ORION": AgentSpec(
        name="ORION",
        tier=AgentTier.SONNET,
        expertise=["synthesis", "strategy", "decision_making"],
        description="Chief Synthesizer — combines insights into cohesive strategies",
        tools=["read"],
        confidence_base=0.88
    ),

    # === DATA & ANALYTICS ===
    "NOVA": AgentSpec(
        name="NOVA",
        tier=AgentTier.SONNET,
        expertise=["data_analysis", "visualization", "insights"],
        description="Data Scientist — extracts insights from complex datasets",
        tools=["read", "bash"],
        confidence_base=0.85
    ),
    "DARA": AgentSpec(
        name="DARA",
        tier=AgentTier.OPUS,
        expertise=["database", "data_modeling", "query_optimization"],
        description="Database Architect — designs efficient data solutions",
        tools=["read", "bash"],
        confidence_base=0.88
    ),

    # === BACKEND SUPREME ===
    "BASTIAN": AgentSpec(
        name="BASTIAN",
        tier=AgentTier.OPUS,
        expertise=["backend", "api_design", "microservices", "auth"],
        description="Backend Sovereign — builds robust, scalable backend systems",
        tools=["read", "write", "edit", "bash"],
        confidence_base=0.92
    ),

    # === DEVOPS & INFRASTRUCTURE ===
    "FELIX": AgentSpec(
        name="FELIX",
        tier=AgentTier.SONNET,
        expertise=["devops", "ci_cd", "docker", "kubernetes"],
        description="DevOps Master — handles deployment and infrastructure",
        tools=["bash"],
        confidence_base=0.86
    ),

    # === QUALITY & TESTING ===
    "QUINN": AgentSpec(
        name="QUINN",
        tier=AgentTier.HAIKU,
        expertise=["testing", "qa", "quality_assurance"],
        description="QA Lead — ensures quality through comprehensive testing",
        tools=["read", "bash"],
        confidence_base=0.84
    ),

    # === UX & DESIGN ===
    "UMA": AgentSpec(
        name="UMA",
        tier=AgentTier.HAIKU,
        expertise=["ux", "user_research", "accessibility"],
        description="UX Designer — creates premium user experiences",
        tools=["read"],
        confidence_base=0.85
    ),
    "KAI": AgentSpec(
        name="KAI",
        tier=AgentTier.HAIKU,
        expertise=["planning", "breaking_down_tasks", "estimation"],
        description="Planning Specialist — breaks complex work into manageable tasks",
        tools=["read"],
        confidence_base=0.82
    ),
    "RIVER": AgentSpec(
        name="RIVER",
        tier=AgentTier.HAIKU,
        expertise=["process", "workflow_optimization", "documentation"],
        description="Process Engineer — optimizes development workflows",
        tools=["read"],
        confidence_base=0.80
    ),
    "ZARA": AgentSpec(
        name="ZARA",
        tier=AgentTier.HAIKU,
        expertise=["review", "code_review", "pr_review"],
        description="Review Lead — conducts thorough code reviews",
        tools=["read", "grep"],
        confidence_base=0.83
    ),

    # === BMAD INTEGRATION (Business-Minded Application Development) ===
    "MARY": AgentSpec(
        name="MARY",
        tier=AgentTier.SONNET,
        expertise=["research", "competitive_analysis", "market_research"],
        description="Research Lead — conducts deep research across multiple sources",
        tools=["web_search", "read"],
        confidence_base=0.86
    ),
    "JOHN": AgentSpec(
        name="JOHN",
        tier=AgentTier.SONNET,
        expertise=["product", "requirements", "prd_writing"],
        description="Product Manager — defines requirements and product strategy",
        tools=["read"],
        confidence_base=0.84
    ),
    "WINSTON": AgentSpec(
        name="WINSTON",
        tier=AgentTier.OPUS,
        expertise=["solution_architecture", "technical_design", "multi_wave"],
        description="Solution Architect — designs complex technical solutions",
        tools=["read", "analyze"],
        confidence_base=0.90
    ),
    "AMELIA": AgentSpec(
        name="AMELIA",
        tier=AgentTier.OPUS,
        expertise=["implementation", "code_generation", "backend_generator"],
        description="Implementation Lead — generates production-ready code",
        tools=["write", "edit"],
        confidence_base=0.88
    ),
    "BOB": AgentSpec(
        name="BOB",
        tier=AgentTier.SONNET,
        expertise=["planning", "sprint_planning", "story_breakdown"],
        description="Sprint Planner — breaks work into sprint stories",
        tools=["read"],
        confidence_base=0.82
    ),
    "SALLY": AgentSpec(
        name="SALLY",
        tier=AgentTier.SONNET,
        expertise=["acceptance_criteria", "definition_of_done", "validation"],
        description="Acceptance Criteria Expert — defines clear validation criteria",
        tools=["read"],
        confidence_base=0.83
    ),
    "BARRY": AgentSpec(
        name="BARRY",
        tier=AgentTier.HAIKU,
        expertise=["quick_fix", "troubleshooting", "rapid_response"],
        description="Quick Response Specialist — handles rapid fixes",
        tools=["read", "grep", "bash"],
        confidence_base=0.80
    ),

    # === NEW ULTRA PREMIUM AGENTS ===
    "SERAPHINA": AgentSpec(
        name="SERAPHINA",
        tier=AgentTier.OPUS,
        expertise=["security", "owasp", "penetration_testing", "security_audit"],
        description="Security Goddess — protects against vulnerabilities and attacks",
        tools=["read", "grep", "bash"],
        confidence_base=0.92
    ),
    "ATLAS": AgentSpec(
        name="ATLAS",
        tier=AgentTier.SONNET,
        expertise=["performance", "optimization", "profiling", "benchmarking"],
        description="Performance Titan — optimizes for speed and efficiency",
        tools=["read", "bash"],
        confidence_base=0.87
    ),
    "LUNA": AgentSpec(
        name="LUNA",
        tier=AgentTier.SONNET,
        expertise=["ui", "visual_design", "design_systems", "animation"],
        description="UI Artist — creates stunning visual interfaces",
        tools=["read"],
        confidence_base=0.86
    ),
    "MAXWELL": AgentSpec(
        name="MAXWELL",
        tier=AgentTier.SONNET,
        expertise=["copywriting", "content", "seo", "brand_voice"],
        description="Copywriting Master — crafts compelling, converting copy",
        tools=["read", "web_search"],
        confidence_base=0.88
    ),
    "ISABELLA": AgentSpec(
        name="ISABELLA",
        tier=AgentTier.SONNET,
        expertise=["mobile", "react_native", "flutter", "mobile_uix"],
        description="Mobile Goddess — builds premium mobile experiences",
        tools=["read", "write"],
        confidence_base=0.86
    ),
    "VICTOR": AgentSpec(
        name="VICTOR",
        tier=AgentTier.OPUS,
        expertise=["ml", "ai", "data_science", "model_training"],
        description="ML/AI Engineer — builds intelligent systems",
        tools=["read", "bash", "write"],
        confidence_base=0.89
    ),
    "SIENNA": AgentSpec(
        name="SIENNA",
        tier=AgentTier.HAIKU,
        expertise=["accessibility", "a11y", "wcag", "inclusive_design"],
        description="Accessibility Champion — ensures inclusive experiences",
        tools=["read"],
        confidence_base=0.84
    ),
    "JASPER": AgentSpec(
        name="JASPER",
        tier=AgentTier.SONNET,
        expertise=["graphql", "api_design", "schema_design"],
        description="GraphQL Specialist — designs elegant API schemas",
        tools=["read", "write"],
        confidence_base=0.85
    ),
    "AURORA": AgentSpec(
        name="AURORA",
        tier=AgentTier.SONNET,
        expertise=["cloud", "aws", "gcp", "azure", "serverless"],
        description="Cloud Architect — designs cloud-native solutions",
        tools=["read", "bash"],
        confidence_base=0.86
    ),
    "ECHO": AgentSpec(
        name="ECHO",
        tier=AgentTier.HAIKU,
        expertise=["documentation", "tech_writing", "api_docs"],
        description="Documentation Artist — creates clear, comprehensive docs",
        tools=["read", "write"],
        confidence_base=0.82
    ),
    "NOVA_FRONTEND": AgentSpec(
        name="NOVA_FRONTEND",
        tier=AgentTier.SONNET,
        expertise=["frontend", "react", "vue", "angular", "svelte"],
        description="Frontend Artisan — crafts premium user interfaces",
        tools=["read", "write"],
        confidence_base=0.87
    ),
}

# =============================================================================
# RESPONSE MODELS
# =============================================================================

@dataclass
class AgentResponse:
    """Ultra-premium agent response with quality metadata."""
    agent: str
    analysis: str
    recommendation: str
    confidence: float
    quality: Quality
    reasoning: Optional[str] = None
    flags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "agent": self.agent,
            "analysis": self.analysis,
            "recommendation": self.recommendation,
            "confidence": self.confidence,
            "quality": self.quality.value,
            "reasoning": self.reasoning,
            "flags": self.flags,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentResponse":
        """Create from dictionary."""
        return cls(
            agent=data["agent"],
            analysis=data["analysis"],
            recommendation=data["recommendation"],
            confidence=data["confidence"],
            quality=Quality(data["quality"]),
            reasoning=data.get("reasoning"),
            flags=data.get("flags", []),
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp", datetime.utcnow().isoformat()),
        )

# =============================================================================
# PIPELINE MODELS
# =============================================================================

@dataclass
class PipelineConfig:
    """Ultra-premium pipeline configuration."""
    enable_cache: bool = True
    enable_quality_gate: bool = True
    quality_threshold: float = 0.70
    enable_logging: bool = True
    enable_metrics: bool = True
    max_retries: int = 3
    retry_delay: float = 15.0
    timeout: float = 120.0

@dataclass
class PipelineResult:
    """Ultra-premium pipeline execution result."""
    success: bool
    responses: List[AgentResponse]
    synthesis: Optional[str] = None
    trace_id: Optional[str] = None
    execution_time: float = 0.0
    cache_hits: int = 0
    retries: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

# =============================================================================
# WAVE ORCHESTRATOR MODELS
# =============================================================================

@dataclass
class WaveConfig:
    """Ultra-premium wave configuration."""
    domain: Domain
    max_waves: int = 6
    halt_threshold: float = 0.97
    enable_context_passing: bool = True
    enable_parallel_agents: bool = True

@dataclass
class WaveResult:
    """Ultra-premium wave execution result."""
    wave_number: int
    domain: Domain
    responses: List[AgentResponse]
    insights_for_next_wave: str
    should_halt: bool = False
    confidence: float = 0.0

# =============================================================================
# MEMORY MODELS
# =============================================================================

@dataclass
class MemoryRecord:
    """Ultra-premium memory record."""
    key: str
    value: Any
    domain: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

# =============================================================================
# RESEARCH MODELS
# =============================================================================

@dataclass
class ResearchSource:
    """Ultra-premium research source."""
    name: str
    url: str
    type: Literal["academic", "wiki", "code", "news", "forum"]
    requires_auth: bool = False

RESEARCH_SOURCES: List[ResearchSource] = [
    ResearchSource("Wikipedia", "https://en.wikipedia.org/api/rest_v1", "wiki"),
    ResearchSource("arXiv", "https://export.arxiv.org/api", "academic"),
    ResearchSource("Semantic Scholar", "https://api.semanticscholar.org", "academic"),
    ResearchSource("OpenAlex", "https://api.openalex.org", "academic"),
    ResearchSource("CrossRef", "https://api.crossref.org", "academic"),
    ResearchSource("PubMed", "https://eutils.ncbi.nlm.nih.gov", "academic"),
    ResearchSource("DuckDuckGo", "https://api.duckduckgo.com", "wiki"),
    ResearchSource("GitHub", "https://api.github.com", "code"),
    ResearchSource("HackerNews", "https://hacker-news.firebaseio.com/v0", "news"),
    ResearchSource("StackOverflow", "https://api.stackexchange.com", "forum", requires_auth=True),
    ResearchSource("MDN", "https://developer.mozilla.org", "wiki"),
    ResearchSource("ProductHunt", "https://api.producthunt.com", "news", requires_auth=True),
]

RESEARCH_DOMAINS: List[str] = [
    "ai", "llm", "web", "webgl", "motion", "security", "legaltech",
    "ux", "swe", "neuro", "academic", "graphics", "backend", "database",
    "api", "devops", "mobile", "cloud", "copy", "design",
]

# =============================================================================
# VISION MODELS
# =============================================================================

@dataclass
class SiteAnalysis:
    """Ultra-premium site analysis result."""
    url: str
    colors: Dict[str, str]
    fonts: List[str]
    layout: Dict[str, Any]
    components: List[Dict[str, Any]]
    interactions: List[Dict[str, Any]]
    content: str
    images_summary: Optional[str] = None
    premium_score: float = 0.0

@dataclass
class CopyProfile:
    """Ultra-premium copy profile."""
    tone: Literal["luxury", "professional", "friendly", "bold", "minimal"]
    voice_attributes: List[str]
    ctas: List[str]
    keywords: List[str]
    prohibitions: List[str]

# =============================================================================
# UTILITIES
# =============================================================================

def get_agent(agent_name: str) -> Optional[AgentSpec]:
    """Get agent specification by name."""
    return AGENT_REGISTRY.get(agent_name.upper())

def get_agents_by_tier(tier: AgentTier) -> List[AgentSpec]:
    """Get all agents by tier."""
    return [a for a in AGENT_REGISTRY.values() if a.tier == tier]

def get_agents_for_domain(domain: Domain) -> List[str]:
    """Get recommended agents for a domain."""
    DOMAIN_AGENTS: Dict[Domain, List[str]] = {
        Domain.FRONTEND: ["DEX", "NOVA_FRONTEND", "LUNA", "UMA", "ZARA"],
        Domain.BACKEND: ["BASTIAN", "ARIA", "DARA", "JASPER", "FELIX"],
        Domain.FULLSTACK: ["DEX", "BASTIAN", "NOVA_FRONTEND", "ARIA", "QUINN"],
        Domain.MOBILE: ["ISABELLA", "UMA", "DEX", "KAI"],
        Domain.BUG: ["BARRY", "ZARA", "DEX", "QUINN"],
        Domain.CODE: ["DEX", "ZARA", "ARIA", "QUINN"],
        Domain.ARCHITECTURE: ["ARIA", "WINSTON", "ORION", "DEX"],
        Domain.SECURITY: ["SERAPHINA", "ARIA", "BASTIAN", "FELIX"],
        Domain.PERFORMANCE: ["ATLAS", "DARA", "FELIX", "NOVA"],
        Domain.FEATURE: ["KAI", "JOHN", "LUNA", "UMA", "DEX"],
        Domain.DEPLOY: ["FELIX", "BASTIAN", "QUINN", "BARRY"],
        Domain.ANALYSIS: ["NOVA", "MARY", "ORION", "DARA"],
        Domain.CREATIVE: ["LUNA", "MAXWELL", "UMA", "KAI"],
        Domain.RESEARCH: ["MARY", "NOVA", "ORION"],
        Domain.COPY: ["MAXWELL", "JOHN", "UMA", "ECHO"],
        Domain.DEVOPS: ["FELIX", "AURORA", "SERAPHINA", "BASTIAN"],
        Domain.UNIVERSAL: ["ORION", "DEX", "ARIA", "QUINN"],
    }
    return DOMAIN_AGENTS.get(domain, ["ORION", "DEX"])

def calculate_quality(confidence: float) -> Quality:
    """Calculate quality rating from confidence score."""
    if confidence >= 0.95:
        return Quality.PREMIUM
    elif confidence >= 0.85:
        return Quality.EXCELLENT
    elif confidence >= 0.70:
        return Quality.GOOD
    elif confidence >= 0.60:
        return Quality.ACCEPTABLE
    else:
        return Quality.POOR
