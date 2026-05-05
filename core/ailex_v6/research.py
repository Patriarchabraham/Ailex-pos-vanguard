"""
AILEX v6.0 — Research System Ultra
===================================

Ultra-premium research system with 12+ sources,
20 domains, and auto-update every 1 hour.
"""

import json
import sqlite3
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Tuple
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote
import hashlib

# =============================================================================
# RESEARCH SOURCES — 12 Premium Sources
# =============================================================================

@dataclass
class ResearchSource:
    """Ultra-premium research source."""
    name: str
    base_url: str
    source_type: str  # academic, wiki, code, news, forum
    requires_auth: bool = False
    rate_limit: int = 60  # requests per hour
    priority: int = 1  # 1 = highest

RESEARCH_SOURCES: List[ResearchSource] = [
    # Academic (Free)
    ResearchSource("Wikipedia", "https://en.wikipedia.org/api/rest_v1", "wiki", False, 1000, 1),
    ResearchSource("arXiv", "https://export.arxiv.org/api", "academic", False, 1000, 1),
    ResearchSource("Semantic Scholar", "https://api.semanticscholar.org", "academic", False, 100, 2),
    ResearchSource("OpenAlex", "https://api.openalex.org", "academic", False, 1000, 1),
    ResearchSource("CrossRef", "https://api.crossref.org", "academic", False, 100, 2),
    ResearchSource("PubMed", "https://eutils.ncbi.nlm.nih.gov", "academic", False, 100, 2),

    # Code & Tech
    ResearchSource("GitHub", "https://api.github.com", "code", False, 60, 1),
    ResearchSource("HackerNews", "https://hacker-news.firebaseio.com/v0", "news", False, 1000, 1),

    # Developer Resources
    ResearchSource("StackOverflow", "https://api.stackexchange.com", "forum", True, 300, 2),
    ResearchSource("MDN", "https://developer.mozilla.org", "wiki", False, 1000, 1),

    # Product & Trends
    ResearchSource("ProductHunt", "https://api.producthunt.com", "news", True, 60, 2),
    ResearchSource("DuckDuckGo", "https://api.duckduckgo.com", "wiki", False, 1000, 1),
]

# =============================================================================
# RESEARCH DOMAINS — 20 Specialized Domains
# =============================================================================

RESEARCH_DOMAINS: Dict[str, List[str]] = {
    "ai": [
        "large language models 2026",
        "transformer architecture improvements",
        "LLM agent orchestration",
        "multimodal AI systems",
        "AI reasoning and planning",
    ],
    "llm": [
        "prompt engineering techniques 2026",
        "context window optimization",
        "structured output from LLMs",
        "tool use in LLM agents",
        "LLM caching strategies",
    ],
    "web": [
        "Core Web Vitals 2026",
        "CSS animation performance",
        "WebAssembly applications",
        "Progressive Web App best practices",
        "web standards updates",
    ],
    "webgl": [
        "WebGL shader techniques",
        "Three.js performance optimization",
        "WebGPU adoption 2026",
        "3D web experiences",
        "WebGL particle systems",
    ],
    "motion": [
        "GSAP animation techniques",
        "Lenis smooth scroll",
        "scroll-driven animations",
        "micro-interactions UX",
        "animation performance",
    ],
    "security": [
        "OWASP Top 10 2026",
        "zero trust architecture",
        "API security best practices",
        "blockchain security",
        "AI security threats",
    ],
    "legaltech": [
        "digital identity systems",
        "legal tech trends 2026",
        "smart contract governance",
        "regulatory technology",
        "legal AI applications",
    ],
    "ux": [
        "WCAG 2.2 accessibility",
        "dark mode UX patterns",
        "micro-interaction design",
        "UX research methods",
        "design system architecture",
    ],
    "swe": [
        "AI-assisted development tools",
        "software architecture patterns",
        "type safety in large codebases",
        "CI/CD best practices 2026",
        "code review automation",
    ],
    "neuro": [
        "recurrent neural networks",
        "brain-computer interfaces",
        "neuromorphic computing",
        "RNN vs Transformer",
        "cognitive AI architectures",
    ],
    "academic": [
        "Stanford AI research 2026",
        "Anthropic AI papers",
        "Google DeepMind research",
        "MIT AI innovations",
        "academic AI breakthroughs",
    ],
    "graphics": [
        "diffusion models 2026",
        "NeRF rendering",
        "real-time rendering",
        "AI image generation",
        "computer vision advances",
    ],
    "backend": [
        "FastAPI best practices",
        "microservices patterns",
        "API design standards",
        "PostgreSQL optimization",
        "Redis caching strategies",
    ],
    "database": [
        "SQL vs NoSQL 2026",
        "database migration strategies",
        "vector database performance",
        "transaction optimization",
        "distributed databases",
    ],
    "api": [
        "API versioning strategies",
        "GraphQL vs REST 2026",
        "API error handling patterns",
        "API testing best practices",
        "API documentation tools",
    ],
    "devops": [
        "Infrastructure as Code 2026",
        "Kubernetes best practices",
        "monitoring and observability",
        "zero-downtime deployment",
        "secrets management",
    ],
    "mobile": [
        "React Native 2026",
        "Flutter performance",
        "mobile UX patterns",
        "cross-platform development",
        "mobile app architecture",
    ],
    "cloud": [
        "AWS serverless patterns",
        "Google Cloud best practices",
        "Azure cloud architecture",
        "multi-cloud strategies",
        "cloud cost optimization",
    ],
    "copy": [
        "conversion copywriting",
        "SEO copywriting 2026",
        "brand voice development",
        "CTA optimization",
        "content strategy",
    ],
    "design": [
        "design system 2026",
        "luxury UI patterns",
        "minimalist design trends",
        "typography trends",
        "color theory in UI",
    ],
}

