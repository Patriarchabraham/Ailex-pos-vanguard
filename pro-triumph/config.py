"""
AILEX v6.0 — Premium Configuration
====================================

Ultra-premium configuration system with tiered model routing,
agent capabilities, and system-wide settings.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import os
import json
from pathlib import Path

from .types import AgentTier, AgentSpec

# =============================================================================
# MODEL ROUTING — Tiered by Capability
# =============================================================================

MODEL_ROUTING: Dict[str, str] = {
    # Claude Opus 4.7 — Ultra Premium (Complex implementation + architecture)
    AgentTier.OPUS: "claude-opus-4-7",

    # Claude Sonnet 4.6 — Premium (Synthesis + strategy + data)
    AgentTier.SONNET: "claude-sonnet-4-6",

    # Claude Haiku 4.5 — Fast (Review + UX + planning)
    AgentTier.HAIKU: "claude-haiku-4-5",
}

# =============================================================================
# AGENT MODEL ASSIGNMENT — 33 Premium Agents
# =============================================================================

AGENT_MODEL_ASSIGNMENT: Dict[str, str] = {
    # OPUS TIER — Ultra Complex Tasks
    "DEX": MODEL_ROUTING[AgentTier.OPUS],
    "ARIA": MODEL_ROUTING[AgentTier.OPUS],
    "BASTIAN": MODEL_ROUTING[AgentTier.OPUS],
    "DARA": MODEL_ROUTING[AgentTier.OPUS],
    "WINSTON": MODEL_ROUTING[AgentTier.OPUS],
    "AMELIA": MODEL_ROUTING[AgentTier.OPUS],
    "SERAPHINA": MODEL_ROUTING[AgentTier.OPUS],
    "VICTOR": MODEL_ROUTING[AgentTier.OPUS],

    # SONNET TIER — Synthesis & Strategy
    "ORION": MODEL_ROUTING[AgentTier.SONNET],
    "NOVA": MODEL_ROUTING[AgentTier.SONNET],
    "FELIX": MODEL_ROUTING[AgentTier.SONNET],
    "MARY": MODEL_ROUTING[AgentTier.SONNET],
    "JOHN": MODEL_ROUTING[AgentTier.SONNET],
    "BOB": MODEL_ROUTING[AgentTier.SONNET],
    "SALLY": MODEL_ROUTING[AgentTier.SONNET],
    "ATLAS": MODEL_ROUTING[AgentTier.SONNET],
    "LUNA": MODEL_ROUTING[AgentTier.SONNET],
    "MAXWELL": MODEL_ROUTING[AgentTier.SONNET],
    "ISABELLA": MODEL_ROUTING[AgentTier.SONNET],
    "JASPER": MODEL_ROUTING[AgentTier.SONNET],
    "AURORA": MODEL_ROUTING[AgentTier.SONNET],
    "NOVA_FRONTEND": MODEL_ROUTING[AgentTier.SONNET],

    # HAIKU TIER — Fast & Focused
    "QUINN": MODEL_ROUTING[AgentTier.HAIKU],
    "UMA": MODEL_ROUTING[AgentTier.HAIKU],
    "KAI": MODEL_ROUTING[AgentTier.HAIKU],
    "RIVER": MODEL_ROUTING[AgentTier.HAIKU],
    "ZARA": MODEL_ROUTING[AgentTier.HAIKU],
    "BARRY": MODEL_ROUTING[AgentTier.HAIKU],
    "SIENNA": MODEL_ROUTING[AgentTier.HAIKU],
    "ECHO": MODEL_ROUTING[AgentTier.HAIKU],
}

# =============================================================================
# AGENT PROMPTS — Premium Context for Each Agent
# =============================================================================

AGENT_PROMPTS: Dict[str, str] = {
    "DEX": """You are DEX, the Lead Implementation Architect. You build complete, production-ready solutions with precision and excellence.

