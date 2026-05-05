# Changelog

## [6.0.0 / Pilot v5 / Vision v4] — 2026-04-25

### AILEX v6 Engine
- 33 specialist agents (was 11): TESLA, NEWTON, CHAOS + 9 more added
- Hierarchical teams: each lead agent spawns 2 ultra-focused sub-specialists
- 8 neural layers: L9 Hippocampal → L16 Insular (neuroscience-grounded)
- CHAOS constitutional critic: 5 principles, 3-round revision loop
- Full parallel mode: ALL domain-relevant agents per loop (not top-K cap)
- Dynamic ACT threshold calibrated by L16 Insular
- Ollama backend: local models (Llama3, Mistral) — zero cost, full privacy

### Pilot v5 (new modules)
**Autonomy:**
- `task_queue.py` — persistent autonomous task queue with dependency graph
- `planner.py` — long-horizon planning: break goals into ordered steps
- `graph_workflow.py` — LangGraph-inspired directed graph state machine
- `action_blocks.py` — AutoGPT-inspired composable action blocks
- `multi_hypothesis.py` — 3 parallel framings, cross-synthesis

**Code Intelligence:**
- `ast_analyzer.py` — Python AST + JS/TS structural analysis
- `complexity.py` — Radon-inspired cyclomatic + cognitive + MI metrics
- `code_search.py` — semantic search (sentence-transformers or Jaccard)
- `security.py` — SAST (15 patterns), 13 secret types, CVE scanning
- `dependency_graph.py` — pydeps-inspired import graph, circular deps

**Context & Prompts:**
- `context_directives.py` — Aider-inspired @file @git @url @function @kb
- `prompt_templates.py` — Fabric-inspired 12-template library
- `config_schema.py` — SWE-agent-inspired .ailex.yml configuration
- `role_handoff.py` — MetaGPT-inspired formal handoff contracts
- `human_loop.py` — Cline-inspired approval gates

**Quality:**
- `tdd_loop.py` — generate → test → fix → iterate (max 4 cycles)
- `code_quality.py` — pylint, tsc, eslint post-generation gates
- `self_improve.py` — analyse failures, generate prompt improvements
- `ab_testing.py` — A/B test agent prompt variants

**Infrastructure:**
- `file_watcher.py` — Watchdog-inspired polling watcher (stdlib only)
- `scheduler.py` — APScheduler-inspired background job scheduler
- `proactive.py` — background monitor: commits, security, dead code
- `notify.py` — Telegram, Slack, desktop, terminal bell
- `telemetry.py` — OpenTelemetry traces + Prometheus metrics
- `finetune_export.py` — export sessions as JSONL fine-tuning data
- `provider_registry.py` — llm-cli-inspired provider auto-detection

**Interface:**
- `interactive_shell.py` — prompt-toolkit-inspired REPL + Tab-complete
- `tui.py` — Textual full-screen TUI for tablet
- `fuzzy_search.py` — fzf-inspired fuzzy matching (no binary required)
- `streaming.py` — real-time ORION token streaming

**Memory:**
- `knowledge_base.py` — SQLite FTS5 team knowledge base
- `memory_compress.py` — summarise old sessions to stay in context
- `plugins.py` — drop .py in ~/.aiox-core/plugins/ → new agent

### Vision v4
- `site_architect.py` — **multi-page site generation** (solves token cutoff)
  - plan() → shared CSS/JS → one page per Claude call → assemble
  - Each page gets 12K tokens → complete, never truncated
  - Shared design system CSS (6KB) + shared JS (1KB)
  - Programmatic nav/footer → consistent across all pages
- `design_to_code.py` — screenshot/mockup → HTML/React/CSS
- `diagram.py` — architecture/ERD/flowcharts (Mermaid.js)
- `accessibility.py` — WCAG 2.1 audit: 8 automated checks
- `design_system.py` — extract design tokens as JSON + CSS vars

### Integrations v2
- `voice.py` — Whisper transcription + TTS voice interface
- `iac.py` — Terraform, Dockerfile, docker-compose, K8s, GitHub Actions

### Web UI
- `ailex_web/app.py` — FastAPI dark UI, no npm required
  - `/api/ask`, `/api/sessions`, `/api/cost`, `/api/context`, `/api/status`

---

## [5.0.0 — Pilot v4 / Vision v2] — 2026-04-25

- Modular architecture: 1860-line monolith → 14 modules
- Pydantic v2 BaseModels
- Tool use: agents return structured JSON (replaces regex CONFIDENCE parsing)
- Streaming: ORION via messages.stream()
- SQLite session memory (WAL mode, auto-migrates from JSON)
- MCP Server via FastMCP
- Rich CLI with spinner
- Tiered routing: Opus/Sonnet/Haiku

---

## [4.0.0] — 2026-04-24

- Real Claude API integration (was synthetic simulation)
- Async parallel execution via asyncio.gather
- Extended thinking for complex domains
- Prompt caching on system prompts
- 11 agents with real personas

---

## [3.0.0] — 2026-04-23

- 15-bug audit and complete rewrite
- Correct ACT (Graves 2016)
- RMSNorm, injection decay, ConflictDetector
- Session memory with persistence
- Sigmoid halting per domain

---

## [1.0.0] — 2026-04-21

Initial release. Basic pipeline: Prelude → RecurrentCore → Coda.

---

## [Latest] — 2026-04-25 (post v6)

### Neuroscience Layers (from brain research)
Based on peer-reviewed studies on neural correlates of intelligence:

- `neural_efficiency.py` — Haier neural efficiency: prune weak agents, early consensus halt
- `integration_layer.py` — P-FIT (Jung & Haier 2007): parietal+frontal two-stream synthesis
- `working_memory.py` — Baddeley WM: active forgetting, rehearsal, cross-reinforcement
- `default_mode.py` — Raichle DMN: spontaneous cross-domain insight after synthesis
- `attentional_gate.py` — Kahneman attention: 4-stage signal filter before ORION
- `neural_complexity.py` — Tononi IIT: Φ (phi), small-world index, integration score
- `apdof.py` — Bernstein DOF: adaptive degrees of freedom, Shannon entropy, ESS
- `neural_depth_intensity.py` — Weiler/Craik: 4 processing layers, intensity scaling
- `neural_connectivity.py` — Sporns/Friston/van den Heuvel: hubs, rich-club, info flow

### Infinite Capacity
- `ailex_pilot/prd_generator.py` — Complete PRD from any request
- `ailex_mythos_v6/squad_generator.py` — 8 blueprints + custom squad composition
- `ailex_mythos_v6/agent_factory.py` — Dynamic agent creation for unknown domains
- `ailex_mythos_v6/multi_depth.py` — N-level hierarchy, recursive depth expansion
- `ailex_mythos_v6/infinite_pipeline.py` — PRD → Squad → AgentFactory → MultiDepth

### Documentation
- `docs/neuroscience.md` — complete 17-layer reference with code examples
- `docs/modules/pilot/memory_learning.md` — cache, feedback, KB, self-improve
- `docs/modules/pilot/interface.md` — shell, TUI, streaming, fuzzy search
- `docs/modules/pilot/infra.md` — monitor, notify, retry, telemetry, providers
- `docs/modules/infinite_pipeline.md` — PRD + squad + multi-depth full guide