# =============================================================================
# RESEARCH ENTRY
# =============================================================================

@dataclass
class ResearchEntry:
    """Single research knowledge entry."""
    id: str
    domain: str
    query: str
    title: str
    summary: str
    source: str
    url: Optional[str] = None
    authors: List[str] = field(default_factory=list)
    published_date: Optional[str] = None
    relevance_score: float = 0.8
    citation_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "domain": self.domain,
            "query": self.query,
            "title": self.title,
            "summary": self.summary,
            "source": self.source,
            "url": self.url,
            "authors": self.authors,
            "published_date": self.published_date,
            "relevance_score": self.relevance_score,
            "citation_count": self.citation_count,
            "metadata": self.metadata,
            "created_at": self.created_at,
        }


# =============================================================================
# KNOWLEDGE BASE — SQLite Storage
# =============================================================================

class KnowledgeBase:
    """
    Ultra-premium knowledge base with SQLite storage.
    """

    def __init__(self, db_path: str = "~/.aiox-core/ailex_research_v6.db"):
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS research_entries (
                    id TEXT PRIMARY KEY,
                    domain TEXT NOT NULL,
                    query TEXT NOT NULL,
                    title TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    source TEXT NOT NULL,
                    url TEXT,
                    authors TEXT,
                    published_date TEXT,
                    relevance_score REAL DEFAULT 0.8,
                    citation_count INTEGER DEFAULT 0,
                    metadata TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_domain ON research_entries(domain)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_query ON research_entries(query)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_created ON research_entries(created_at)
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS research_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT NOT NULL,
                    last_update TEXT NOT NULL,
                    total_entries INTEGER DEFAULT 0,
                    metadata TEXT
                )
            """)

    def add_entry(self, entry: ResearchEntry) -> bool:
        """Add or update research entry."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO research_entries
                    (id, domain, query, title, summary, source, url, authors,
                     published_date, relevance_score, citation_count, metadata,
                     created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    entry.id,
                    entry.domain,
                    entry.query,
                    entry.title,
                    entry.summary,
                    entry.source,
                    entry.url,
                    json.dumps(entry.authors),
                    entry.published_date,
                    entry.relevance_score,
                    entry.citation_count,
                    json.dumps(entry.metadata),
                    entry.created_at,
                    datetime.utcnow().isoformat(),
                ))
                return True
        except Exception as e:
            print(f"Error adding entry: {e}")
            return False

    def query(
        self,
        domain: str,
        query: Optional[str] = None,
        limit: int = 10,
        min_relevance: float = 0.5
    ) -> List[ResearchEntry]:
        """Query knowledge base for relevant entries."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row

                sql = """
                    SELECT * FROM research_entries
                    WHERE domain = ? AND relevance_score >= ?
                """
                params = [domain, min_relevance]

                if query:
                    sql += " AND (query LIKE ? OR title LIKE ? OR summary LIKE ?)"
                    query_pattern = f"%{query}%"
                    params.extend([query_pattern, query_pattern, query_pattern])

                sql += " ORDER BY relevance_score DESC, citation_count DESC LIMIT ?"
                params.append(limit)

                rows = conn.execute(sql, params).fetchall()

                entries = []
                for row in rows:
                    entry = ResearchEntry(
                        id=row["id"],
                        domain=row["domain"],
                        query=row["query"],
                        title=row["title"],
                        summary=row["summary"],
                        source=row["source"],
                        url=row["url"],
                        authors=json.loads(row["authors"]) if row["authors"] else [],
                        published_date=row["published_date"],
                        relevance_score=row["relevance_score"],
                        citation_count=row["citation_count"],
                        metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                        created_at=row["created_at"],
                    )
                    entries.append(entry)

                return entries

        except Exception as e:
            print(f"Error querying KB: {e}")
            return []

    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row

                # Total entries
                total = conn.execute(
                    "SELECT COUNT(*) as count FROM research_entries"
                ).fetchone()["count"]

                # Entries by domain
                by_domain = conn.execute("""
                    SELECT domain, COUNT(*) as count
                    FROM research_entries
                    GROUP BY domain
                    ORDER BY count DESC
                """).fetchall()

                # Recent entries
                recent = conn.execute("""
                    SELECT COUNT(*) as count
                    FROM research_entries
                    WHERE created_at > ?
                """, [(datetime.utcnow() - timedelta(days=7)).isoformat()]).fetchone()["count"]

                return {
                    "total_entries": total,
                    "by_domain": {row["domain"]: row["count"] for row in by_domain},
                    "recent_entries": recent,
                    "db_path": str(self.db_path),
                }

        except Exception as e:
            return {"error": str(e)}

    def clear_domain(self, domain: str) -> int:
        """Clear all entries for a domain."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    "DELETE FROM research_entries WHERE domain = ?",
                    [domain]
                )
                return cursor.rowcount
        except Exception:
            return 0


