# Interface Modules

## AILEXShell — `interactive_shell.py`
REPL with Tab-complete, history, @-directives.

```bash
python -m ailex_pilot.interactive_shell
# or
python -c "from ailex_pilot.interactive_shell import AILEXShell; from ailex_pilot import PilotPipeline; AILEXShell(PilotPipeline()).run()"
```

**Commands in shell:**
```
/help        — show all commands
/cost        — cost report
/context     — project structure
/sessions    — list sessions
/bench       — run benchmarks
/complexity  — code complexity report
/security    — security scan
/search q    — fuzzy code search
/template    — list prompt templates
/providers   — show LLM providers
```

**@-directives in any request:**
```
fix the bug in @file src/auth.py — also check @git
review @url https://example.com/api
use @kb authentication patterns
```

---

## TUI — `tui.py`
Full-screen Textual interface, optimised for tablet.

```bash
pip install textual
python -m ailex_pilot.tui
```

**Keyboard shortcuts:**
- `Ctrl+Q` — quit
- `Ctrl+H` — help
- `Ctrl+K` — cost report
- `Ctrl+G` — project context
- `Ctrl+L` — clear output
- `Tab` — completion in input

---

## StreamingOutput — `streaming.py`
Real-time ORION token streaming.

```python
from ailex_pilot import StreamingOutput, PilotPipeline
pilot  = PilotPipeline()
stream = StreamingOutput(use_rich=True)
result = stream.stream_ask(pilot, "fix broken login", fmt="full")
```

---

## FuzzySearch — `fuzzy_search.py`
Fuzzy matching over sessions, files, templates, knowledge base.

```python
from ailex_pilot import AILEXFuzzySearch, PilotPipeline
fs = AILEXFuzzySearch(PilotPipeline())

# Search sessions
results = fs.search_sessions("auth bug")
# Search files
results = fs.search_files("login handler")
# Search templates
results = fs.search_templates("code review")
# Interactive picker
selected = fs.interactive()

for r in results:
    print(f"{r.score:.0%} {r.display}")
```

---

## FileWatcher — `file_watcher.py`
Auto-trigger analysis when files change.

```python
from ailex_pilot import AILEXFileWatcher, PilotPipeline
watcher = AILEXFileWatcher(
    PilotPipeline(), root="./src", cooldown_s=5.0
)
watcher.start()
# Now saves trigger analysis automatically
# Press Ctrl+C to stop
```

---

## JobScheduler — `scheduler.py`
Background recurring jobs.

```python
from ailex_pilot import JobScheduler, build_ailex_scheduler, PilotPipeline
pilot  = PilotPipeline()
sched  = build_ailex_scheduler(pilot)  # pre-built: security every 6h, cost every 1h
# Or custom:
sched.every(3600, lambda: print(pilot.cost_report()), "hourly_cost")
sched.daily("09:00", lambda: print("Good morning!"), "morning")
sched.once(300, lambda: pilot.run_benchmark(), "benchmark_in_5min")
sched.start()
print(sched.status())
```
