# Memory & Learning Modules

## SmartCache — `cache.py`
Semantic cache — 40-60% cost reduction on repeated/similar requests.

```python
from ailex_pilot import SmartCache
cache = SmartCache(similarity_threshold=0.75)
cache.put("fix broken login", "bug", report_text, confidence=0.99, tokens=8000)
cached = cache.get("fix the login bug", "bug")   # returns cached if similarity ≥ 0.75
print(cache.stats())
```
TTL: bug/code=1h · feature=2h · architecture/docs=24h

---

## FeedbackLoop — `feedback.py`
Thumbs up/down calibrates agent routing weights.

```python
from ailex_pilot import FeedbackLoop
fb = FeedbackLoop()
fb.thumbs_up("session1", "fix broken login", "bug", ["DEX","ARIA","ORION"])
fb.thumbs_down("session2", "bad response", "vague", ["ORION"], "too generic")
boosts = fb.get_agent_boosts("bug")   # {"DEX": 0.82, "ARIA": 0.79, ...}
print(fb.stats())
```

---

## KnowledgeBase — `knowledge_base.py`
SQLite FTS5 team knowledge base — lessons, decisions, patterns.

```python
from ailex_pilot import KnowledgeBase
kb = KnowledgeBase()
kb.add("Auth pattern", "Always invalidate tokens on role change", ["auth","security"], kind="lesson")
kb.add("Architecture decision", "We use Redis for sessions, not JWT", ["auth"], kind="decision")
results = kb.search("authentication token")
context = kb.get_context("session management")   # inject into agent prompts
print(kb.summary())
```

---

## MemoryCompressor — `memory_compress.py`
Summarises old sessions to stay within context window.

```python
from ailex_pilot import MemoryCompressor, ConversationMemory
import anthropic
mc  = MemoryCompressor(client=anthropic.Anthropic())
mem = ConversationMemory()
if mc.should_compress(session, threshold=20):
    summary = mc.compress_session(mem, session_id)
```

---

## SelfImprover — `self_improve.py`
Analyses failed sessions, generates prompt improvements via Claude.

```python
from ailex_pilot import SelfImprover
from ailex_pilot.evaluator import Evaluator
import anthropic
si = SelfImprover(client=anthropic.Anthropic())
suggestions = si.analyze_failures(session_db_path, feedback_db_path)
for s in suggestions:
    print(f"[{s.domain}] {s.agent}: {s.issue}")
    print(f"  Improvement: {s.new_prompt[:80]}")
regression = si.detect_regression()   # None or "REGRESSION: quality dropped 0.72→0.65"
budgets    = si.optimize_token_budget(session_db_path)
```

---

## ABTestingEngine — `self_improve.py`
A/B test two agent prompt variants, measure quality delta.

```python
from ailex_pilot.self_improve import ABTestingEngine
ab = ABTestingEngine()
result = ab.run_ab(
    agent="DEX",
    prompt_a="You are DEX, senior engineer. Focus on TypeScript...",
    prompt_b="You are DEX, pragmatic coder. Always prefer simplicity...",
    test_requests=["fix broken login", "add rate limiting", "optimise query"],
    pipeline_factory=lambda: PilotPipeline(demo=True),
)
print(ab.format_result(result))
# A/B Test: DEX  A: 0.712 | B: 0.748  Winner: B (Δ=0.036)
```

---

## FineTuneExporter — `finetune_export.py`
Export high-confidence sessions as fine-tuning data.

```python
from ailex_pilot import FineTuneExporter, ConversationMemory
exporter = FineTuneExporter(min_confidence=0.92, min_quality=0.65)
dataset  = exporter.export(ConversationMemory(), fmt="anthropic")  # or "openai" / "alpaca"
print(f"Exported {dataset.count} examples to {dataset.saved_path}")
```
