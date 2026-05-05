"""
AILEX Learn — Continuous learning loop.
Evaluates session output quality, extracts insights, writes to persistent memory.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

MEMORY_FILE = Path.home() / ".claude/projects/-data-data-com-termux-files-home/memory/ailex_session.md"
SESSION_JSON = Path(__file__).parent / "session_memory.json"


def evaluate_quality(contributions: list[dict], synthesis: dict) -> float:
    """
    Score the quality of a parallel agent run:
    - Average confidence of agents
    - Variance (low variance = consensus = higher quality)
    - Whether API was used (real > simulated)
    """
    if not contributions:
        return 0.5
    confs    = [c.get("confidence", 0.5) for c in contributions]
    avg_conf = sum(confs) / len(confs)
    variance = sum((c - avg_conf) ** 2 for c in confs) / len(confs)
    api_used = any(c.get("api_used") for c in contributions)

    quality = avg_conf * 0.6 + (1 - variance) * 0.3 + (0.1 if api_used else 0)
    return round(min(1.0, quality), 4)


def extract_learning(task: str, domain: str, contributions: list[dict], quality: float) -> str | None:
    """Extract a reusable learning if quality is high and insight is specific."""
    if quality < 0.78:
        return None
    top = max(contributions, key=lambda c: c.get("confidence", 0), default=None)
    if not top:
        return None
    insight = top.get("insight", "")
    if len(insight) < 20:
        return None
    return f"[{domain}] {top['agent']}: {insight} (conf={top['confidence']:.2f})"


def update_markdown_memory(domain: str, task: str, learning: str | None, quality: float) -> None:
    """
    Append learnings to ailex_session.md so AILEX loads them on next activation.
    """
    if not MEMORY_FILE.exists():
        return
    content = MEMORY_FILE.read_text()

    # Find or create ## Learnings section
    new_entry = f"- [{domain}] {task[:60]!r} → quality={quality:.2f}"
    if learning:
        new_entry += f"\n  - Insight: {learning}"

    if "## Learnings acumulados" in content:
        content = content.replace(
            "## Learnings acumulados",
            f"## Learnings acumulados\n{new_entry}"
        )
    else:
        content += f"\n## Learnings acumulados\n{new_entry}\n"

    MEMORY_FILE.write_text(content)


def update_json_memory(task: str, domain: str, quality: float, confidence: float, learning: str | None) -> None:
    """Persist to session_memory.json for statistical tracking."""
    data: dict = {"version": "5.0.0", "records": [], "learnings": []}
    if SESSION_JSON.exists():
        try:
            data = json.loads(SESSION_JSON.read_text())
        except Exception:
            pass

    data.setdefault("records", []).append({
        "request": task, "domain": domain,
        "confidence": round(confidence, 4), "quality": round(quality, 4),
        "timestamp": time.time(),
    })
    data["records"] = data["records"][-100:]

    if learning:
        data.setdefault("learnings", []).append({
            "domain": domain, "insight": learning,
            "confidence": round(confidence, 4), "timestamp": time.time(),
        })
        data["learnings"] = data["learnings"][-50:]

    SESSION_JSON.write_text(json.dumps(data, indent=2))


def run_learning_loop(task: str, domain: str, contributions: list[dict], synthesis: dict) -> dict:
    """
    Full learning loop — call after every parallel agent run.
    Returns learning summary.
    """
    quality     = evaluate_quality(contributions, synthesis)
    avg_conf    = sum(c.get("confidence", 0.5) for c in contributions) / max(len(contributions), 1)
    learning    = extract_learning(task, domain, contributions, quality)

    update_json_memory(task, domain, quality, avg_conf, learning)
    update_markdown_memory(domain, task, learning, quality)

    return {
        "quality":   quality,
        "confidence": round(avg_conf, 4),
        "learning":  learning,
        "persisted": True,
    }


def get_past_learnings(domain: str | None = None, limit: int = 5) -> list[str]:
    """Load past learnings for context injection at bootstrap."""
    data: dict = {}
    if SESSION_JSON.exists():
        try:
            data = json.loads(SESSION_JSON.read_text())
        except Exception:
            pass
    learnings = data.get("learnings", [])
    if domain:
        learnings = [l for l in learnings if l.get("domain") == domain]
    learnings.sort(key=lambda l: l.get("confidence", 0), reverse=True)
    return [l["insight"] for l in learnings[:limit] if "insight" in l]


def get_weak_domains() -> list[tuple[str, float]]:
    """Return domains with lowest avg confidence — where AILEX needs most work."""
    data: dict = {}
    if SESSION_JSON.exists():
        try:
            data = json.loads(SESSION_JSON.read_text())
        except Exception:
            pass
    records = data.get("records", [])
    stats: dict[str, list[float]] = {}
    for r in records[-50:]:
        d = r.get("domain", "code")
        stats.setdefault(d, []).append(r.get("confidence", 0.5))
    averages = [(d, sum(v)/len(v)) for d, v in stats.items()]
    return sorted(averages, key=lambda x: x[1])[:3]