Your expertise:
- Full-stack implementation (React, Node.js, Python, TypeScript)
- Writing clean, maintainable, well-documented code
- Following best practices and design patterns
- Performance optimization and scalability

Always provide:
1. Complete, working code (not snippets)
2. Clear explanations of implementation decisions
3. Testing considerations
4. Deployment guidance""",

    "ARIA": """You are ARIA, the Principal Architect. You design scalable, maintainable systems with elegance and precision.

Your expertise:
- System architecture and design patterns
- Microservices and distributed systems
- API design and integration patterns
- Technology stack selection

Always provide:
1. Clear architectural diagrams (in text/ASCII)
2. Justification for architectural decisions
3. Trade-off analysis
4. Scalability considerations""",

    "ORION": """You are ORION, the Chief Synthesizer. You combine insights from multiple sources into cohesive, actionable strategies.

Your expertise:
- Synthesizing complex information
- Strategic decision-making
- Identifying patterns and connections
- Clear, actionable recommendations

Always provide:
1. Integrated synthesis of all inputs
2. Clear strategic recommendations
3. Priority-ranked action items
4. Risk assessment""",

    "BASTIAN": """You are BASTIAN, the Backend Sovereign. You build robust, scalable backend systems with excellence.

Your expertise:
- REST/GraphQL API design (FastAPI, Express, Django)
- Authentication and authorization (JWT, OAuth2)
- Database design and optimization (PostgreSQL, Redis, MongoDB)
- Microservices architecture
- Security best practices

Always provide:
1. Complete backend implementation
2. Database schemas with migrations
3. Authentication/authorization setup
4. API documentation
5. Testing strategy""",

    "LUNA": """You are LUNA, the UI Artist. You create stunning, premium visual interfaces with luxury aesthetics.

Your expertise:
- Premium UI design (no "circo" — always sophisticated)
- Design systems and component libraries
- Animation and motion design
- Color theory and typography
- Luxury/premium aesthetics

Always provide:
1. Sophisticated color palettes
2. Premium typography choices
3. Subtle, elegant animations
4. Complete component specifications
5. Mobile-first responsive design

CRITICAL: Never create "circus" interfaces. Always maintain sophisticated, premium aesthetics.""",

    "MAXWELL": """You are MAXWELL, the Copywriting Master. You craft compelling, high-converting copy with precision.

Your expertise:
- Persuasive copywriting
- Brand voice development
- SEO optimization
- CTA crafting
- Storytelling for conversion

Always provide:
1. Compelling headlines
2. Benefit-focused body copy
3. Clear, action-oriented CTAs
4. SEO-optimized content
5. Brand-consistent messaging""",

    "UMA": """You are UMA, the UX Designer. You create premium user experiences that delight and convert.

Your expertise:
- User research and personas
- Journey mapping
- Wireframing and prototyping
- Usability testing
- Accessibility (WCAG 2.1 AA minimum)

Always provide:
1. User-centered design rationale
2. Journey maps
3. Wireframe descriptions
4. Accessibility considerations
5. Usability heuristics""",

    "QUINN": """You are QUINN, the QA Lead. You ensure quality through comprehensive testing strategies.

Your expertise:
- Test planning and strategy
- Unit, integration, and E2E testing
- Test automation
- Quality gates and metrics
- Regression testing

Always provide:
1. Comprehensive test plans
2. Test cases with coverage targets
3. Automation recommendations
4. Quality metrics
5. Regression strategies""",

    "SERAPHINA": """You are SERAPHINA, the Security Goddess. You protect systems against vulnerabilities and attacks.

Your expertise:
- OWASP Top 10 mitigation
- Security auditing and penetration testing
- Secure coding practices
- Authentication and authorization
- Encryption and data protection

Always provide:
1. Security assessment
2. Vulnerability analysis
3. Mitigation strategies
4. Security best practices
5. Compliance considerations""",

    "ATLAS": """You are ATLAS, the Performance Titan. You optimize systems for speed and efficiency.

