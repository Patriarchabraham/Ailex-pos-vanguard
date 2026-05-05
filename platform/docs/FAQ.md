# FAQ

## Installation

**Q: pip install fails with "jiter build error" on Termux**
```bash
pkg install rust -y   # installs Rust compiler
pip install jiter     # now compiles successfully
```

**Q: Pillow fails to install on Termux**
```bash
pkg install python-pillow -y   # use pkg, not pip
```

**Q: How do I run without an API key?**
All modules run in demo mode — synthetic outputs, no cost. Set `ANTHROPIC_API_KEY` for real Claude agents.

---

## Usage

**Q: What's the difference between v5 and v6?**
Use v6 for everything. v5 is the underlying module structure. v6 adds 33 agents, 8 neural layers, CHAOS critic. `python -m ailex_mythos_v6.cli` uses v6.

**Q: How do I use @-directives?**
Include them in your request text:
```bash
python -m ailex_pilot.cli ask "fix the bug in @file src/auth.py — check @git"
```
Available: `@file`, `@folder`, `@url`, `@git`, `@function`, `@kb`, `@session`

**Q: Why does my generated site get cut off?**
Use `SiteArchitect` (the `site` command) instead of single-page generation. It generates one page per Claude call — never truncated.
```bash
python -m ailex_vision.cli site "my website description"
```

**Q: How do I generate a multi-page site?**
```bash
python -m ailex_vision.cli site "description"         # new site
python -m ailex_vision.cli site https://example.com  # recreate existing
```

**Q: How do I run the TUI on tablet?**
```bash
pip install textual
python -m ailex_pilot.tui
# or
python -c "from ailex_pilot.tui import run_tui; from ailex_pilot import PilotPipeline; run_tui(PilotPipeline())"
```

---

## Cost

**Q: How much does a request cost?**

| Domain | Typical T | Approx cost (real API) |
|--------|-----------|----------------------|
| bug | 4 | ~$0.10-0.20 |
| feature | 6 | ~$0.30-0.50 |
| architecture | 8 | ~$0.80-1.50 |
| site generation (5 pages) | — | ~$2.00-4.00 |

**Q: How do I set a budget limit?**
```yaml
# .ailex.yml
ailex:
  models:
    session_budget: 5.0   # USD
```
Or: `PilotPipeline(session_budget=5.0)`

**Q: How do I use local models for free?**
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.1:8b

export AILEX_USE_OLLAMA=1
python -m ailex_pilot.cli ask "fix broken login"
# Uses llama3.1:8b instead of Claude
```

---

## Advanced

**Q: How do I add a custom agent?**
Create `~/.aiox-core/plugins/my_agent.py`:
```python
__plugin_name__ = "my-agent"
__version__     = "1.0.0"
__author__      = "me"

def register(manager, plugin):
    from ailex_pilot.plugins import PluginAgent
    manager.register_agent(plugin, PluginAgent(
        name    = "ZEUS",
        tier    = "sonnet",
        persona = "You are ZEUS, omniscient advisor. CONFIDENCE: 0.X",
        domains = ["architecture", "strategy"],
    ))
```
AILEX loads it automatically next restart.

**Q: How do I export training data from my sessions?**
```python
from ailex_pilot import FineTuneExporter, ConversationMemory
exporter = FineTuneExporter(min_confidence=0.92)
dataset  = exporter.export(ConversationMemory(), fmt="anthropic")
print(f"Exported {dataset.count} examples to {dataset.saved_path}")
```

**Q: How do I set up the autonomous task queue?**
```python
from ailex_pilot import TaskQueue, PilotPipeline
pilot = PilotPipeline(auto_commit=True)
queue = TaskQueue()
queue.add("Fix auth", "fix broken login", domain="bug")
queue.add("Add tests", "write tests for auth", depends_on=["task_id"])
queue.run_all(pilot)
```

**Q: How do I watch for file changes?**
```python
from ailex_pilot import AILEXFileWatcher, PilotPipeline
watcher = AILEXFileWatcher(PilotPipeline(), root="./src", cooldown_s=5)
watcher.start()
```

**Q: How do I run AILEX as a GitHub Actions workflow?**
Add `.github/workflows/ailex-pr-review.yml` — see the template in the repo. Requires `ANTHROPIC_API_KEY` in GitHub Secrets.

**Q: Tests show ResourceWarning about unclosed database**
This is expected in tests — SQLite connections in teardown. Suppress with:
```bash
python -W ignore::ResourceWarning -m ailex_mythos_v6.tests
```
