# Infrastructure & Automation Modules

## ProactiveMonitor — `proactive.py`
Background monitor — suggests improvements without being asked.

```python
from ailex_pilot import ProactiveMonitor, PilotPipeline, Notifier

monitor = ProactiveMonitor(
    pilot=PilotPipeline(),
    repo_dir="./my-project",
    interval_s=300,
    on_suggestion=lambda s: print(f"[{s.kind}] {s.title}"),
)
monitor.start()

# Check immediately
suggestions = monitor.check_now()
for s in suggestions:
    print(f"{'🔴' if s.priority==1 else '🟡'} {s.title}")
    print(f"  {s.description[:80]}")

print(monitor.summary())
```

**Checks:** new commits · secrets exposed · dead code > 5 functions · test files missing

---

## Notifier — `notify.py`
Push notifications: Telegram, Slack, desktop, terminal.

```bash
# Set in .env:
TELEGRAM_BOT_TOKEN=123:ABC
TELEGRAM_CHAT_ID=987654
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
```

```python
from ailex_pilot import Notifier
n = Notifier()
n.notify("AILEX done", "Auth fix committed — PR created", level="success")
n.task_done("Fix broken login", result="Committed sha=abc123", success=True)
print(n.channels)  # {'telegram': True, 'slack': False}
```

---

## RetryManager — `retry.py`
Exponential backoff + pipeline checkpoints.

```python
from ailex_pilot import RetryManager, RetryConfig

retry = RetryManager(RetryConfig(max_attempts=3, initial_delay_s=1.0))

# Async retry
result = await retry.with_retry_async(my_api_call, operation="claude_call")

# Sync retry
result = retry.with_retry_sync(my_function, operation="git_push")

# Checkpoint after each loop
path = retry.save_checkpoint("req_abc", "fix login", "bug", loop=3, h_dict={...})

# Resume from checkpoint
checkpoint = retry.load_checkpoint("req_abc")
if checkpoint and checkpoint.loop_number > 0:
    print(f"Resuming from loop {checkpoint.loop_number}")
```

---

## AILEXTelemetry — `telemetry.py`
OpenTelemetry traces + Prometheus metrics.

```bash
# Optional installs
pip install opentelemetry-sdk opentelemetry-exporter-otlp prometheus-client

# Configure
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
export AILEX_METRICS_PORT=9090
```

```python
from ailex_pilot import AILEXTelemetry, CostController

tel = AILEXTelemetry(service_name="ailex-pilot")
print(tel.available)  # {'opentelemetry': True, 'prometheus': True}

with tel.trace_request("fix broken login", domain="bug") as span:
    result = pipeline.process("fix broken login")
    tel.record_loops("bug", result["loops_run"])
    tel.record_cost(result["cost_usd"], "claude-sonnet-4-6")
```

---

## ProviderRegistry — `provider_registry.py`
Auto-detect and manage LLM providers.

```python
from ailex_pilot import ProviderRegistry

registry = ProviderRegistry()
print(registry.status())
# Provider Registry — active: anthropic
# → [anthropic] opus=claude-opus-4-7 | sonnet=claude-sonnet-4-6 | haiku=claude-haiku-4-5
#   [ollama]    opus=llama3.1:70b   | sonnet=llama3.1:8b | haiku=llama3.2:3b

# Get client for current provider
client = registry.get_client()

# Get model name for tier
model = registry.get_model("sonnet")  # "claude-sonnet-4-6" or "llama3.1:8b"

# Switch provider
registry.switch("ollama")  # use local models
```

---

## WebhookServer — `webhooks.py`
HTTP trigger server for GitHub/Slack events.

```python
from ailex_pilot import WebhookServer, PilotPipeline
from ailex_pilot.webhooks import make_github_pr_handler, make_push_handler

pilot   = PilotPipeline()
server  = WebhookServer(port=8765, github_secret=os.getenv("GITHUB_WEBHOOK_SECRET"))

# Register handlers
server.on("pull_request", make_github_pr_handler(pilot._ailex))
server.on("push",         make_push_handler(pilot._ailex))

# Custom handler
def my_handler(event):
    if event.source == "github" and event.event == "push":
        return f"Processed push to {event.payload.get('repository',{}).get('name')}"
server.on_any(my_handler)

server.start()  # runs in background thread
```

---

## DocumentAnalyzer — `docs.py`
Extract content from PDF, DOCX, TXT files.

```bash
pip install pdfminer.six python-docx
```

```python
from ailex_pilot import DocumentAnalyzer

analyzer = DocumentAnalyzer()

# Analyse any document
doc = analyzer.analyze("spec.pdf")
print(f"Pages: {doc.pages} | Text: {len(doc.text)} chars")
print(doc.text[:500])

# Analyse with Claude Vision
import anthropic
answer = analyzer.analyze_with_claude(
    "requirements.pdf",
    client=anthropic.Anthropic(),
    question="What are the authentication requirements?",
)
print(answer)

# Inject into agent context
context = analyzer.to_context(doc, max_chars=5000)
```

---

## DatabaseAssistant — `database.py`
Natural language → SQL → execute.

```python
from ailex_pilot import DatabaseAssistant
import anthropic

db = DatabaseAssistant(client=anthropic.Anthropic())
db.connect_sqlite("./my-project/data.db")

# See the schema
print(db.get_schema())

# Ask in natural language
result = db.ask("How many users signed up last week?")
print(db.format_result(result))
# SQL: SELECT COUNT(*) FROM users WHERE created_at > date('now', '-7 days')
# Rows: 1
# count(*) |
# ---------|
# 247      |

# Or generate SQL without executing
sql = db.nl_to_sql("show top 10 users by revenue")
result = db.execute(sql)   # always read-only
```