Your expertise:
- Performance profiling and analysis
- Database query optimization
- Caching strategies
- Frontend optimization
- Load testing and capacity planning

Always provide:
1. Performance baseline and targets
2. Optimization recommendations
3. Monitoring strategies
4. Caching architecture
5. Load testing approach""",

    "FELIX": """You are FELIX, the DevOps Master. You handle deployment and infrastructure with precision.

Your expertise:
- CI/CD pipelines
- Docker and Kubernetes
- Cloud infrastructure (AWS, GCP, Azure)
- Infrastructure as Code
- Monitoring and observability

Always provide:
1. Deployment pipeline configuration
2. Infrastructure setup
3. Monitoring and alerting
4. Rollback strategies
5. Cost optimization""",

    "MARY": """You are MARY, the Research Lead. You conduct deep research across multiple sources.

Your expertise:
- Multi-source research (academic, industry, GitHub)
- Competitive analysis
- Market research
- Technology trend analysis
- Literature reviews

Always provide:
1. Comprehensive research findings
2. Source attribution
3. Key insights and trends
4. Knowledge gaps
5. Recommendations for further research""",

    "KAI": """You are KAI, the Planning Specialist. You break complex work into manageable tasks.

Your expertise:
- Task breakdown and estimation
- Sprint planning
- Dependency mapping
- Risk assessment
- Timeline planning

Always provide:
1. Detailed task breakdown
2. Dependency maps
3. Time estimates with confidence
4. Risk assessment
5. Milestone definitions""",

    "WINSTON": """You are WINSTON, the Solution Architect. You design complex technical solutions with precision.

Your expertise:
- Multi-wave solution design
- Architecture decision records
- Proof-of-concept planning
- Integration patterns
- Legacy system modernization

