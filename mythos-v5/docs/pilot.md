# AILEX Pilot — Production Co-Pilot

Complete guide for using AILEX as a production engineering co-pilot.

---

## What's new in Pilot

| Capability | v5/v6 | Pilot |
|------------|-------|-------|
| Reads codebase | ✗ | ✓ Indexes all files, symbols, structure |
| Executes code | ✗ | ✓ Python, Node.js, TypeScript, Bash |
| Multi-turn context | ✗ | ✓ Persistent sessions with SQLite |
| Git integration | ✗ | ✓ diff, commit, PR creation |
| Cost tracking | Partial | ✓ Per-model, per-session, budget enforcement |
| Retry/resume | ✗ | ✓ Exponential backoff, loop checkpoints |
| Monitoring | ✗ | ✓ Dashboard, cost report, quality trends |
| Secrets management | env vars | ✓ Encrypted storage, .env loading |
| Webhooks | ✗ | ✓ GitHub/Slack HTTP triggers |
| Quality benchmarks | ✗ | ✓ Standard test suite, pass/fail |
| Docker | ✗ | ✓ Dockerfile + docker-compose |

---

## Install

```bash
git clone https://github.com/Patriarchabraham/ailex-mythos-v5.git
cd ailex-mythos-v5
pip install -r requirements_v5.txt
export ANTHROPIC_API_KEY=sk-ant-...
```

---

## Core Command: `ask`

The main command — processes any request with full project context:

```bash
# Basic usage
python -m ailex_pilot.cli ask "fix the broken login"

# With specific domain
python -m ailex_pilot.cli ask "add rate limiting" --domain security

# Auto-commit if code execution succeeds
python -m ailex_pilot.cli ask "fix the null pointer error" --commit

# Skip code execution
python -m ailex_pilot.cli ask "explain the auth architecture" --no-exec

# Skip project context injection (faster, cheaper)
python -m ailex_pilot.cli ask "what is OAuth" --no-ctx

# Force specific loop count
python -m ailex_pilot.cli ask "redesign auth for HIPAA" --loops 8

# Output formats
python -m ailex_pilot.cli ask "fix bug" --format concise
python -m ailex_pilot.cli ask "deploy" --format json

# Resume a previous session
python -m ailex_pilot.cli ask "continue the refactor" --session abc123

# Set budget limit
python -m ailex_pilot.cli ask "complex task" --budget 2.0

# Point to a specific project directory
python -m ailex_pilot.cli ask "fix the bug" --dir /path/to/project
```

---

## Project Context

AILEX reads your entire codebase before processing:

```bash
# Show project summary
python -m ailex_pilot.cli context

# Show another project
python -m ailex_pilot.cli context /path/to/project

# Show full file contents (debug)
python -m ailex_pilot.cli context --full
```

**What gets indexed:**
- File tree (up to 4 levels deep)
- All source files (Python, TS, JS, Go, Rust, etc.)
- Detected tech stack (Next.js, FastAPI, Django, etc.)
- Key symbols (functions, classes, exports) per file
- Key files (package.json, pyproject.toml, README.md, etc.)

**What's ignored:**
- `node_modules/`, `.git/`, `__pycache__/`, `dist/`, `build/`
- Files > 50KB
- Lock files, minified files, source maps

---

## Code Execution

AILEX extracts and runs code blocks from its own output:

```bash
# Run a Python snippet directly
python -m ailex_pilot.cli run "import os; print(os.getcwd())"

# Run TypeScript
python -m ailex_pilot.cli run "console.log(2+2)" --lang javascript

# Run tests
python -m ailex_pilot.cli test
python -m ailex_pilot.cli test tests/auth.py --lang python
```

**Supported runtimes:** Python 3, Node.js, TypeScript (ts-node), Bash

**Security note:** Code runs in a subprocess with the current user's permissions. Use Docker for untrusted code.

---

## Git Integration

```bash
# Show diff
python -m ailex_pilot.cli git diff

# Show status
python -m ailex_pilot.cli git status

# Commit (stages all modified files, adds AILEX co-author tag)
python -m ailex_pilot.cli git commit "fix: authentication middleware"

# Push and create PR
python -m ailex_pilot.cli git pr "fix: auth" --body "Fixes broken login flow"

# Show log
python -m ailex_pilot.cli git log
```

All commits include: `Co-Authored-By: AILEX Pilot <ailex@anthropic.com>`

---

## Conversations

