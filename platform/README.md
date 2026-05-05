<div align="center">

# ⚡ AILEX Platform

**The Complete AI Platform for Software Engineering**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Claude](https://img.shields.io/badge/Claude-Opus%204.7-orange)](https://anthropic.com)
[![Modules](https://img.shields.io/badge/Modules-65%2B-purple)](docs/)
[![Agents](https://img.shields.io/badge/Agents-33%2B∞-red)](docs/modules/v6/agents.md)
[![Neural Layers](https://img.shields.io/badge/Neural%20Layers-17-green)](docs/neuroscience.md)
[![Android](https://img.shields.io/badge/Android-Termux-yellow)](docs/INSTALL.md)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

*33+ agents · 17 neuroscience layers · 65+ modules · Runs on tablet*

[Install](#install) • [Quick Start](#quick-start) • [Modules](#modules) • [Docs](docs/) • [Examples](#examples)

</div>

---

## What is AILEX?

AILEX is a **complete AI platform for software engineering** — from raw idea to deployed code. It thinks with 33 specialist agents in parallel, grounds itself in 17 neuroscience layers from peer-reviewed research, generates full websites, writes and tests code autonomously, and runs on an Android tablet.

```
Any request
    │
    ▼
[PRD Generator]    → Understands completely: goals, user stories, requirements
    │
    ▼
[Squad Generator]  → Assembles the right team (8 blueprints + infinite custom)
    │
    ▼
[Multi-depth Core] → 33 agents × 17 neuro layers × N recursive levels
    │
    ▼
[CHAOS Critic]     → Constitutional review: 5 principles, 3 revision rounds
    │
    ▼
Complete solution: code, tests, docs, PR, images, websites, videos
```

---

## Install

```bash
git clone https://github.com/Patriarchabraham/ailex-platform.git
cd ailex-platform
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
```

**Termux (Android tablet):**
```bash
pkg update && pkg install python rust git python-pillow -y
pip install -r requirements.txt
```

**Docker:**
```bash
cd deploy && cp .env.example .env  # add your keys
docker-compose run --rm ailex-pilot ask "fix broken login"
```

> No API key? All modules run in **demo mode** automatically.

---

## Quick Start

### CLI — ask anything
```bash
python -m ailex_pilot.cli ask "fix the broken authentication"
python -m ailex_pilot.cli ask "add rate limiting" --commit
python -m ailex_pilot.cli ask "redesign auth for HIPAA" --domain architecture
```

### Use @-directives for precise context
```bash
python -m ailex_pilot.cli ask "fix bug in @file src/auth.py — check @git"
python -m ailex_pilot.cli ask "based on @url https://api.example.com/docs"
python -m ailex_pilot.cli ask "apply our @kb auth patterns"
```

### Web UI
```bash
pip install fastapi uvicorn
python -m ailex_web.app   # → http://localhost:8080
```

### TUI (tablet-optimised)
```bash
pip install textual
python -m ailex_pilot.tui
```

### Interactive shell
```bash
python -m ailex_pilot.cli shell
# Tab-complete, history, @-directives, /commands
```

---

## Examples

### Fix a bug
```bash
python -m ailex_pilot.cli ask "fix the broken login — users get 401 after 10 minutes"
```

### Generate a complete multi-page website
```bash
python -m ailex_vision.cli site "Imperial Foundation intergovernmental"
# → ~/ailex_vision/sites/imperial_foundation/
#   index.html, about.html, services.html, contact.html
#   shared.css (design system), shared.js (interactions)
```

### Generate image
```bash
python -m ailex_vision.cli generate "professional logo, dark theme, minimal"
```

### Generate video
```bash
python -m ailex_vision.cli video "product demo, smooth animation, 8 seconds"
```

### Autonomous task queue
```python
from ailex_pilot import TaskQueue, PilotPipeline
pilot = PilotPipeline()
queue = TaskQueue()
t1 = queue.add("Fix auth",  "fix broken login", domain="bug")
t2 = queue.add("Add tests", "write tests for auth", depends_on=[t1])
queue.run_all(pilot)
```

### Infinite pipeline (PRD → Squad → Multi-depth)
```python
from ailex_mythos_v6.infinite_pipeline import InfinitePipeline
pipe   = InfinitePipeline()
result = pipe.run("migrate from JWT to session-based auth with Redis")
print(result.prd.user_stories)   # auto-generated PRD
print(result.squad.name)         # "Architecture Council"
print(result.final_output)       # synthesis
```

### Omniscient prompt engineering
```bash
python -m ailex_pilot.prompt_master_cli craft "fix broken login" --technique tree_of_thought
python -m ailex_pilot.prompt_master_cli synthesise "why do distributed systems fail" --domain software_engineering
python -m ailex_pilot.prompt_master_cli ontology --domain mathematics
python -m ailex_pilot.prompt_master_cli terminology --domain prompt_engineering
```

---

## Modules

### 🧠 ailex_mythos_v6 — Reasoning Engine (28 modules)

The core intelligence layer.

| Module | Description |
|--------|-------------|
| `agents.py` | 33 specialist agents + hierarchical teams (lead + 2 specialists) |
| `neural_layers.py` | L9-L16: Hippocampal · ACC · Cerebellar · DMN · Dopamine · ToM · Predictive · Insular |
| `neural_efficiency.py` | Haier: prune weak agents, early consensus halt |
| `integration_layer.py` | P-FIT (Jung & Haier 2007): parietal+frontal stream synthesis |
| `working_memory.py` | Baddeley WM: active forgetting, rehearsal, cross-reinforcement |
| `default_mode.py` | Raichle DMN: spontaneous cross-domain insight |
| `attentional_gate.py` | Kahneman: 4-stage signal filter |
| `neural_complexity.py` | Tononi IIT: Φ (phi), small-world index |
| `apdof.py` | Bernstein DOF: adaptive degrees of freedom, Shannon entropy |
| `neural_depth_intensity.py` | Weiler/Craik: 4 processing layers, intensity scaling |
| `neural_connectivity.py` | Sporns/Friston: hubs, rich-club, info flow |
| `constitutional_critic.py` | CHAOS: 5 principles, 3-round revision loop |
| `squad_generator.py` | 8 squad blueprints + custom via Claude |
| `agent_factory.py` | Dynamic agent creation for unknown domains |
| `multi_depth.py` | N-level hierarchy, recursive depth expansion |
| `infinite_pipeline.py` | PRD → Squad → MultiDepth — no capability ceiling |
| `ollama_backend.py` | Local models: Llama3, Mistral — zero cost |

### 🛠️ ailex_pilot — Production Co-Pilot (42 modules)

| Category | Modules |
|----------|---------|
| **Core** | PilotPipeline, ProjectReader, CodeExecutor, ConversationMemory |
| **Code Analysis** | ASTAnalyzer, ComplexityAnalyzer, SemanticCodeSearch, DependencyGraph |
| **Security** | SecurityScanner (SAST + 13 secret patterns + CVE) |
| **Quality** | TDDLoop, CodeQualityGate (pylint/tsc/eslint), SelfImprover, ABTesting |
| **Autonomy** | TaskQueue, LongHorizonPlanner, WorkflowGraph, ActionBlocks, MultiHypothesis |
| **Context** | DirectiveProcessor (@file @git @url), PromptLibrary (12 templates), ConfigLoader |
| **Prompt Master** | OntologyEngine, TerminologyMaster, ContextEngineer, HarnessEngineer, OmniscientSynthesiser |
| **Git** | GitIntegration, AutoPRReviewer |
| **Memory** | SmartCache, FeedbackLoop, KnowledgeBase, MemoryCompressor, FineTuneExporter |
| **Interface** | AILEXShell, TUI, StreamingOutput, FuzzySearch, FileWatcher, Scheduler |
| **Infra** | ProactiveMonitor, Notifier, Telemetry, ProviderRegistry, RetryManager |
| **Data** | DocumentAnalyzer (PDF/DOCX), DatabaseAssistant (NL→SQL), Plugins |

### 👁️ ailex_vision — Visual Intelligence (13 modules)

| Module | Description |
|--------|-------------|
| `SiteArchitect` | Multi-page sites: plan → shared CSS/JS → one page per Claude call |
| `ClaudeDesign` | HTML/React/SVG/pitch decks via Claude Opus 4.7 |
| `WebCapture` | Fetch any website: HTML, CSS, images, colors, tech stack |
| `VisualAnalyzer` | Claude Vision: style, mood, issues, improvement prompts |
| `ImageCraft` | Generate/alter/upscale images (Flux, SDXL via Replicate) |
| `VideoCraft` | Generate/animate videos (Wan 2.1, LTX via Replicate) |
| `DesignToCode` | Screenshot/mockup → HTML/React via Claude Vision |
| `DiagramGenerator` | Architecture/ERD/flowcharts (Mermaid.js HTML) |
| `AccessibilityAuditor` | WCAG 2.1 automated audit, score/100 |
| `DesignSystemExtractor` | Extract design tokens → JSON + CSS vars |
| `BrowserCapture` | Playwright real screenshots |

### 🔌 ailex_integrations

| Module | Description |
|--------|-------------|
| `telegram_bot.py` | Full Telegram bot — AILEX on mobile |
| `slack_bot.py` | Slack bot with slash commands |
| `voice.py` | Whisper transcription + TTS voice loop |
| `iac.py` | Terraform, Dockerfile, K8s, GitHub Actions from description |

### 🌐 ailex_web

FastAPI web interface — dark theme, no npm/build step required.

---

## 17 Neuroscience Layers

AILEX v6 implements 17 layers from peer-reviewed research:

| Layer | Science | What it does |
|-------|---------|-------------|
| L9 Hippocampal | O'Keefe & Moser Nobel 2014 | Episodic pattern retrieval from SQLite |
| L10 ACC | Bush et al. 2000 | Conflict detection before routing |
| L11 Cerebellar | Wolpert 1998 | Forward cascade simulation |
| L12 DMN | Raichle 2001 | Alternative problem framings |
| L13 Dopamine | Schultz 1997 | Reward-calibrated agent weighting |
| L14 ToM | Premack & Woodruff 1978 | ORION knowledge gap detection |
| L15 Predictive | Friston 2010 | Root cause vs symptom |
| L16 Insular | Craig 2009 | Dynamic ACT threshold |
| Neural Efficiency | Haier et al. | Prune weak agents — less compute = smarter |
| P-FIT | Jung & Haier 2007 | Parietal+frontal stream integration |
| Working Memory | Baddeley, Engle | Active forgetting, rehearsal, capacity |
| Default Mode | Raichle 2001 | Spontaneous cross-domain insight |
| Attentional Gate | Kahneman | 4-stage: relevance, confidence, novelty, quality |
| Neural Complexity Φ | Tononi IIT 2004 | Integrated information measurement |
| APDOF | Bernstein 1967 | Adaptive degrees of freedom |
| NDI | Weiler 2022, Craik 1972 | 4 processing layers with intensity |
| Connectivity | Sporns 2011, Friston 1994 | Hubs, rich-club, info flow optimisation |

See [docs/neuroscience.md](docs/neuroscience.md) for full reference.

---

## Configuration (.ailex.yml)

```yaml
ailex:
  pipeline:
    max_loops: 16
    use_chaos_critic: true
    use_neural_layers: true
    use_hierarchical_teams: true
  models:
    session_budget: 10.0
  git:
    auto_commit: false
  approval:
    mode: auto   # auto | interactive | callback
```

---

## API Keys

| Key | Purpose | Required |
|-----|---------|---------|
| `ANTHROPIC_API_KEY` | All AI agents | Yes (or demo mode) |
| `REPLICATE_API_TOKEN` | Image + video generation | For vision |
| `TELEGRAM_BOT_TOKEN` | Telegram bot | Optional |
| `SLACK_BOT_TOKEN` | Slack bot | Optional |

---

## Requirements

```
anthropic>=0.49.0    pydantic>=2.0.0    mcp>=1.9.0    rich>=13.0.0
requests>=2.28.0     beautifulsoup4>=4.12    replicate>=0.25.0
fastapi>=0.100.0     uvicorn>=0.23.0
```

Optional: `textual` · `sentence-transformers` · `opentelemetry-sdk` · `playwright` · `whisper` · `pyttsx3`

---

## Documentation

| Document | Description |
|----------|-------------|
| [docs/INSTALL.md](docs/INSTALL.md) | Linux, macOS, Termux, Docker |
| [docs/QUICKSTART.md](docs/QUICKSTART.md) | 5-minute guide |
| [docs/neuroscience.md](docs/neuroscience.md) | 17 neuroscience layers + 21 papers |
| [docs/agents.md](docs/agents.md) | All 33 agents reference |
| [docs/architecture.md](docs/architecture.md) | Pipeline deep-dive |
| [docs/pilot.md](docs/pilot.md) | Production co-pilot guide |
| [docs/vision.md](docs/vision.md) | Visual intelligence guide |
| [docs/constitutional_critic.md](docs/constitutional_critic.md) | CHAOS critic |
| [docs/mcp.md](docs/mcp.md) | MCP server integration |
| [docs/FAQ.md](docs/FAQ.md) | Common questions |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | Version history |
| [docs/modules/](docs/modules/) | Module-by-module reference |

---

## License

MIT © Patriarchabraham
