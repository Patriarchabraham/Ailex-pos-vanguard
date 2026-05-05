# Contributing to AILEX-MYTHOS

---

## Project Structure

```
ailex_mythos_v6/   ← active development (v6)
ailex_mythos_v5/   ← stable (v5, minimal changes)
docs/              ← documentation
```

---

## Development Setup

```bash
git clone https://github.com/Patriarchabraham/ailex-mythos-v5.git
cd ailex-mythos-v5
pip install -r requirements_v5.txt
```

---

## Running Tests

Always run tests before submitting:

```bash
# v6
python -W ignore::ResourceWarning -m ailex_mythos_v6.tests -v

# v5
python -W ignore::ResourceWarning -m ailex_mythos_v5.tests -v
```

All tests must pass (27/27 v6, 32/32 v5).

---

## Adding a New Agent (v6)

1. Add persona to `AGENT_PERSONAS` in `agents.py`
2. Add model tier to `AGENT_MODEL_TIER` in `config.py`
3. Add domain affinity entries to `DOMAIN_AFFINITY` in `agents.py`
4. Add specialists to `SPECIALIST_DEFS` in `config.py` (optional)
5. Add conflict pairs to `CONFLICT_PAIRS` in `agents.py` (if needed)
6. Add test to `tests.py`

---

## Adding a New Neural Layer

1. Create a class `LN_LayerName` in `neural_layers.py`
2. Add it to `NeuralLayerBundle.__init__()` and `NeuralLayerOutput`
3. Call it in `process_pre_loop()` or `process_post_orion()`
4. Add test in `tests.py`

---

## Adding a New Domain

1. Add to `Domain` Literal in `types.py`
2. Add to `DOMAINS` list
3. Add keywords to `_DOMAIN_SIGNALS` in `prelude.py`
4. Add `domain_curves` entry in `config.py`
5. Add `domain_validation` entry in `config.py`
6. Add domain affinity entries in `agents.py`

---

## Code Style

- Python 3.10+
- Pydantic v2 `BaseModel` for data types
- `asyncio.gather` for parallel execution
- No type: ignore except where unavoidable (async client)
- Tests: `unittest.TestCase`, no pytest required

---

## Commit Format

```
feat: add new agent BRAHMA for philosophical grounding
fix: L9 Jaccard similarity fails on empty requests
docs: update neural layers reference for L15
test: add TestChaos.test_parse_major
```
