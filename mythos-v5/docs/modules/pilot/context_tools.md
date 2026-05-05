# Context & Prompt Tools

## DirectiveProcessor — `context_directives.py`

Expand @-directives in requests to inject precise context.

```python
from ailex_pilot import DirectiveProcessor, ConversationMemory, KnowledgeBase

dp = DirectiveProcessor(
    knowledge_base=KnowledgeBase(),
    conversation=ConversationMemory(),
    session_id="abc123",
)

# Process a request with directives
expanded, found = dp.process(
    "fix the auth bug in @file src/auth.py — check @git for recent changes",
    project_dir=".",
)
print(f"Directives found: {found}")
# ['@file src/auth.py', '@git']
print(expanded[:200])
# === @file: src/auth.py ===
# ```python
# def login(user, password):
# ...
# === @git ===
# $ git log --oneline -10
# abc1234 fix: session timeout

# Available directives:
print(dp.available_directives())
```

**Directives:**

| Directive | Expands to |
|-----------|-----------|
| `@file path` | Full file content with syntax highlighting |
| `@folder path` | Directory tree listing |
| `@url https://...` | Fetched + stripped webpage text |
| `@git` | `git log -10` + `git diff --stat` + `git status` |
| `@function name` | Function source found across codebase |
| `@test path` | Test file content |
| `@kb query` | Top 3 knowledge base results |
| `@session` | Last 5 conversation messages |

---

## PromptLibrary — `prompt_templates.py`

12 built-in reusable prompt templates + custom via Markdown files.

```python
from ailex_pilot import PromptLibrary, PromptTemplate

lib = PromptLibrary()

# List all templates
print(lib.summary())
# Prompt Library: 12 templates
#   code: 5
#   security: 1
#   docs: 3
#   strategy: 2

for t in lib.list():
    print(f"  {t.name:20s} [{t.category}] — {t.description}")

# Render a template
prompt = lib.render("code_review",
    code="def login(u, p): return db.check(u, p)",
    language="python"
)

prompt = lib.render("security_audit",
    code=open("src/api.py").read(),
    context="REST API with user authentication"
)

prompt = lib.render("write_tests",
    code=my_code,
    language="typescript",
    framework="jest"
)

# Built-in templates:
# code_review, explain_code, write_tests, refactor, debug
# security_audit, architecture_review, api_design
# commit_message, pr_description, performance_analysis, migration_plan

# Add custom template
lib.add(PromptTemplate(
    name="my_template",
    description="My custom template",
    category="code",
    domain="code",
    variables=["code", "requirement"],
    template="Given this code:\n{{code}}\n\nImplement: {{requirement}}",
))

# Save to file (persists across restarts)
path = lib.save_custom(my_template)
# ~/.aiox-core/prompt_templates/my_template.md
```

---

## ConfigLoader — `config_schema.py`

YAML-driven behaviour — customize without touching code.

```yaml
# .ailex.yml (place in project root)
ailex:
  version: "5.0"

  models:
    prefer_local: false        # use Ollama when available
    session_budget: 10.0      # USD per session
    quality_mode: false        # Flux Dev vs Schnell

  pipeline:
    max_loops: 16
    act_threshold: 0.99
    use_neural_layers: true
    use_chaos_critic: true
    use_hierarchical_teams: true
    use_cache: true
    cache_similarity: 0.75

  approval:
    mode: auto                 # auto | interactive | callback
    confidence_threshold: 0.85

  quality:
    run_after_generation: true
    tools: [syntax, pylint]

  git:
    auto_commit: false
    auto_pr: false

  monitor:
    enabled: false
    interval_seconds: 300

  # Custom agent personas
  personas:
    DEX: "You are DEX, expert TypeScript engineer focused on our React codebase..."

  # Domain overrides
  domains:
    architecture:
      min_loops: 5
    documentation:
      model_tier: haiku
```

```python
from ailex_pilot import ConfigLoader, PilotPipeline

loader = ConfigLoader()

# Load from project dir
config = loader.load("./my-project")
print(f"Budget: ${config.session_budget}")
print(f"Approval: {config.approval_mode}")

# Apply to pipeline
pilot = PilotPipeline()
loader.apply_to_pipeline(config, pilot)

# Generate default config
loader.write_default(".ailex.yml")
```

---

## HumanInTheLoop — `human_loop.py`

Approval gates at critical pipeline stages.

```python
from ailex_pilot import HumanInTheLoop, PilotPipeline

# Mode 1: Interactive (asks in terminal)
hitl  = HumanInTheLoop(mode="interactive", confidence_threshold=0.85)
pilot = PilotPipeline()
guarded = hitl.wrap_pipeline(pilot)

result = guarded.process("deploy to production")
# ⏸ AILEX CHECKPOINT — PRE_AGENTS
#   About to process: 'deploy to production'
#   [a] Approve  [r] Reject  [m] Modify  [s] Skip all
#   Decision: a

# Mode 2: Auto (approve everything above threshold)
hitl2 = HumanInTheLoop(mode="auto", confidence_threshold=0.90)

# Mode 3: Callback (for Web UI or Telegram)
def my_callback(stage, summary, data):
    # Show to user, get response
    print(f"Checkpoint: {stage}\n{summary}")
    approved = input("Approve? [y/n]: ") == "y"
    return CheckpointDecision(approved=approved)

hitl3 = HumanInTheLoop(mode="callback", callback=my_callback)

# Manual checkpoint
decision = hitl.checkpoint(
    stage="pre_commit",
    data={"files": ["src/auth.py"]},
    summary="About to commit 3 files",
    confidence=0.88,
)
if decision.approved:
    git.commit("fix: auth")

print(hitl.report())
```