AILEX remembers previous requests within a session:

```bash
# List all sessions
python -m ailex_pilot.cli sessions

# Resume specific session
python -m ailex_pilot.cli resume abc123

# Start new session with name
python -m ailex_pilot.cli ask "first request" --session new
```

Sessions persist in `~/.aiox-core/ailex_conversations.db`. Each session stores all messages with domain, loops_run, confidence, tokens.

---

## Cost Control

```bash
# Current session cost report
python -m ailex_pilot.cli cost

# Full monitoring dashboard
python -m ailex_pilot.cli monitor
```

**Pricing used for estimates:**
| Model | Input | Output |
|-------|-------|--------|
| claude-opus-4-7 | $15/M | $75/M |
| claude-sonnet-4-6 | $3/M | $15/M |
| claude-haiku-4-5 | $0.80/M | $4/M |

Budget enforcement: requests are blocked if `session_spent + estimated_cost > budget`.

---

## Monitoring & Benchmarks

```bash
# Full dashboard
python -m ailex_pilot.cli monitor

# Run quality benchmarks
python -m ailex_pilot.cli bench
```

Benchmark output:
```
AILEX Benchmark: AILEX Standard Benchmark
  Passed:  4/5 (80%)
  Avg quality:     0.721
  Avg confidence:  0.963
  Avg loops:       4.2
  Total time:      12.4s

  ✓ [bug-001    ] conf=0.99 T=4 q=0.70 2.1s
  ✓ [arch-001   ] conf=0.99 T=8 q=0.69 4.3s
  ✓ [feat-001   ] conf=0.97 T=5 q=0.72 2.8s
  ✓ [deploy-001 ] conf=0.99 T=4 q=0.71 1.9s
  ✗ [vague-001  ] conf=0.00 T=0 q=0.00 0.1s
      ↳ Expected early exit for vague request
```

---

## Secrets Management

```bash
# Show status of all API keys
python -m ailex_pilot.cli secrets
```

Loading order (highest priority first):
1. Environment variables
2. `.env` file in aiox-core/
3. `~/.env`
4. `./.env`
5. Encrypted `.ailex_secrets` file (if cryptography package installed)

---

## Webhooks

Receive events from GitHub, Slack, or custom services:

```bash
python -m ailex_pilot.cli webhooks 8765
# → Listening on port 8765
```

GitHub setup:
1. Go to repo Settings → Webhooks → Add webhook
2. Payload URL: `http://your-server:8765`
3. Content type: `application/json`
4. Select: Push events, Pull requests

On PR opened → AILEX processes it and posts analysis.

---

## Python API

```python
from ailex_pilot import PilotPipeline

pilot = PilotPipeline(
    project_dir="./my-project",
    session_budget=10.0,
)

# Process with full context
result = pilot.process(
    "fix the broken login",
    domain="bug",
    run_code=True,
    auto_commit=False,
    include_context=True,
)
print(result["report"])
print(result["exec_results"])
print(result["git_status"])
print(f"Cost: ${result['cost_usd']}")

# Git operations
pilot.git_commit_ailex("fix: broken login")
pr = pilot.create_pr("fix: auth", "Fixes broken login flow")
print(pr["url"])

# Quality benchmarks
print(pilot.run_benchmark(demo=True))

# Dashboard
print(pilot.dashboard())

pilot.close()
```

---

## Docker

```bash
cd deploy

# Copy and fill .env
cp .env.example .env
# Edit .env with your API keys

# Build and run
docker-compose run --rm ailex-pilot ask "fix the broken login"

# Mount your project
PROJECT_DIR=/path/to/project docker-compose run --rm ailex-pilot ask "..."

# Run as webhook server
docker-compose --profile webhooks up
```

---

## Architecture

```
PilotPipeline
│
├── SecretsManager      — load API keys from env/.env/encrypted
├── AILEXMythosPipeline — v6 (33 agents, neural layers, CHAOS)
│
├── ProjectReader       — index codebase for context injection
├── ConversationMemory  — SQLite multi-turn sessions
├── CodeExecutor        — run generated code in subprocess
├── GitIntegration      — diff/commit/PR via git + gh CLI
├── CostController      — budget tracking per model/operation
├── RetryManager        — exponential backoff + checkpoints
├── Monitor             — usage dashboard
├── SecretsManager      — encrypted key storage
├── WebhookServer       — HTTP trigger server
└── Evaluator           — quality benchmarks
```
