# Autonomy Modules

## TaskQueue — `task_queue.py`

Persistent autonomous task queue with dependency graph.

```python
from ailex_pilot import TaskQueue, PilotPipeline

pilot = PilotPipeline()
queue = TaskQueue()

# Add tasks
t1 = queue.add(
    title="Fix auth bug",
    description="fix the broken login middleware",
    domain="bug",
    priority=1,        # 1=high, 2=medium, 3=low
    auto_commit=True,
)
t2 = queue.add(
    title="Add tests",
    description="write comprehensive tests for auth module",
    domain="testing",
    depends_on=[t1],   # runs only after t1 completes
)
t3 = queue.add(
    title="Create PR",
    description="create a pull request for the auth fix",
    domain="deploy",
    depends_on=[t2],
    auto_pr=True,
)

# Run all (respects dependencies)
results = queue.run_all(pilot, max_tasks=10)
for r in results:
    print(f"{r.status}: {r.title}")

# Check status
print(queue.summary())
# Task Queue: 3 total
#   done:    2
#   pending: 1
```

---

## LongHorizonPlanner — `planner.py`

Break complex goals into ordered steps, execute sequentially.

```python
from ailex_pilot import LongHorizonPlanner, PilotPipeline
import anthropic

pilot   = PilotPipeline()
planner = LongHorizonPlanner(client=anthropic.Anthropic())

# Plan + execute
plan = planner.plan_and_execute(
    "Migrate authentication from JWT to session-based with Redis",
    pilot,
    auto_commit=False,
)

print(planner.format_plan(plan))
# Plan: Migrate authentication...
# 6 steps:
#   ✓ 1. [architecture] Analyse current JWT implementation
#   ✓ 2. [data]         Design session store schema
#   ✓ 3. [code]         Implement Redis session middleware
#   ✓ 4. [testing]      Write migration tests
#   → 5. [deploy]       Deploy with feature flag  [after 4]
#   ○ 6. [refactor]     Remove JWT code           [after 5]
```

---

## WorkflowGraph — `graph_workflow.py`

Directed graph state machine with resumable execution.

```python
from ailex_pilot import WorkflowGraph, build_ailex_workflow, PilotPipeline

# Use pre-built AILEX workflow
pilot = PilotPipeline()
graph = build_ailex_workflow(pilot)

# Run
state = graph.run({"request": "fix broken login", "domain": "bug"})
print(f"Status: {state.status}")   # done | paused | failed
print(f"Result: {state.data.get('report','')[:100]}")

# Build custom workflow
g = WorkflowGraph("my_workflow")

def validate(data):
    if not data.get("input"):
        raise ValueError("No input")
    return {"validated": True}

def process(data):
    return {"result": f"processed: {data['input']}"}

def notify(data):
    print(f"Done: {data['result']}")

(g.node("validate", validate)
  .node("process", process)
  .node("notify",  notify)
  .edge("validate", "process")
  .edge("process",  "notify"))

state = g.run({"input": "hello"})

# Resume a paused run
state2 = g.resume(state.run_id)

# List all runs
for run in g.list_runs():
    print(f"  [{run['run_id']}] {run['status']}")

# Visualize
print(g.visualize())
```

---

## ActionBlocks — `action_blocks.py`

Composable single-responsibility blocks.

```python
from ailex_pilot.action_blocks import (
    BlockWorkflow, ReadFileBlock, WriteFileBlock,
    AskAILEXBlock, GenerateCodeBlock, RunCodeBlock,
    GitCommitBlock, SecurityScanBlock, FetchURLBlock,
)
from ailex_pilot import PilotPipeline, CodeExecutor, GitIntegration

pilot    = PilotPipeline()
executor = CodeExecutor()
git      = GitIntegration()

# Compose a workflow
workflow = (BlockWorkflow("code_gen")
    .add(ReadFileBlock())
    .add(AskAILEXBlock(pilot))
    .add(GenerateCodeBlock(pilot))
    .add(RunCodeBlock(executor))
    .add(GitCommitBlock(git)))

result_ctx = workflow.run({
    "file_path": "src/auth.py",
    "request":   "add input validation",
    "domain":    "code",
})
print(workflow.summary())

# Available blocks:
# ReadFileBlock()      — reads file_path into file_content
# WriteFileBlock()     — writes generated_code to output_path
# FetchURLBlock()      — fetches url into url_content
# AskAILEXBlock(pilot) — processes request, stores ailex_report
# GenerateCodeBlock()  — extracts code from ailex_report
# RunCodeBlock(exec)   — runs generated_code
# GitCommitBlock(git)  — commits with AILEX co-author tag
# SecurityScanBlock()  — runs security scan, stores score
```

---

## MultiHypothesisEngine — `multi_hypothesis.py`

Run 3 different framings of a request in parallel, synthesize the best.

```python
from ailex_pilot import MultiHypothesisEngine, PilotPipeline

pilot  = PilotPipeline()
engine = MultiHypothesisEngine(pilot)

result = engine.run(
    "the app is slow after we added the new feature",
    fmt="concise"
)

print(engine.format_result(result))
# Multi-Hypothesis Analysis
# Framing 1 [performance]: conf=0.97 q=0.72 T=4
#   Original: the app is slow after we added the new feature
#   → Check bundle size + lazy loading
# Framing 2 [architecture]: conf=0.95 q=0.69 T=5
#   Root cause: the app is slow after...
#   → N+1 query in new feature's data layer
# Framing 3 [bug]: conf=0.92 q=0.71 T=3
#   Quick fix: the app is slow...
#   → Missing index on new feature's DB column
#
# BEST: Framing 2 (domain=architecture) — root cause identified
```
