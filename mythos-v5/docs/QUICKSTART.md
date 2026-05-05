# AILEX — Quick Start (5 minutes)

## Step 1 — Install

```bash
git clone https://github.com/Patriarchabraham/ailex-mythos-v5.git
cd ailex-mythos-v5
pip install -r requirements_v5.txt
```

## Step 2 — Set API key (optional)

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```
Without a key, AILEX runs in **demo mode** — all logic runs, synthetic outputs.

## Step 3 — Choose your interface

### A) Interactive Shell (best for developers)
```bash
python -m ailex_pilot.cli ask "fix broken login"
```

### B) Full TUI (best for tablet)
```bash
pip install textual
python -m ailex_pilot.tui
```

### C) Web UI (browser)
```bash
pip install fastapi uvicorn
python -m ailex_web.app
# → http://localhost:8080
```

### D) Direct Python API
```python
from ailex_pilot import PilotPipeline
pilot = PilotPipeline()
result = pilot.process("fix broken login")
print(result["report"])
```

---

## Core Commands

### Ask AILEX anything
```bash
python -m ailex_pilot.cli ask "fix the broken authentication"
python -m ailex_pilot.cli ask "add rate limiting" --commit
python -m ailex_pilot.cli ask "redesign auth for HIPAA" --domain architecture
```

### Use @-directives
```bash
# Include a specific file
python -m ailex_pilot.cli ask "fix the bug in @file src/auth.py"

# Include git context
python -m ailex_pilot.cli ask "review these changes @git"

# Fetch a URL
python -m ailex_pilot.cli ask "improve this based on @url https://example.com/api"

# Search knowledge base
python -m ailex_pilot.cli ask "use our @kb authentication patterns"
```

### Generate websites
```bash
# New multi-page site
python -m ailex_vision.cli site "AI startup landing page"

# Recreate existing site (multi-page)
python -m ailex_vision.cli site https://example.com

# Single page with Claude Design
python -m ailex_vision.cli design "pricing page"

# Analyse any website
python -m ailex_vision.cli analyze https://stripe.com
```

### Generate images & videos
```bash
python -m ailex_vision.cli generate "futuristic city at night"
python -m ailex_vision.cli video "ocean waves at sunrise"
python -m ailex_vision.cli alter photo.jpg "make the sky dramatic"
python -m ailex_vision.cli improve photo.jpg    # 4x upscale
```

### Code analysis
```bash
# Security scan
python -m ailex_pilot.cli security

# Complexity report
python -m ailex_pilot.cli complexity

# Dependency graph
python -c "
from ailex_pilot import DependencyAnalyzer
r = DependencyAnalyzer().analyze('.')
print(DependencyAnalyzer().format_report(r))
"
```

### Git operations
```bash
python -m ailex_pilot.cli git diff
python -m ailex_pilot.cli git commit "fix: broken auth"
python -m ailex_pilot.cli git pr "fix: auth" --body "Fixes login"
```

### Sessions & cost
```bash
python -m ailex_pilot.cli sessions   # list sessions
python -m ailex_pilot.cli cost       # cost report
python -m ailex_pilot.cli monitor    # full dashboard
```

---

## Configure AILEX (.ailex.yml)

Create `.ailex.yml` in your project root:

```yaml
ailex:
  pipeline:
    max_loops: 8
    use_chaos_critic: true
    use_neural_layers: true
  git:
    auto_commit: false
  approval:
    mode: auto          # auto | interactive
  models:
    session_budget: 5.0
```

Generate default config:
```python
from ailex_pilot import ConfigLoader
ConfigLoader().write_default(".ailex.yml")
```

---

## Autonomous Task Queue

```python
from ailex_pilot import TaskQueue, PilotPipeline

pilot = PilotPipeline()
queue = TaskQueue()

# Add tasks with dependencies
t1 = queue.add("Fix auth bug",  "fix the broken login", domain="bug")
t2 = queue.add("Add tests",     "write tests for auth", depends_on=[t1])
t3 = queue.add("Create PR",     "create pr for auth fix", depends_on=[t2], auto_pr=True)

# Run all automatically
results = queue.run_all(pilot)
for r in results:
    print(f"{r.status}: {r.title}")
```

---

## TDD Loop (generate → test → fix)

```python
from ailex_pilot import PilotPipeline, TDDLoop, CodeExecutor

pilot    = PilotPipeline()
executor = CodeExecutor()
tdd      = TDDLoop(pilot, executor, max_iterations=4)

result = tdd.run(
    "write a function to validate email addresses",
    language="python",
)
print(tdd.format_result(result))
# ✓ PASSED | 2 iterations | src saved to /tmp/ailex_tdd/ailex_final.py
```

---

## Prompt Templates

```python
from ailex_pilot import PromptLibrary

lib = PromptLibrary()
print(lib.summary())   # 12 built-in templates

# Use a template
prompt = lib.render("code_review",
    code="def login(user, pwd): return db.check(user, pwd)",
    language="python"
)
result = pilot.process(prompt, domain="bug")
```

---

## Next Steps

- Read [pilot.md](pilot.md) for full co-pilot documentation
- Read [vision.md](vision.md) for visual generation
- Read [modules/](modules/) for individual module reference
- Check [FAQ.md](FAQ.md) for common questions
