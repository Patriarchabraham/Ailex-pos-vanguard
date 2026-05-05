# AILEX Web UI — `ailex_web/app.py`

Dark FastAPI web interface. No npm, no build step.

## Install

```bash
pip install fastapi uvicorn
```

## Start

```bash
python -m ailex_web.app
# → http://localhost:8080

# Custom port and project
AILEX_PROJECT_DIR=/path/to/project python -m ailex_web.app
```

## Docker

```bash
docker-compose up ailex-web
# → http://localhost:8080
```

## Features

- **Dark chat UI** — conversation interface with session tracking
- **Domain selector** — auto-detect or specify domain
- **Cost tracking** — real-time cost display per request
- **Session list** — sidebar with recent sessions
- **Quick suggestions** — clickable example requests
- **Context button** — show project structure
- **Session history** — view past conversations

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web UI HTML |
| `/api/ask` | POST | Process a request |
| `/api/sessions` | GET | List recent sessions |
| `/api/cost` | GET | Cost report |
| `/api/context` | GET | Project summary |
| `/api/status` | GET | API key status, session ID |

## `/api/ask` Request

```json
{
  "request":  "fix the broken login",
  "domain":   "bug",
  "session":  null,
  "run_code": false,
  "fmt":      "concise"
}
```

## `/api/ask` Response

```json
{
  "request":    "fix the broken login",
  "session_id": "abc123",
  "domain":     "bug",
  "loops_run":  4,
  "confidence": 0.996,
  "quality":    0.695,
  "report":     "AILEX-MYTHOS v6 [DEMO] | domain=bug T=4...",
  "cost_usd":   0.0125,
  "duration_s": 12.4,
  "error":      null
}
```

## Environment Variables

```bash
ANTHROPIC_API_KEY=sk-ant-...    # Required for real API
REPLICATE_API_TOKEN=r8_...       # Required for images/videos
AILEX_PROJECT_DIR=/path/to/proj  # Project to analyse
AILEX_SESSION_BUDGET=10.0        # Max USD per session
```