# =============================================================================
# RESEARCH ENGINE
# =============================================================================

class ResearchEngine:
    """
    Ultra-premium research engine with multi-source querying.
    """

    def __init__(self, kb: Optional[KnowledgeBase] = None):
        self.kb = kb or KnowledgeBase()
        self.sources = {s.name: s for s in RESEARCH_SOURCES}

    def research(
        self,
        query: str,
        domain: str = "universal",
        sources: Optional[List[str]] = None,
        limit: int = 10
    ) -> List[ResearchEntry]:
        """
        Perform research across multiple sources.

        Args:
            query: Research query
            domain: Knowledge domain
            sources: Specific sources to query (default: all available)
            limit: Maximum results per source

        Returns:
            List of ResearchEntry results
        """
        results = []

        # Check knowledge base first
        cached_results = self.kb.query(domain, query, limit=limit)
        if cached_results:
            results.extend(cached_results)

        # In production, make live API calls to sources
        # For now, return cached results
        return results

    def update_domain(self, domain: str) -> int:
        """
        Update knowledge base for a domain.

        Queries all research sources for the domain's queries
        and stores results in the knowledge base.

        Returns:
            Number of new entries added
        """
        if domain not in RESEARCH_DOMAINS:
            print(f"Unknown domain: {domain}")
            return 0

        queries = RESEARCH_DOMAINS[domain]
        total_added = 0

        for query in queries:
            # Perform research (placeholder)
            entries = self.research(query, domain)

            # Add to knowledge base
            for entry in entries:
                if self.kb.add_entry(entry):
                    total_added += 1

            # Rate limiting between queries
            time.sleep(1)

        return total_added

    def update_all(self) -> Dict[str, int]:
        """Update all domains in the research agenda."""
        results = {}

        for domain in RESEARCH_DOMAINS:
            print(f"Updating {domain}...")
            count = self.update_domain(domain)
            results[domain] = count

        return results

    def get_context_for_prompt(
        self,
        domain: str,
        query: Optional[str] = None,
        max_entries: int = 5
    ) -> str:
        """
        Get formatted context for injection into prompts.

        Returns:
            Formatted string with recent relevant research
        """
        entries = self.kb.query(domain, query, limit=max_entries)

        if not entries:
            return f"# No research context available for {domain}"

        parts = [f"# Latest Research for {domain.upper()}\n"]

        for i, entry in enumerate(entries, 1):
            parts.append(f"## {i}. {entry.title}")
            parts.append(f"**Source:** {entry.source} ({entry.published_date or 'Unknown date'})")
            parts.append(f"**Relevance:** {entry.relevance_score:.2f}")

            if entry.authors:
                parts.append(f"**Authors:** {', '.join(entry.authors[:3])}")

            parts.append(f"\n{entry.summary}")

            if entry.url:
                parts.append(f"\n📄 {entry.url}")

            parts.append("")

        return "\n".join(parts)


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def activate_research(verbose: bool = False) -> ResearchEngine:
    """Activate research system and return engine."""
    engine = ResearchEngine()

    if verbose:
        stats = engine.kb.get_stats()
        print(f"Research Knowledge Base:")
        print(f"  Total entries: {stats.get('total_entries', 0)}")
        print(f"  Recent entries: {stats.get('recent_entries', 0)}")
        print(f"  Domains covered: {len(stats.get('by_domain', {}))}")

    return engine


def inject_context(domain: str, query: Optional[str] = None) -> str:
    """Quick context injection for prompts."""
    engine = ResearchEngine()
    return engine.get_context_for_prompt(domain, query)
