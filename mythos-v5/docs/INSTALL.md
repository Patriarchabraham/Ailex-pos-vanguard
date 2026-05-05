# AILEX — Complete Installation Guide

## Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python | 3.10 | 3.12+ |
| RAM | 512 MB | 2 GB |
| Storage | 100 MB | 500 MB |
| Internet | For API calls | — |

---

## 1. Linux / macOS

```bash
# Clone
git clone https://github.com/Patriarchabraham/ailex-mythos-v5.git
cd ailex-mythos-v5

# Install core dependencies
pip install -r requirements_v5.txt

# Optional: TUI, voice, browser automation
pip install textual whisper pyttsx3 playwright
playwright install chromium

# Set API keys
export ANTHROPIC_API_KEY=sk-ant-...
export REPLICATE_API_TOKEN=r8_...    # for images/videos

# Verify
python -m ailex_mythos_v6.cli --demo "fix broken login" --format concise
```

---

## 2. Termux (Android Tablet/Phone)

Termux requires Rust to compile native extensions (`jiter`, `pydantic-core`).

```bash
# Step 1 — Install system dependencies
pkg update && pkg upgrade -y
pkg install python rust git -y

# Step 2 — Install Pillow via pkg (avoids compilation)
pkg install python-pillow -y

# Step 3 — Clone repo
git clone https://github.com/Patriarchabraham/ailex-mythos-v5.git
cd ailex-mythos-v5

# Step 4 — Install Python dependencies
# Note: first install compiles Rust extensions (~5-15 min)
pip install -r requirements_v5.txt

# Step 5 — Set API keys
echo 'ANTHROPIC_API_KEY=sk-ant-...' >> ~/.aiox-core/.env
echo 'REPLICATE_API_TOKEN=r8_...'   >> ~/.aiox-core/.env

# Step 6 — Verify
python -m ailex_pilot.cli ask "hello" --no-ctx --format concise
```

### Termux TUI (tablet optimized)
```bash
pip install textual
python -m ailex_pilot.tui    # full-screen interface
```

---

## 3. Docker

```bash
cd deploy
cp .env.example .env
# Edit .env with your API keys

docker-compose build
docker-compose run --rm ailex-pilot ask "fix broken login"

# Web UI
docker-compose up ailex-web
# → http://localhost:8080
```

---

## 4. Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows

pip install -r requirements_v5.txt
```

---

## API Keys

| Key | Required for | Get it at |
|-----|-------------|-----------|
| `ANTHROPIC_API_KEY` | All AI agents (v5/v6) | anthropic.com |
| `REPLICATE_API_TOKEN` | Image + video generation | replicate.com |
| `TOGETHER_API_KEY` | Alternative image generation | together.ai |
| `TELEGRAM_BOT_TOKEN` | Telegram bot | @BotFather on Telegram |
| `TELEGRAM_CHAT_ID` | Telegram bot | @userinfobot on Telegram |
| `SLACK_BOT_TOKEN` | Slack bot | api.slack.com |
| `OPENAI_API_KEY` | Optional OpenAI provider | platform.openai.com |

### Setting keys permanently

**.env file** (recommended):
```bash
# Create ~/.aiox-core/.env
cat >> ~/.aiox-core/.env << 'ENVEOF'
ANTHROPIC_API_KEY=sk-ant-...
REPLICATE_API_TOKEN=r8_...
ENVEOF
```

**Shell profile** (`~/.bashrc` or `~/.zshrc`):
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

---

## Verify Installation

```bash
# Check all packages
python -c "import anthropic, pydantic, rich, mcp; print('Core deps OK')"

# Test v6 demo mode
python -m ailex_mythos_v6.cli --demo "fix broken login" --format concise

# Test pilot
python -m ailex_pilot.cli ask "what is 2+2" --no-ctx --no-exec --format concise

# Test vision
python -m ailex_vision.cli analyze https://example.com

# Run tests
python -W ignore::ResourceWarning -m ailex_mythos_v6.tests
python -W ignore::ResourceWarning -m ailex_vision.tests
```

---

## Common Issues

### `jiter` build fails (Termux)
```bash
pkg install rust -y
pip install jiter --no-cache-dir
```

### `Pillow` build fails (Termux)
```bash
pkg install python-pillow -y   # use pkg, not pip
```

### `pydantic-core` build fails
```bash
# Needs Rust — install first
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source ~/.cargo/env
pip install pydantic
```

### Demo mode only (no real API)
```
ANTHROPIC_API_KEY not set → all agents produce synthetic demo output
Set the key and restart to enable real Claude API calls
```

### SQLite database locked
```bash
rm ~/.aiox-core/session_memory_v5.db-shm
rm ~/.aiox-core/session_memory_v5.db-wal
```

---

## Updating

```bash
cd ailex-mythos-v5
git pull
pip install -r requirements_v5.txt --upgrade
```
