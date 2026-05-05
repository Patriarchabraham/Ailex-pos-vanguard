# AILEX-MYTHOS — Session Memory

**File:** `ailex_mythos_v5/memory.py`

---

## Overview

SQLite-based session memory persists call history and domain statistics across sessions. Uses stdlib `sqlite3` — no extra dependencies.

**Database:** `~/.aiox-core/session_memory_v5.db` (WAL mode for concurrent reads)

---

## Schema

```sql
CREATE TABLE records (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    request    TEXT NOT NULL,
    domain     TEXT NOT NULL,
    loops      INTEGER,
    confidence REAL,
    quality    REAL,
    ts         REAL              -- Unix timestamp
);
CREATE INDEX idx_records_domain ON records(domain);
CREATE INDEX idx_records_ts     ON records(ts);

CREATE TABLE domain_stats (
    domain         TEXT PRIMARY KEY,
    calls          INTEGER DEFAULT 0,
    avg_loops      REAL    DEFAULT 0.0,
    avg_confidence REAL    DEFAULT 0.0,
    avg_quality    REAL    DEFAULT 0.0
);
```

---

## Auto-migration from JSON

On first run, if `session_memory.json` exists and `records` table is empty, the memory module automatically imports all historical records and domain stats.

---

## API

```python
from ailex_mythos_v5.memory import SessionMemory

mem = SessionMemory()  # opens/creates DB, runs migration

# Record a call
mem.record(
    req="fix broken login",
    domain="bug",
    loops=4,
    conf=0.996,
    quality=0.695,
)

# Get summary of all domains
print(mem.summary())
# Session v5.0.0: 80 calls  db=...
#   bug             | n= 19 | avg_T=4.0 | conf=0.996 | quality=0.695
#   deploy          | n= 15 | avg_T=4.8 | conf=0.997 | quality=0.636

# Get detail for one domain
print(mem.domain_detail("bug"))

# Suggest minimum loops based on history
min_t = mem.suggest_min_loops("architecture")  # e.g. 3

# Calibrate domain_curves from observed data
mem.calibrate_curves(cfg)  # nudges midpoints 10% toward avg_loops
```

---

## calibrate_curves

After ≥3 calls in a domain, the observed average loop count is used to nudge the sigmoid midpoint:

```python
new_midpoint = current_midpoint + 0.10 × (observed_avg_loops - current_midpoint)
```

This means the system learns per-domain complexity from real usage.

---

## Context Manager

```python
with SessionMemory() as mem:
    mem.record(...)
# connection closed automatically
```

---

## WAL Mode

```sql
PRAGMA journal_mode=WAL;
```
Write-Ahead Logging allows concurrent reads during writes — important for MCP server usage where multiple tools may query simultaneously.
