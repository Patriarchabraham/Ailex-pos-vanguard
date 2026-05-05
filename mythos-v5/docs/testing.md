# AILEX-MYTHOS — Testing

**File:** `ailex_mythos_v5/tests.py`

32 unit tests covering all major components.

---

## Running Tests

```bash
# From repo root
python ailex_mythos_core.py --test

# Or directly
python -W ignore::ResourceWarning -m ailex_mythos_v5.tests

# Verbose
python -W ignore::ResourceWarning -m ailex_mythos_v5.tests -v
```

---

## Test Suites

### TestPrelude (9 tests)
- English bug detection (`fix broken login` → domain=bug, action=fix)
- Portuguese language detection + implicit signals
- Multi-domain detection (secondary_domains populated)
- Vague ambiguity score > 0.5
- TF-IDF weight: short requests score higher per keyword
- Entropy ambiguity: clear requests < vague requests
- Embedding serializable (all values str/float/int)
- Portuguese "literalmente" implicit signal detection
- "melhorar" → action=improve

### TestHiddenState (5 tests)
- `rms_norm`: verify RMS = 1.0 after normalization
- EMA weights recent updates more heavily
- Circuit breaker opens at 3 failures
- Quality regression detection (drop > 0.05)
- Graves 2016 ACT: remainder ≈ 0.74, confidence ≈ 0.26 after halt_prob=0.3

### TestHaltingUnit (2 tests)
- Bug halts faster than architecture at loop 3
- Vague halts slower than documentation at loop 5

### TestConflictDetector (3 tests)
- DEX↔ARIA conflict detected when both active
- No conflict when only DEX+QUINN
- ARIA wins over DEX in architecture domain

### TestAgentPool (5 tests)
- Empty api_key + no env var → `available=False`
- `demo=True` → `available=False`
- Confidence parsing: 0.87 parsed correctly
- Missing confidence → returns 0.75 default
- Clamp: 1.50 → 0.97, 0.05 → 0.30

### TestPipeline (8 tests)
- Full run: confidence > 0.90, loops > 0, ORION activated
- Version in CodaOutput = "5.0.0"
- JSON output parseable with correct keys
- Concise output: single line, contains "AILEX-MYTHOS"
- Demo flag: `real_api = False`
- Token budget respected
- Tiered routing: DEX→opus, QUINN→haiku, ORION→sonnet
- SQLite memory: record count increases after each process() call

---

## Adding Tests

```python
# In tests.py, add to the appropriate TestCase class:

class TestPrelude(unittest.TestCase):
    def test_new_language(self):
        r = self.p.decode("correggere il login rotto")  # Italian
        self.assertEqual(r.detected_lang, "it")
        self.assertEqual(r.domain, "bug")
```

---

## Known Warnings

`ResourceWarning: unclosed database` — SQLite connections in test teardown.
Suppressed with `-W ignore::ResourceWarning`. Does not affect correctness.
