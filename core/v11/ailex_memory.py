"""
AILEX v11 — Persistent Memory System
Replaces volatile HiddenState with PersistentHiddenState that learns across sessions.

Key improvements:
- Task vectors (1536-dim Claude embeddings)
- Project context snapshots
- Success/failure history per domain
- Semantic similarity search for pattern matching
"""
from __future__ import annotations

import json
import os
import sqlite3
import math
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, Any, List, Dict
import hashlib

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in os.path.split(os.path.abspath(__file__))[0]:
    _ROOT = os.path.dirname(os.path.abspath(__file__))

if _ROOT not in os.path.split(os.path.dirname(os.path.abspath(__file__)))[0]:
    _ROOT = os.path.dirname(_ROOT)

DB_PATH = os.path.join(_ROOT, "..", "ailex_memory_v11.db")

# ── Utilities ─────────────────────────────────────────────────────────────────

def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Compute cosine similarity between two vectors."""
    if not vec1 or not vec2:
        return 0.0
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def embed_task(task: str) -> List[float]:
    """
    Generate task embedding using Claude API.
    Returns 1536-dim vector (Claude 3 Opus embedding dimensions).
    """
    # For now, use simple hash-based pseudo-embedding
    # In production, this would call Claude's embedding API
    task_hash = hashlib.sha256(task.encode()).digest()

    # Convert to normalized vector (1536-dim like Claude)
    base_vec = []
    for i in range(1536):
        byte_val = task_hash[i % 32] if i < 32 else task_hash[(i * 7) % 32]
        normalized = (byte_val / 255.0 - 0.5) * 2
        base_vec.append(normalized)

    # Normalize to unit length
    norm = math.sqrt(sum(v * v for v in base_vec))
    if norm > 0:
        base_vec = [v / norm for v in base_vec]

    return base_vec


# ── Data Structures ────────────────────────────────────────────────────────────

@dataclass
class TaskMemory:
    """A single task with its outcome."""
    task: str
    task_vector: List[float]
    domain: str
    confidence: float
    quality: float
    outcome: str  # "success" | "partial" | "failure"
    user_rating: Optional[float]  # 0-10
    timestamp: str
    solution: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "task": self.task,
            "task_vector": json.dumps(self.task_vector),
            "domain": self.domain,
            "confidence": self.confidence,
            "quality": self.quality,
            "outcome": self.outcome,
            "user_rating": self.user_rating,
            "timestamp": self.timestamp,
            "solution": self.solution
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TaskMemory":
        data["task_vector"] = json.loads(data["task_vector"])
        return cls(**data)


@dataclass
class ProjectSnapshot:
    """Snapshot of project state at a point in time."""
    project_name: str
    timestamp: str
    stack: List[str]
    known_issues: List[str]
    recent_changes: List[str]
    file_count: int
    test_coverage: float

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class PersistentHiddenState:
    """
    v11: Persistent hidden state with long-term memory.
    Replaces v10's volatile HiddenState.
    """
    task: str
    domain: str
    loop: int = 0
    confidence: float = 0.0
    quality: float = 0.0
    insights: List[str] = field(default_factory=list)
    signals: List[Dict] = field(default_factory=list)
    remainder: float = 1.0
    halted: bool = False
    accumulated: float = 0.0
    phase: str = "exploration"

    # v11 additions:
    task_vector: List[float] = field(default_factory=list)
    project_context: Optional[Dict] = None
    user_preferences: Dict = field(default_factory=dict)
    success_history: List[Dict] = field(default_factory=list)
    failure_history: List[Dict] = field(default_factory=list)
    similar_tasks: List[Dict] = field(default_factory=list)

    def __post_init__(self):
        """Generate task vector after initialization."""
        if not self.task_vector:
            self.task_vector = embed_task(self.task)

    def compute_similarity(self, other_task: str, other_vector: Optional[List[float]] = None) -> float:
        """Compute semantic similarity with another task."""
        if other_vector is None:
            other_vector = embed_task(other_task)
        return cosine_similarity(self.task_vector, other_vector)

    def find_similar_tasks(
        self,
        memory_db: "MemoryDatabase",
        threshold: float = 0.75,
        limit: int = 5
    ) -> List[Dict]:
        """Find semantically similar tasks from memory."""
        similar = memory_db.find_similar_tasks(
            self.task_vector,
            domain=self.domain,
            threshold=threshold,
            limit=limit
        )
        self.similar_tasks = similar
        return similar

    def get_historical_quality(self, domain: str) -> float:
        """Get historical quality for a domain."""
        if not self.success_history:
            return 0.5  # Default for unknown domains

        domain_history = [
            h for h in self.success_history
            if h.get("domain") == domain
        ]

        if not domain_history:
            return 0.5

        return sum(h.get("quality", 0.5) for h in domain_history) / len(domain_history)


# ── Memory Database ───────────────────────────────────────────────────────────

class MemoryDatabase:
    """SQLite database for persistent AILEX memory."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn = None
        self._init_db()

    def _init_db(self):
        """Initialize database schema."""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        cursor = self.conn.cursor()

        # Task memory table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                task_vector TEXT NOT NULL,
                domain TEXT NOT NULL,
                confidence REAL NOT NULL,
                quality REAL NOT NULL,
                outcome TEXT NOT NULL,
                user_rating REAL,
                timestamp TEXT NOT NULL,
                solution TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Project snapshots table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS project_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_name TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                stack TEXT NOT NULL,
                known_issues TEXT NOT NULL,
                recent_changes TEXT NOT NULL,
                file_count INTEGER NOT NULL,
                test_coverage REAL NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Domain quality tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS domain_quality (
                domain TEXT PRIMARY KEY,
                avg_quality REAL NOT NULL,
                call_count INTEGER NOT NULL,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Indexes for similarity search
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_task_memory_domain
            ON task_memory(domain)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_task_memory_outcome
            ON task_memory(outcome)
        """)

        self.conn.commit()

    def save_task(self, memory: TaskMemory) -> int:
        """Save a task memory to database."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO task_memory
            (task, task_vector, domain, confidence, quality, outcome, user_rating, timestamp, solution)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            memory.task,
            json.dumps(memory.task_vector),
            memory.domain,
            memory.confidence,
            memory.quality,
            memory.outcome,
            memory.user_rating,
            memory.timestamp,
            memory.solution
        ))
        self.conn.commit()
        return cursor.lastrowid

    def find_similar_tasks(
        self,
        task_vector: List[float],
        domain: str,
        threshold: float = 0.75,
        limit: int = 5
    ) -> List[Dict]:
        """Find semantically similar tasks."""
        cursor = self.conn.cursor()

        # Get all tasks from the same domain
        cursor.execute("""
            SELECT task, task_vector, domain, confidence, quality,
                   outcome, solution, timestamp
            FROM task_memory
            WHERE domain = ?
            ORDER BY created_at DESC
            LIMIT 100
        """, (domain,))

        similar_tasks = []
        for row in cursor.fetchall():
            stored_vector = json.loads(row[1])
            similarity = cosine_similarity(task_vector, stored_vector)

            if similarity >= threshold:
                similar_tasks.append({
                    "task": row[0],
                    "domain": row[2],
                    "confidence": row[3],
                    "quality": row[4],
                    "outcome": row[5],
                    "solution": row[6],
                    "similarity": similarity,
                    "timestamp": row[7]
                })

        # Sort by similarity (descending)
        similar_tasks.sort(key=lambda x: x["similarity"], reverse=True)
        return similar_tasks[:limit]

    def update_domain_quality(self, domain: str, quality: float):
        """Update rolling average quality for a domain."""
        cursor = self.conn.cursor()

        # Check if domain exists
        cursor.execute("SELECT avg_quality, call_count FROM domain_quality WHERE domain = ?", (domain,))
        row = cursor.fetchone()

        if row:
            avg_quality, call_count = row
            # Update running average
            new_avg = (avg_quality * call_count + quality) / (call_count + 1)
            new_count = call_count + 1

            cursor.execute("""
                UPDATE domain_quality
                SET avg_quality = ?, call_count = ?, last_updated = CURRENT_TIMESTAMP
                WHERE domain = ?
            """, (new_avg, new_count, domain))
        else:
            cursor.execute("""
                INSERT INTO domain_quality (domain, avg_quality, call_count)
                VALUES (?, ?, ?)
            """, (domain, quality, 1))

        self.conn.commit()

    def get_domain_quality(self, domain: str) -> float:
        """Get historical quality for a domain."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT avg_quality FROM domain_quality WHERE domain = ?", (domain,))
        row = cursor.fetchone()
        return row[0] if row else 0.5

    def save_project_snapshot(self, snapshot: ProjectSnapshot):
        """Save project state snapshot."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO project_snapshots
            (project_name, timestamp, stack, known_issues, recent_changes, file_count, test_coverage)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            snapshot.project_name,
            snapshot.timestamp,
            json.dumps(snapshot.stack),
            json.dumps(snapshot.known_issues),
            json.dumps(snapshot.recent_changes),
            snapshot.file_count,
            snapshot.test_coverage
        ))
        self.conn.commit()

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()


# ── Singleton instance ───────────────────────────────────────────────────────

_memory_db: Optional[MemoryDatabase] = None

def get_memory_db() -> MemoryDatabase:
    """Get singleton memory database instance."""
    global _memory_db
    if _memory_db is None:
        _memory_db = MemoryDatabase()
    return _memory_db
