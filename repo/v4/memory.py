"""v4 — Episodic + Session Memory with persistence and similarity recall"""
from __future__ import annotations
import json
import math
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import VERSION

MEMORY_PATH = os.path.join(os.path.dirname(__file__), "..", "session_memory_v4.json")

# Known causal patterns for root-cause reasoning injection
CAUSAL_PATTERNS: dict[str, list[str]] = {
    "broken": ["stale closure", "missing await", "null reference", "state mutation"],
    "login":  ["token expiry", "session invalidation", "CORS header missing", "auth middleware order"],
    "crash":  ["unhandled promise rejection", "null dereference", "stack overflow", "OOM"],
    "slow":   ["N+1 query", "missing index", "no pagination", "synchronous I/O blocking"],
    "auth":   ["JWT expiry too short", "refresh token not rotating", "CORS policy", "cookie SameSite"],
    "deploy": ["env var missing", "build cache stale", "wrong Node version", "port conflict"],
    "mobile": ["viewport units miscalculated", "touch event not propagating", "fixed position bug on iOS"],
    "type":   ["any cast hiding error", "missing null check", "incorrect generic constraint"],
    "test":   ["mocking too deep", "async not awaited in test", "test pollution via shared state"],
    "schema": ["migration not run", "missing index on FK", "nullable field unexpected", "wrong cascade"],
}


def causal_hints(request: str) -> list[str]:
    """Inject known causal patterns based on request keywords."""
    text = request.lower()
    hints: list[str] = []
    for keyword, causes in CAUSAL_PATTERNS.items():
        if keyword in text:
            hints.extend(causes[:2])
    return list(dict.fromkeys(hints))[:4]  # deduplicated, max 4


# ── Similarity ────────────────────────────────────────────────────────────────

def _token_overlap(a: str, b: str) -> float:
    """Jaccard similarity between token sets."""
    ta = set(re.findall(r"\w+", a.lower()))
    tb = set(re.findall(r"\w+", b.lower()))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


# ── Episodic Memory ───────────────────────────────────────────────────────────

@dataclass
class EpisodicRecord:
    request:           str
    domain:            str
    secondary_domains: list[str]
    loops_run:         int
    confidence:        float
    quality:           float
    key_insights:      list[str]   # top insights from the pipeline
    workspace_summary: str         # final global workspace state
    timestamp:         float = field(default_factory=time.time)
    version:           str   = VERSION


class EpisodicMemory:
    """
    Stores concrete past pipeline runs.
    Recall by similarity to current request — injects relevant past experience as context.
    """

    def __init__(self, persist_path: str = MEMORY_PATH, max_records: int = 500):
        self.persist_path = persist_path
        self.max_records  = max_records
        self.records:      list[EpisodicRecord] = []
        self.domain_stats: dict[str, dict]      = {}
        self._load()

    def store(self, rec: EpisodicRecord) -> None:
        self.records.append(rec)
        if len(self.records) > self.max_records:
            self.records = self.records[-self.max_records:]
        # Update domain stats
        s = self.domain_stats.setdefault(rec.domain, {
            "calls": 0, "avg_loops": 0.0, "avg_confidence": 0.0, "avg_quality": 0.0
        })
        n = s["calls"]
        s["avg_loops"]      = (s["avg_loops"] * n + rec.loops_run) / (n + 1)
        s["avg_confidence"] = (s["avg_confidence"] * n + rec.confidence) / (n + 1)
        s["avg_quality"]    = (s["avg_quality"] * n + rec.quality) / (n + 1)
        s["calls"]          = n + 1
        self._save()

    def recall(self, request: str, domain: str, top_k: int = 3) -> list[EpisodicRecord]:
        """Return top-K most similar past experiences."""
        if not self.records:
            return []
        scored = []
        for rec in self.records[-200:]:  # only scan recent
            text_sim   = _token_overlap(request, rec.request)
            domain_sim = 1.0 if rec.domain == domain else 0.3
            recency    = math.exp(-0.01 * (time.time() - rec.timestamp) / 3600)  # decay over hours
            score = text_sim * 0.5 + domain_sim * 0.3 + recency * 0.2
            if score > 0.1:
                scored.append((score, rec))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [r for _, r in scored[:top_k]]

    def recall_context_str(self, request: str, domain: str) -> str:
        """Human-readable context string from episodic recall."""
        past = self.recall(request, domain, top_k=2)
        if not past:
            return "(no relevant past experience)"
        parts = []
        for rec in past:
            summary = rec.workspace_summary[:100] if rec.workspace_summary else rec.key_insights[0] if rec.key_insights else ""
            parts.append(f"[{rec.domain} T={rec.loops_run}] {summary}")
        return " / ".join(parts)

    def suggest_min_loops(self, domain: str) -> int:
        s = self.domain_stats.get(domain)
        if not s or s["calls"] < 2:
            return 1
        return max(1, int(s["avg_loops"] * 0.4))

    def calibrate_curves(self, domain_curves: dict) -> None:
        """Nudge sigmoid midpoints toward observed average loop counts."""
        for domain, stats in self.domain_stats.items():
            if stats["calls"] >= 3 and domain in domain_curves:
                observed = stats["avg_loops"]
                curr_mid, stp = domain_curves[domain]
                new_mid = curr_mid + 0.10 * (observed - curr_mid)
                domain_curves[domain] = (round(new_mid, 2), stp)

    def summary(self) -> str:
        if not self.records:
            return "No episodic history."
        lines = [f"Episodic Memory v{VERSION}: {len(self.records)} records ({self.persist_path})"]
        for domain, s in sorted(self.domain_stats.items(), key=lambda x: -x[1]["calls"]):
            if s["calls"] > 0:
                lines.append(
                    f"  {domain:15s} | n={s['calls']:3d} | avg_T={s['avg_loops']:.1f} | "
                    f"conf={s['avg_confidence']:.3f} | quality={s['avg_quality']:.3f}"
                )
        return "\n".join(lines)

    def _save(self) -> None:
        try:
            data = {
                "version":      VERSION,
                "domain_stats": self.domain_stats,
                "records": [
                    {"request": r.request, "domain": r.domain,
                     "secondary_domains": r.secondary_domains,
                     "loops_run": r.loops_run, "confidence": r.confidence,
                     "quality": r.quality, "key_insights": r.key_insights,
                     "workspace_summary": r.workspace_summary,
                     "timestamp": r.timestamp, "version": r.version}
                    for r in self.records[-100:]
                ],
            }
            Path(self.persist_path).parent.mkdir(parents=True, exist_ok=True)
            with open(self.persist_path, "w") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass

    def _load(self) -> None:
        if not os.path.exists(self.persist_path):
            return
        try:
            with open(self.persist_path) as f:
                data = json.load(f)
            self.domain_stats = data.get("domain_stats", {})
            for r in data.get("records", []):
                self.records.append(EpisodicRecord(**{
                    k: r.get(k, "") for k in EpisodicRecord.__dataclass_fields__
                    if k != "timestamp"
                }, timestamp=r.get("timestamp", time.time())))
        except (json.JSONDecodeError, KeyError, TypeError):
            pass
