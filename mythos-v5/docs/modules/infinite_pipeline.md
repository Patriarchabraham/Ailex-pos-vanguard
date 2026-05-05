# Infinite Pipeline — PRD + Squad + Multi-depth + Agent Factory

The infinite pipeline chains 4 systems for unlimited capacity growth.

## Architecture

```
Request
  │
  ▼ [1] PRDGenerator
  Understands completely: user stories, technical requirements, metrics
  │
  ▼ [2] SquadGenerator
  Assembles purpose-built team from 8 blueprints (or custom via Claude)
  │
  ▼ [3] AgentFactory
  Creates new specialist agents for domains never seen before
  │
  ▼ [4] MultiDepthOrchestrator
  Executes at N levels: coordinator → leads → specialists → micro-specialists
  Depth adapts to complexity — no ceiling
  │
  ▼ InfinitePipeline (orchestrates all 4)
```

---

## PRDGenerator

```python
from ailex_pilot.prd_generator import PRDGenerator
import anthropic

gen = PRDGenerator(client=anthropic.Anthropic())
prd = gen.generate(
    request="Add OAuth2 login with Google and GitHub",
    depth="full",   # minimal | standard | full
)

print(gen.format(prd))
# PRD: Add OAuth2 login  v1.0 [Draft]
# GOALS:
#   ✓ Support Google and GitHub OAuth2
#   ✓ Preserve existing password login
# USER STORIES (3):
#   [P0] US-001: authenticate via Google so I can access the app
# TECHNICAL REQS (6):
#   [frontend  ] FR-001: OAuth2 button components [M]
#   [backend   ] BR-001: OAuth2 callback handler  [L]
#   [security  ] SR-001: Token validation and CSRF [M]

# Convert to squad execution brief
brief = gen.to_squad_brief(prd)
```

---

## SquadGenerator

8 pre-built blueprints + custom composition.

```python
from ailex_mythos_v6.squad_generator import SquadGenerator

gen   = SquadGenerator(client=anthropic.Anthropic())
squad = gen.compose(
    mission="Add OAuth2 login with Google",
    domain="feature",
    prd=prd,
    custom=False,   # True = ask Claude to design custom squad
)

print(gen.format_squad(squad))
# Squad: Feature Squad  [abc12345]
# Mission: Add OAuth2 login...
# Protocol: Define → Design → Implement → Review → Ship
# Roles:
#   🟢 [lead       ] NOVA   — product scope and user value
#   🔵 [specialist ] DEX    — implementation approach
#   🔵 [specialist ] ARIA   — architecture and design
#   🟡 [reviewer   ] QUINN  — quality and test coverage
#   🟢 [synthesizer] ORION  — unified recommendation
```

**8 blueprints:** `feature_squad` · `bug_squad` · `architecture_squad` · `security_squad` · `data_squad` · `devops_squad` · `strategy_squad` · `research_squad`

---

## AgentFactory

Create new specialist agents for ANY domain.

```python
from ailex_mythos_v6.agent_factory import AgentFactory
import anthropic

factory = AgentFactory(client=anthropic.Anthropic())

# Create new agent for unknown domain
agent = factory.synthesize("graphql", tier="sonnet")
print(f"Created: {agent.name} ({agent.tier})")  # GRIX (sonnet)

# Create sub-specialist from existing agent
spec = factory.synthesize_specialist(
    parent_agent="DEX",
    specialization="GraphQL resolvers and N+1 optimization",
)
print(f"Specialist: {spec.name}")  # DEX-GRAPHQL_RE

# Get or create (reuses if domain already has agent)
agent = factory.get_or_create("kubernetes", context="We use K8s on GCP")

# List all created agents
print(factory.list_agents())
# Dynamic Agents Registry (3):
#   [sonnet] GRIX       domains=graphql
#   [haiku ] DEX-GRAPHQL_RE domains=graphql resolvers
#   [sonnet] KUBE       domains=kubernetes
```

All agents are **automatically injected** into `AGENT_PERSONAS` and `DOMAIN_AFFINITY` — available to the next pipeline call without restart.

---

## MultiDepthOrchestrator

N-level hierarchy that spawns deeper as needed.

```python
from ailex_mythos_v6.multi_depth import MultiDepthOrchestrator, AgentNode
from ailex_mythos_v6.agent_factory import AgentFactory
import anthropic

client    = anthropic.AsyncAnthropic()
factory   = AgentFactory(client=anthropic.Anthropic())
orchestrator = MultiDepthOrchestrator(
    client=client,
    agent_factory=factory,
    max_depth=4,
    conf_threshold=0.88,
)

import asyncio
result = asyncio.run(orchestrator.execute(
    request="redesign auth for HIPAA compliance",
    domain="architecture",
    squad=squad,
))

print(f"Confidence: {result.confidence:.0%}")
print(f"Nodes: {result.total_nodes}")
print(f"Max depth reached: {result.max_depth}")
print(orchestrator.format_tree(result.tree))
# [L0] ORION (97%): redesign auth for HIPAA...
#   [L1] ARIA  (91%): architectural assessment...
#     [L2] ARIA-STRUCT (89%): module boundaries...
#       [L3] ARCH_HIPAA (85%): HIPAA-specific requirements...
#   [L1] DEX   (88%): implementation approach...
#     [L2] DEX-IMPL (84%): code patterns...
```

Depth adapts: if L1 confidence < 0.88 → spawn L2 specialists.
If L2 still < 0.88 and max_depth allows → AgentFactory creates L3 micro-specialists.

---

## InfinitePipeline (Full Flow)

```python
from ailex_mythos_v6.infinite_pipeline import InfinitePipeline

pipe = InfinitePipeline(
    max_depth=4,
    demo=False,   # True = no API calls
)

result = pipe.run(
    request="migrate from monolith to microservices",
    domain="architecture",
    generate_prd=True,
    custom_squad=False,
    verbose=True,
)

print(pipe.format_result(result))

# Access all components
print(result.prd.goals)
print(result.squad.name)
print(result.depth_result.max_depth)
print(result.new_agents_created)
print(result.confidence)
print(result.final_output)
```

**Output structure:**
```
InfiniteResult:
  request:     "migrate from monolith..."
  prd:         PRD with 12 user stories, 18 requirements
  squad:       Architecture Council (7 roles)
  depth_result: DepthResult — 4 levels, 23 nodes
  final_output: ORION synthesis (post-CHAOS revision)
  confidence:  0.97
  total_tokens: 48,230
  duration_s:   94.3
  agents_used:  ["ARIA","DEX","TITAN","ATLAS","NEXUS","CHAOS","ORION","KUBE","MICRO_SVC"]
  depth_reached: 3
  new_agents_created: 2  ← AgentFactory created KUBE + MICRO_SVC
```
