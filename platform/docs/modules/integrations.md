# AILEX Integrations — Module Reference

## Telegram Bot — `telegram_bot.py`

Access AILEX from mobile via Telegram.

### Setup

```bash
# 1. Create bot: message @BotFather on Telegram → /newbot
# 2. Get your chat ID: message @userinfobot
export TELEGRAM_BOT_TOKEN=123456789:ABCdef...
export TELEGRAM_CHAT_ID=987654321

# Start bot
python -m ailex_integrations.telegram_bot
```

### Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/cost` | Show cost report |
| `/context` | Show project summary |
| `/sessions` | List recent sessions |
| `/bench` | Run benchmarks |
| Any text | Process as AILEX request |

### Python API

```python
from ailex_integrations import run_telegram_bot
from ailex_pilot import PilotPipeline

pilot = PilotPipeline()
run_telegram_bot(pilot=pilot)
```

---

## Slack Bot — `slack_bot.py`

AILEX in your Slack workspace.

### Setup

```bash
# 1. Create Slack App at api.slack.com
# 2. Enable Socket Mode, add Bot Token Scopes: chat:write, commands
export SLACK_BOT_TOKEN=xoxb-...
export SLACK_APP_TOKEN=xapp-...

python -m ailex_integrations.slack_bot
```

### Usage

```
@ailex fix the broken login          → processes request
/ailex-cost                          → cost report  
/ailex-context                       → project summary
```

---

## Voice Interface — `voice.py`

Speak to AILEX. Uses Whisper for transcription, pyttsx3 for speech.

### Setup

```bash
pip install openai-whisper pyttsx3
# or on Termux:
pip install pyttsx3
pkg install espeak

python -c "
from ailex_integrations import VoiceInterface
v = VoiceInterface()
print('Available:', v.available)
"
```

### Usage

```python
from ailex_integrations import VoiceInterface
from ailex_pilot import PilotPipeline

voice = VoiceInterface()
pilot = PilotPipeline()

# Transcribe audio file
text = voice.transcribe_file("recording.wav")
print(f"You said: {text}")

# Record from microphone and transcribe
text = voice.record_and_transcribe(seconds=5)

# Speak text aloud
voice.speak("Processing your request...")

# Full voice loop (record → process → speak)
voice.voice_loop(pilot)
# Listening… → transcribe → process → speak response
# Say "exit" to stop
```

---

## IaC Generator — `iac.py`

Generate infrastructure configuration files from descriptions.

### CLI

```bash
python -m ailex_vision.cli design "Python FastAPI app" --type docker
```

### Python API

```python
from ailex_integrations import IaCGenerator
import anthropic

iac = IaCGenerator(client=anthropic.Anthropic())

# Generate Dockerfile
result = iac.generate("Python FastAPI app with PostgreSQL", "docker")
print(result.code)

# Generate docker-compose
result = iac.generate("Full stack: React + FastAPI + PostgreSQL + Redis", "compose")

# Generate Terraform
result = iac.generate("AWS: ECS Fargate + RDS + S3 + CloudFront", "terraform")

# Generate GitHub Actions
result = iac.generate("CI/CD pipeline for Python app with tests and Docker push", "actions")

# Generate Kubernetes
result = iac.generate("3-replica deployment with HPA and ingress", "k8s")

# Full suite from project context
from ailex_pilot import ProjectReader
ctx     = ProjectReader().read(".")
results = iac.from_project(ctx.summary, ctx.tech_stack)
for r in results:
    print(f"{r.kind}: {r.saved_path}")
```

**Supported formats:** `terraform`, `docker`, `compose`, `actions`, `k8s`, `ansible`, `pulumi`
