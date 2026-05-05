# ⚡🧠 AILEX v7 — Neural Unified Intelligence for Claude

**AILEX** fuses **11 AIOX agents** + **8 neural BCI layers** into one unified Claude Code intelligence.
Version 7 — 100x architecture: true parallel agents, model routing, continuous learning, real-time context.

---

## What's new in v7

| Feature | Description |
|---|---|
| **True parallel execution** | All agents run simultaneously via `asyncio.gather` — not sequential |
| **Model routing** | DEX/ARIA → opus · FELIX/NOVA/DARA → sonnet · QUINN/UMA/KAI/RIVER/ZARA → haiku |
| **Continuous learning** | Every task auto-evaluates quality and writes insights to persistent memory |
| **Real-time context** | Vercel API + GitHub API injected into agent context at bootstrap |
| **Zero dependencies** | Pure stdlib (urllib, asyncio, json) — works on Android/Termux |
| **Persistent memory** | `ailex_session.md` + `session_memory.json` — AILEX remembers across sessions |

---

## Architecture

```
/ailex (Claude Code skill)
    │
    ├── BOOTSTRAP
    │   ├── Read ailex_session.md     ← persistent memory
    │   ├── Read session_memory.json  ← domain confidence stats
    │   └── Inject past learnings     ← context from prior sessions
    │
    ├── PARALLEL EXECUTION (asyncio.gather)
    │   ├── DEX   → claude-opus-4-7     (complex code)
    │   ├── ARIA  → claude-opus-4-7     (architecture)
    │   ├── FELIX → claude-sonnet-4-6   (devops)
    │   ├── NOVA  → claude-sonnet-4-6   (product)
    │   ├── QUINN → claude-haiku-4-5    (fast: testing)
    │   ├── UMA   → claude-haiku-4-5    (fast: UX)
    │   └── ORION → claude-sonnet-4-6   (synthesis)
    │
    ├── LEARNING LOOP
    │   ├── evaluate_quality(contributions)
    │   ├── extract_learning(task, domain)
    │   └── write → session_memory.json + ailex_session.md
    │
    └── REAL-TIME CONTEXT
        ├── vercel_status()   ← latest deployments
        └── github_status()   ← open PRs + issues
```

---

## Files

| File | Purpose |
|---|---|
| `ailex.md` | Claude Code skill — 8 neural layers + 11 agents + commands |
| `ailex_core.py` | Direct API client (urllib) + parallel runner + model routing |
| `ailex_learn.py` | Continuous learning loop + quality evaluation |
| `tools_context.py` | Real-time context: Vercel API, GitHub API, project scan |
| `run.py` | CLI entry point — integrates all modules |

---

## Setup

```bash
# 1. Add your Anthropic API key
echo 'ANTHROPIC_API_KEY=sk-ant-...' > ~/.aiox-core/.env

# 2. Test
python3 ~/.aiox-core/v5/run.py "fix broken auth" --domain bug

# 3. Activate in Claude Code
/ailex
```

---

## CLI Usage

```bash
# Run parallel agents on a task
python3 run.py "add dark mode to the app"

# Force specific agents
python3 run.py "deploy to production" --agents FELIX QUINN DEX

# With real-time Vercel + GitHub context
python3 run.py "check deploy status" --context

# Session statistics
python3 run.py --stats

# Save a manual learning
python3 run.py --learn "bcId must be numeric not string in Bandcamp embeds"
```

---

## Neural Layers

| Layer | BCI Source | Function in AILEX |
|---|---|---|
| LAYER_1 | Stanford ECoG | Real-time intent capture |
| LAYER_2 | Stanford Inner Speech | Implicit intent detection |
| LAYER_3 | UT Austin Brain-to-Text | Semantic completion |
| LAYER_4 | Meta EEG Transformer | Cross-domain pattern recognition |
| LAYER_5 | NTT Mind Captioning | Visual-to-code translation |
| LAYER_6 | WER Reduction | 5-pass output validation |
| LAYER_7 | Universal Neural Dataset | Universal pattern library |
| LAYER_8 | Meta Digital Twin | Impact simulation before execution |

---

*"Tradução probabilística de intenção em linguagem, código e ação."*

**v7** — 11 agents · 8 neural layers · true parallel · continuous learning · real-time context

— AILEX for Claude · Patriarchabraham · 2026
