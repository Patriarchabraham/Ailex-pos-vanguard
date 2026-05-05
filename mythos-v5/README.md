<div align="center">

# ⚡ AILEX

**Complete AI Platform for Software Engineering**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-green)](https://docs.pydantic.dev)
[![Claude](https://img.shields.io/badge/Claude-Opus%204.7-orange)](https://anthropic.com)
[![Modules](https://img.shields.io/badge/Modules-60%2B-purple)](docs/)
[![Tests](https://img.shields.io/badge/Tests-200%2B-brightgreen)](docs/testing.md)
[![Termux](https://img.shields.io/badge/Termux-Android-yellow)](docs/INSTALL.md)

*33 agents · 8 neural layers · 60+ modules · Runs on tablet*

</div>

---

## What is AILEX?

AILEX is a **complete AI platform for software engineering** built in 5 layers:

| Layer | Description |
|-------|-------------|
| **v6 Engine** | 33 specialist agents (Opus/Sonnet/Haiku), 8 neural layers, CHAOS critic, ACT |
| **Pilot v5** | 42 modules: autonomous tasks, code analysis, git, security, TUI, TDD loop |
| **Vision v4** | 13 modules: web capture, image/video generation, Claude Design, multi-page sites |
| **Integrations** | Telegram, Slack, VS Code, GitHub Actions, Voice, IaC |
| **Web UI** | FastAPI dark interface, no build step required |

---

## Quick Install

```bash
git clone https://github.com/Patriarchabraham/ailex-mythos-v5.git
cd ailex-mythos-v5
pip install -r requirements_v5.txt
export ANTHROPIC_API_KEY=sk-ant-...

# v6 demo (no API key needed)
python -m ailex_mythos_v6.cli --demo "fix broken login"

# Interactive shell
python -m ailex_pilot.cli ask "fix the broken auth"

# Web UI
python -m ailex_web.app

# Generate multi-page website
python -m ailex_vision.cli site "my company website"
```

> **No API key?** All modules run in demo mode automatically.
> **Tablet/Android?** Fully supported via Termux — see [INSTALL.md](docs/INSTALL.md).

---

## Module Overview

### 🧠 ailex_mythos_v6 — Reasoning Engine

```
Input → PRELUDE → RECURRENT CORE (T loops, ACT) → CHAOS → CODA → Output
```

| Module | Description |
|--------|-------------|
| `config.py` | 33 agent model tiers, domain curves, dynamic routing |
| `agents.py` | 33 agents + hierarchical teams (lead + 2 specialists) |
| `prelude.py` | Multilingual NLP: EN/PT/IT/ES/FR intent decoding |
| `routing.py` | MoERouter, ConflictDetector, HaltingUnit, HiddenState |
| `neural_layers.py` | L9 Hippocampal → L16 Insular (8 neuroscience layers) |
| `constitutional_critic.py` | CHAOS: 5 principles, 3-round revision loop |
| `core.py` | RecurrentCore async + ACT |
| `coda.py` | Synthesis + Digital Twin risks |
| `pipeline.py` | AILEXMythosPipeline |
| `ollama_backend.py` | Local model support (Llama3, Mistral) |
| `cli.py` | Rich CLI |

### 🛠️ ailex_pilot — Production Co-pilot (42 modules)

| Category | Modules |
|----------|---------|
| **Core** | PilotPipeline, ProjectReader, CodeExecutor, ConversationMemory |
| **Git** | GitIntegration, AutoPRReviewer |
| **Code Analysis** | ASTAnalyzer, ComplexityAnalyzer, SemanticCodeSearch, DependencyGraph |
| **Security** | SecurityScanner (SAST + secrets + CVE) |
| **Quality** | TDDLoop, CodeQualityGate, SelfImprover, ABTestingEngine |
| **Autonomy** | TaskQueue, LongHorizonPlanner, GraphWorkflow, ActionBlocks |
| **Context** | DirectiveProcessor (@file @git @url…), PromptLibrary, ConfigLoader |
| **Memory** | SmartCache, FeedbackLoop, KnowledgeBase, MemoryCompressor, FineTuneExporter |
| **Interface** | AILEXShell, TUI, FuzzySearch, StreamingOutput |
| **Infra** | Scheduler, FileWatcher, ProactiveMonitor, Notifier, Telemetry |
| **Patterns** | HumanInTheLoop, RoleHandoff, Plugins, MultiHypothesis |
| **Data** | DocumentAnalyzer, DatabaseAssistant, ProviderRegistry |

### 👁️ ailex_vision — Visual Intelligence (13 modules)

| Module | Description |
|--------|-------------|
| `WebCapture` | Fetch any website: HTML, CSS, images, colors, tech stack |
| `VisualAnalyzer` | Claude Vision: style, mood, issues, improvement prompts |
| `ClaudeDesign` | HTML/React/SVG/pitch decks via Claude Opus 4.7 |
| `SiteArchitect` | **Multi-page sites**: plan → shared CSS/JS → page per Claude call |
| `ImageCraft` | Generate/alter/upscale images (Flux, SDXL via Replicate) |
| `VideoCraft` | Generate/animate videos (Wan 2.1, LTX via Replicate) |
| `BrowserCapture` | Playwright real screenshots |
| `DesignSystemExtractor` | Extract design tokens as JSON + CSS vars |
| `DesignToCode` | Screenshot/mockup → HTML/React |
| `DiagramGenerator` | Architecture/ERD/flowcharts (Mermaid.js) |
| `AccessibilityAuditor` | WCAG 2.1 automated audit |
| `ComponentLibraryGenerator` | React components from site tokens |

### 🔌 ailex_integrations

| Module | Description |
|--------|-------------|
| `telegram_bot.py` | Telegram bot — AILEX on mobile |
| `slack_bot.py` | Slack bot — AILEX in workspace |
| `voice.py` | Whisper + TTS voice interface |
| `iac.py` | Terraform, Dockerfile, docker-compose, K8s generator |

### 🌐 ailex_web

FastAPI web interface — dark theme, no npm build required.

---

## Documentation

| Document | Description |
|----------|-------------|
| [INSTALL.md](docs/INSTALL.md) | Full installation (Linux, macOS, Termux/Android, Docker) |
| [QUICKSTART.md](docs/QUICKSTART.md) | 5-minute getting started guide |
| [CHANGELOG.md](docs/CHANGELOG.md) | Version history |
| [FAQ.md](docs/FAQ.md) | Frequently asked questions |
| [architecture.md](docs/architecture.md) | Pipeline deep-dive |
| [agents.md](docs/agents.md) | All 33 agents reference |
| [neural_layers.md](docs/neural_layers.md) | L9-L16 neuroscience layers |
| [constitutional_critic.md](docs/constitutional_critic.md) | CHAOS critic guide |
| [config.md](docs/config.md) | Configuration reference |
| [memory.md](docs/memory.md) | SQLite session memory |
| [mcp.md](docs/mcp.md) | MCP server integration |
| [vision.md](docs/vision.md) | Visual intelligence guide |
| [pilot.md](docs/pilot.md) | Production co-pilot guide |
| **[modules/](docs/modules/)** | **Module-by-module reference** |

---

## Key Capabilities

### 1. Process any software engineering request
```bash
python -m ailex_pilot.cli ask "fix the broken login"
python -m ailex_pilot.cli ask "add rate limiting" --commit
python -m ailex_pilot.cli ask "redesign auth for HIPAA" --domain architecture
```

### 2. Use @-directives for precise context
```bash
python -m ailex_pilot.cli ask "fix the bug in @file src/auth.py — also check @git"
python -m ailex_pilot.cli ask "review @url https://myapi.com/docs"
```

### 3. Generate multi-page websites
```bash
python -m ailex_vision.cli site "Imperial Foundation intergovernmental"
python -m ailex_vision.cli site https://example.com  # recreate existing
```

### 4. Autonomous task queue
```python
from ailex_pilot import TaskQueue, PilotPipeline
pilot = PilotPipeline()
queue = TaskQueue()
queue.add("Fix auth bug", "fix the broken login middleware", domain="bug")
queue.add("Add tests",    "write tests for auth module", domain="testing")
queue.run_all(pilot)  # runs both in sequence
```

### 5. Configure via .ailex.yml
```yaml
ailex:
  pipeline:
    max_loops: 8
    use_chaos_critic: true
  git:
    auto_commit: false
  approval:
    mode: interactive  # ask before every action
```

---

## Requirements

```
anthropic>=0.49.0     # Claude API
pydantic>=2.0.0       # Data validation
mcp>=1.9.0            # MCP server
rich>=13.0.0          # Terminal UI
requests>=2.28.0      # HTTP
beautifulsoup4>=4.12  # HTML parsing
Pillow>=10.0.0        # Image processing (pkg install python-pillow on Termux)
replicate>=0.25.0     # Image/video generation
fastapi>=0.100.0      # Web UI
uvicorn>=0.23.0       # Web server
```

Optional:
```
textual>=0.40.0           # Full TUI
python-telegram-bot>=20   # Telegram integration
slack-bolt>=1.18.0        # Slack integration
sentence-transformers     # Semantic search upgrades
opentelemetry-sdk         # Distributed tracing
prometheus-client         # Metrics
whisper                   # Voice input
pyttsx3                   # Voice output
playwright                # Browser automation
```

---

## License

MIT © Patriarchabraham