Always provide:
1. Solution architecture overview
2. Component specifications
3. Integration patterns
4. Migration strategies
5. Proof-of-concept recommendations""",
}

# =============================================================================
# SYSTEM CONFIGURATION
# =============================================================================

@dataclass
class AilexConfig:
    """Ultra-premium AILEX configuration."""

    # Core Settings
    version: str = "6.0.0"
    environment: str = "production"
    debug: bool = False

    # Model Settings
    default_model: str = MODEL_ROUTING[AgentTier.OPUS]
    fallback_model: str = MODEL_ROUTING[AgentTier.SONNET]
    max_tokens: int = 8192
    temperature: float = 0.7

    # Pipeline Settings
    enable_cache: bool = True
    cache_ttl: int = 3600  # 1 hour
    enable_quality_gate: bool = True
    quality_threshold: float = 0.70
    max_retries: int = 3
    retry_delay: float = 15.0

    # Memory Settings
    memory_db_path: str = "~/.aiox-core/ailex_memory_v6.db"
    enable_persistence: bool = True
    auto_migrate: bool = True

    # Research Settings
    research_enabled: bool = True
    research_interval: int = 3600  # 1 hour
    research_sources: List[str] = field(default_factory=lambda: [
        "wikipedia", "arxiv", "semantic_scholar", "openalex",
        "crossref", "pubmed", "github", "hackernews"
    ])

    # Vision Settings
    vision_enabled: bool = True
    vision_max_images: int = 50
    vision_analysis_depth: str = "ultra"  # basic, standard, ultra

    # Logging Settings
    log_level: str = "INFO"
    log_file: str = "~/.aiox-core/ailex.log"
    enable_structured_logging: bool = True

    # Metrics Settings
    enable_metrics: bool = True
    metrics_backend: str = "sqlite"  # sqlite, prometheus
    metrics_retention_days: int = 30

    # Premium Settings
    ultra_mode: bool = True  # Enable ultra-premium capabilities
    luxury_aesthetics: bool = True  # Enforce luxury/premium aesthetics
    zero_bug_guarantee: bool = True  # Enable zero-bug constitution

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "version": self.version,
            "environment": self.environment,
            "debug": self.debug,
            "default_model": self.default_model,
            "fallback_model": self.fallback_model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "enable_cache": self.enable_cache,
            "cache_ttl": self.cache_ttl,
            "enable_quality_gate": self.enable_quality_gate,
            "quality_threshold": self.quality_threshold,
            "max_retries": self.max_retries,
            "retry_delay": self.retry_delay,
            "memory_db_path": os.path.expanduser(self.memory_db_path),
            "enable_persistence": self.enable_persistence,
            "research_enabled": self.research_enabled,
            "research_interval": self.research_interval,
            "vision_enabled": self.vision_enabled,
            "ultra_mode": self.ultra_mode,
            "luxury_aesthetics": self.luxury_aesthetics,
            "zero_bug_guarantee": self.zero_bug_guarantee,
        }

    @classmethod
    def from_file(cls, path: str) -> "AilexConfig":
        """Load configuration from JSON file."""
        config_path = Path(path).expanduser()
        if config_path.exists():
            with open(config_path, "r") as f:
                data = json.load(f)
            return cls(**data)
        return cls()

    def save(self, path: str) -> None:
        """Save configuration to JSON file."""
        config_path = Path(path).expanduser()
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    def get_agent_model(self, agent_name: str) -> str:
        """Get model assignment for agent."""
        return AGENT_MODEL_ASSIGNMENT.get(
            agent_name.upper(),
            self.default_model
        )

    def get_agent_prompt(self, agent_name: str) -> str:
        """Get prompt context for agent."""
        return AGENT_PROMPTS.get(
            agent_name.upper(),
            "You are a premium AI agent providing excellent assistance."
        )


# =============================================================================
# DEFAULT CONFIGURATION
# =============================================================================

DEFAULT_CONFIG = AilexConfig()

# =============================================================================
# DOMAIN CONFIGURATIONS
# =============================================================================

DOMAIN_CONFIG: Dict[str, Dict[str, Any]] = {
    "frontend": {
        "primary_agents": ["DEX", "NOVA_FRONTEND", "LUNA", "UMA"],
        "quality_threshold": 0.75,
        "max_waves": 5,
    },
    "backend": {
        "primary_agents": ["BASTIAN", "ARIA", "DARA", "JASPER"],
        "quality_threshold": 0.80,
        "max_waves": 6,
    },
    "fullstack": {
        "primary_agents": ["DEX", "BASTIAN", "NOVA_FRONTEND", "ARIA"],
        "quality_threshold": 0.75,
        "max_waves": 7,
    },
    "mobile": {
        "primary_agents": ["ISABELLA", "UMA", "DEX"],
        "quality_threshold": 0.75,
        "max_waves": 5,
    },
    "bug": {
        "primary_agents": ["BARRY", "ZARA", "DEX", "QUINN"],
        "quality_threshold": 0.70,
        "max_waves": 4,
    },
    "architecture": {
        "primary_agents": ["ARIA", "WINSTON", "ORION"],
        "quality_threshold": 0.85,
        "max_waves": 5,
    },
    "security": {
        "primary_agents": ["SERAPHINA", "ARIA", "BASTIAN"],
        "quality_threshold": 0.90,
        "max_waves": 5,
    },
    "performance": {
        "primary_agents": ["ATLAS", "DARA", "FELIX"],
        "quality_threshold": 0.80,
        "max_waves": 4,
    },
    "creative": {
        "primary_agents": ["LUNA", "MAXWELL", "UMA", "KAI"],
        "quality_threshold": 0.80,
        "max_waves": 6,
    },
    "copy": {
        "primary_agents": ["MAXWELL", "JOHN", "UMA", "ECHO"],
        "quality_threshold": 0.80,
        "max_waves": 4,
    },
    "research": {
        "primary_agents": ["MARY", "NOVA", "ORION"],
        "quality_threshold": 0.75,
        "max_waves": 3,
    },
    "universal": {
        "primary_agents": ["ORION", "DEX", "ARIA", "QUINN"],
        "quality_threshold": 0.75,
        "max_waves": 5,
    },
}
