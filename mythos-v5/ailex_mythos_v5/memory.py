"""
AILEX-MYTHOS v5 — memory.py
SQLite-based session memory with JSON migration.
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from typing import Dict, Optional

from .config import MEMORY_DB, MEMORY_JSON, VERSION, MythosCognitiveConfig


class SessionMemory:
    def __init__(self, db_path: str = MEMORY_DB):
        self.db_path = db_path
        self.conn    = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        self._migrate_from_json()

    def _init_schema(self) -> None:
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS records (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                request    TEXT NOT NULL,
                domain     TEXT NOT NULL,
                loops      INTEGER,
                confidence REAL,
                quality    REAL,
                ts         REAL
            );
            CREATE TABLE IF NOT EXISTS domain_stats (
                domain         TEXT PRIMARY KEY,
                calls          INTEGER DEFAULT 0,
                avg_loops      REAL    DEFAULT 0.0,
                avg_confidence REAL    DEFAULT 0.0,
                avg_quality    REAL    DEFAULT 0.0
            );
            CREATE INDEX IF NOT EXISTS idx_records_domain ON records(domain);
            CREATE INDEX IF NOT EXISTS idx_records_ts     ON records(ts);
        """)
        self.conn.commit()

    def _migrate_from_json(self) -> None:
        if not os.path.exists(MEMORY_JSON):
            return
        already = self.conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        if already > 0:
            return
        try:
            with open(MEMORY_JSON) as f:
                data = json.load(f)
            records = data.get("records", [])
            for r in records:
                self.conn.execute(
                    "INSERT INTO records(request, domain, loops, confidence, quality, ts) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (r.get("request",""), r.get("domain","vague"),
                     r.get("loops_run",1), r.get("confidence",0.7),
                     r.get("quality",0.7), r.get("timestamp", time.time())),
                )
            for domain, stats in data.get("domain_stats", {}).items():
                self.conn.execute(
                    "INSERT OR REPLACE INTO domain_stats VALUES (?,?,?,?,?)",
                    (domain, stats.get("calls",0), stats.get("avg_loops",0.0),
                     stats.get("avg_confidence",0.0), stats.get("avg_quality",0.0)),
                )
            self.conn.commit()
        except (json.JSONDecodeError, KeyError, TypeError, OSError):
            pass

    def record(self, req: str, domain: str, loops: int, conf: float, quality: float) -> None:
        self.conn.execute(
            "INSERT INTO records(request, domain, loops, confidence, quality, ts) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (req, domain, loops, conf, quality, time.time()),
        )
        # Upsert domain_stats using incremental average
        row = self.conn.execute(
            "SELECT calls, avg_loops, avg_confidence, avg_quality FROM domain_stats WHERE domain=?",
            (domain,),
        ).fetchone()
        if row:
            n = row["calls"]
            self.conn.execute(
                "UPDATE domain_stats SET "
                "calls=?, avg_loops=?, avg_confidence=?, avg_quality=? WHERE domain=?",
                (
                    n + 1,
                    (row["avg_loops"] * n + loops) / (n + 1),
                    (row["avg_confidence"] * n + conf) / (n + 1),
                    (row["avg_quality"] * n + quality) / (n + 1),
                    domain,
                ),
            )
        else:
            self.conn.execute(
                "INSERT INTO domain_stats VALUES (?,?,?,?,?)",
                (domain, 1, float(loops), conf, quality),
            )
        self.conn.commit()

    def calibrate_curves(self, cfg: MythosCognitiveConfig) -> None:
        rows = self.conn.execute(
            "SELECT domain, calls, avg_loops FROM domain_stats WHERE calls >= 3"
        ).fetchall()
        for row in rows:
            domain = row["domain"]
            if domain in cfg.domain_curves:
                curr_mid, stp = cfg.domain_curves[domain]
                new_mid = curr_mid + 0.10 * (row["avg_loops"] - curr_mid)
                cfg.domain_curves[domain] = (round(new_mid, 2), stp)

    def suggest_min_loops(self, domain: str) -> int:
        row = self.conn.execute(
            "SELECT calls, avg_loops FROM domain_stats WHERE domain=?", (domain,)
        ).fetchone()
        if not row or row["calls"] < 2:
            return 1
        return max(1, int(row["avg_loops"] * 0.4))

    def summary(self) -> str:
        total = self.conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        lines = [f"Session v{VERSION}: {total} calls  db={self.db_path}"]
        rows = self.conn.execute(
            "SELECT domain, calls, avg_loops, avg_confidence, avg_quality "
            "FROM domain_stats ORDER BY calls DESC"
        ).fetchall()
        for row in rows:
            if row["calls"] > 0:
                lines.append(
                    f"  {row['domain']:15s} | n={row['calls']:3d} | "
                    f"avg_T={row['avg_loops']:.1f} | "
                    f"conf={row['avg_confidence']:.3f} | "
                    f"quality={row['avg_quality']:.3f}"
                )
        return "\n".join(lines)

    def domain_detail(self, domain: str) -> str:
        row = self.conn.execute(
            "SELECT * FROM domain_stats WHERE domain=?", (domain,)
        ).fetchone()
        if not row:
            return f"No data for domain '{domain}'"
        recent = self.conn.execute(
            "SELECT request, loops, confidence, quality FROM records "
            "WHERE domain=? ORDER BY ts DESC LIMIT 5",
            (domain,),
        ).fetchall()
        lines = [
            f"Domain: {domain}",
            f"  calls={row['calls']}  avg_T={row['avg_loops']:.1f}  "
            f"conf={row['avg_confidence']:.3f}  quality={row['avg_quality']:.3f}",
            "Recent:",
        ]
        for r in recent:
            lines.append(
                f"  [{r['loops']}T c={r['confidence']:.2f} q={r['quality']:.2f}] "
                f"{r['request'][:60]}"
            )
        return "\n".join(lines)

    def close(self) -> None:
        self.conn.close()

    def __del__(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
