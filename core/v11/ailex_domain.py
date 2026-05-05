"""
AILEX v11 — Neural Domain Detection
Replaces v10's keyword matching with zero-shot classification using embeddings.

Key improvements:
- Semantic similarity instead of keywords
- 20+ domains with rich examples
- Confidence scores for predictions
- Fallback to "universal" for ambiguous inputs
"""
from __future__ import annotations

import json
import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

from .ailex_memory import cosine_similarity, embed_task

# ── Domain Training Examples ───────────────────────────────────────────────────

DOMAIN_EXAMPLES: Dict[str, List[str]] = {
    # Engineering domains
    "bug": [
        "fix crash in player",
        "app not working on mobile",
        "broken iframe error",
        "component throws exception",
        "null pointer crash",
        "feature is broken",
        "login fails",
        "page loads blank",
        "button doesn't respond",
        "console shows error"
    ],
    "feature": [
        "add new button to header",
        "implement dark mode",
        "create user profile page",
        "add authentication flow",
        "build settings panel",
        "integrate payment API",
        "add search functionality",
        "implement notifications",
        "create admin dashboard",
        "add file upload feature"
    ],
    "architecture": [
        "design system architecture",
        "plan database schema",
        "choose tech stack",
        "design API structure",
        "plan microservices",
        "design data flow",
        "architecture for scale",
        "system design decisions",
        "component hierarchy",
        "module structure"
    ],
    "performance": [
        "optimize slow loading",
        "improve render speed",
        "reduce bundle size",
        "fix lag on scroll",
        "optimize database queries",
        "improve LCP score",
        "cache API responses",
        "lazy load components",
        "optimize images",
        "reduce memory usage"
    ],
    "testing": [
        "write unit tests",
        "add integration tests",
        "test coverage",
        "e2e testing setup",
        "mock API responses",
        "test component behavior",
        "assertion testing",
        "TDD implementation",
        "test user flows",
        "validate edge cases"
    ],
    "deploy": [
        "deploy to production",
        "setup CI/CD pipeline",
        "configure Vercel",
        "docker containerize",
        "kubernetes deployment",
        "environment variables",
        "build optimization",
        "cdn configuration",
        "rollback strategy",
        "deployment pipeline"
    ],
    "security": [
        "fix XSS vulnerability",
        "add authentication",
        "implement OAuth",
        "secure API endpoints",
        "prevent SQL injection",
        "add CSRF protection",
        "security audit",
        "penetration testing",
        "data encryption",
        "access control"
    ],
    "mobile": [
        "fix mobile layout",
        "responsive design issues",
        "touch targets too small",
        "mobile performance",
        "iOS Safari bug",
        "Android compatibility",
        "viewport meta tag",
        "mobile navigation",
        "touch gestures",
        "mobile UX issues"
    ],
    "refactor": [
        "clean up code",
        "remove duplication",
        "improve code structure",
        "extract utility functions",
        "reduce complexity",
        "code organization",
        "rename variables",
        "apply design patterns",
        "reduce coupling",
        "improve readability"
    ],
    "documentation": [
        "write API docs",
        "document components",
        "create README",
        "code comments",
        "technical documentation",
        "user guide",
        "architecture docs",
        "onboarding guide",
        "inline documentation",
        "doc site setup"
    ],
    "design": [
        "improve visual design",
        "make it more beautiful",
        "better UX flow",
        "redesign interface",
        "color scheme update",
        "typography improvements",
        "layout redesign",
        "icon design",
        "animation polish",
        "aesthetic improvements"
    ],
    "ux": [
        "improve user experience",
        "simplify navigation",
        "better information hierarchy",
        "user flow optimization",
        "accessibility improvements",
        "usability testing",
        "reduce friction",
        "intuitive interface",
        "user feedback",
        "UX research"
    ],
    "data": [
        "database schema design",
        "data migration",
        "API integration",
        "data validation",
        "ETL pipeline",
        "data modeling",
        "storage optimization",
        "backup strategy",
        "data consistency",
        "transaction handling"
    ],
    "strategy": [
        "product roadmap",
        "feature prioritization",
        "market analysis",
        "competitive analysis",
        "business requirements",
        "user research",
        "GTM strategy",
        "monetization strategy",
        "pricing model",
        "strategic planning"
    ],
    "philosophy": [
        "ethical AI design",
        "system philosophy",
        "design principles",
        "moral frameworks",
        "epistemological questions",
        "consciousness exploration",
        "existential inquiry",
        "metaphysical analysis",
        "paradigm questioning",
        "foundational principles"
    ],
    "science": [
        "hypothesis generation",
        "experimental design",
        "data analysis",
        "scientific method",
        "research methodology",
        "statistical analysis",
        "peer review process",
        "hypothesis testing",
        "scientific modeling",
        "evidence synthesis"
    ],
    "art": [
        "creative direction",
        "artistic vision",
        "aesthetic theory",
        "visual storytelling",
        "creative expression",
        "artistic innovation",
        "design philosophy",
        "creative breakthrough",
        "artistic movement",
        "visionary design"
    ],
    "content": [
        "write blog post",
        "create marketing copy",
        "content strategy",
        "SEO optimization",
        "editorial calendar",
        "brand voice",
        "content creation",
        "copywriting",
        "narrative development",
        "storytelling"
    ],
    "code_review": [
        "review pull request",
        "code quality check",
        "best practices review",
        "security review",
        "performance review",
        "coding standards",
        "style guide enforcement",
        "refactor suggestions",
        "code analysis",
        "technical debt review"
    ],
    "debug": [
        "investigate bug",
        "trace error source",
        "debug production issue",
        "error reproduction",
        "log analysis",
        "debugging strategy",
        "root cause analysis",
        "issue diagnosis",
        "troubleshooting",
        "debug techniques"
    ],
    "universal": [
        "improve everything",
        "make it perfect",
        "ultimate solution",
        "transform completely",
        "paradigm shift",
        "revolutionize system",
        "next level",
        "breakthrough innovation",
        "transcend limitations",
        "achieve excellence"
    ],
    "vague": [
        "rumba bar",
        "fix it",
        "help",
        "something wrong",
        "check this",
        "look at",
        "improve",
        "better",
        "optimize",
        "enhance"
    ],
    "project_context": [
        "manipulator band",
        "rumba bar",
        "stima immobili",
        "website status",
        "project overview",
        "codebase health",
        "project state",
        "repository check",
        "system status",
        "deployment state"
    ]
}

# ── Pre-computed Domain Embeddings ─────────────────────────────────────────────

# For performance, pre-compute average embeddings for each domain
# In production, this would be cached or computed offline

def compute_domain_embedding(domain: str, examples: List[str]) -> List[float]:
    """Compute average embedding for a domain from examples."""
    if not examples:
        return [0.0] * 1536

    # Compute embeddings for all examples
    example_embeddings = [embed_task(ex) for ex in examples]

    # Average them
    num_examples = len(example_embeddings)
    dimension = len(example_embeddings[0])

    avg_embedding = []
    for i in range(dimension):
        sum_val = sum(emb[i] for emb in example_embeddings)
        avg_embedding.append(sum_val / num_examples)

    # Normalize
    norm = math.sqrt(sum(v * v for v in avg_embedding))
    if norm > 0:
        avg_embedding = [v / norm for v in avg_embedding]

    return avg_embedding


# Lazy cache for domain embeddings
_domain_embedding_cache: Dict[str, List[float]] = {}


def get_domain_embedding(domain: str) -> List[float]:
    """Get cached or compute domain embedding."""
    if domain not in _domain_embedding_cache:
        examples = DOMAIN_EXAMPLES.get(domain, [])
        _domain_embedding_cache[domain] = compute_domain_embedding(domain, examples)
    return _domain_embedding_cache[domain]


# ── Domain Detection ─────────────────────────────────────────────────────────

@dataclass
class DomainPrediction:
    """Result of domain detection."""
    domain: str
    confidence: float
    all_scores: Dict[str, float]
    reason: str


def detect_domain_neural(
    task: str,
    threshold: float = 0.5,
    return_all_scores: bool = False
) -> DomainPrediction:
    """
    Detect domain using neural semantic similarity.

    Args:
        task: User input text
        threshold: Minimum confidence to accept prediction
        return_all_scores: Include all domain scores in output

    Returns:
        DomainPrediction with domain, confidence, and reason
    """
    # Embed the task
    task_embedding = embed_task(task)

    # Compute similarity with all domains
    all_scores = {}
    for domain in DOMAIN_EXAMPLES.keys():
        domain_embedding = get_domain_embedding(domain)
        similarity = cosine_similarity(task_embedding, domain_embedding)
        all_scores[domain] = similarity

    # Find best match
    best_domain = max(all_scores, key=all_scores.get)
    best_confidence = all_scores[best_domain]

    # Generate reason
    if best_confidence < 0.6:
        reason = f"Ambiguous input → low confidence across all domains. Best match: {best_domain} ({best_confidence:.2f})"
    elif best_confidence > 0.85:
        reason = f"Clear semantic match to {best_domain} domain ({best_confidence:.2f})"
    else:
        reason = f"Likely {best_domain} domain based on semantic similarity ({best_confidence:.2f})"

    # Special cases
    # Check for project name mentions
    task_lower = task.lower()
    if any(name in task_lower for name in ["manipulator", "band", "rumba", "stima", "immobili"]):
        if best_confidence < 0.7:
            best_domain = "project_context"
            best_confidence = max(best_confidence, 0.75)
            reason = "Detected project name reference → treating as project context"

    # Very short inputs → vague
    if len(task.split()) < 3 and best_confidence < 0.7:
        best_domain = "vague"
        best_confidence = max(best_confidence, 0.3)
        reason = "Input too short for confident domain detection → asking for clarification"

    return DomainPrediction(
        domain=best_domain,
        confidence=best_confidence,
        all_scores=all_scores if return_all_scores else {best_domain: best_confidence},
        reason=reason
    )


# ── Domain Depth Mapping ──────────────────────────────────────────────────────

# From v10 RDT — preserved for compatibility
DEPTH_CURVES: Dict[str, Dict] = {
    "documentation": {"midpoint": 2.0, "steepness": 2.5, "max": 4},
    "bug":           {"midpoint": 3.0, "steepness": 2.0, "max": 5},
    "deploy":        {"midpoint": 3.5, "steepness": 1.8, "max": 6},
    "code":          {"midpoint": 4.0, "steepness": 1.5, "max": 7},
    "performance":   {"midpoint": 4.5, "steepness": 1.5, "max": 8},
    "mobile":        {"midpoint": 4.0, "steepness": 1.8, "max": 7},
    "testing":       {"midpoint": 3.0, "steepness": 2.0, "max": 5},
    "feature":       {"midpoint": 5.0, "steepness": 1.2, "max": 10},
    "refactor":      {"midpoint": 5.0, "steepness": 1.3, "max": 9},
    "security":      {"midpoint": 6.0, "steepness": 1.0, "max": 12},
    "design":        {"midpoint": 5.5, "steepness": 1.2, "max": 10},
    "architecture":  {"midpoint": 7.0, "steepness": 0.9, "max": 14},
    "strategy":      {"midpoint": 7.0, "steepness": 0.9, "max": 14},
    "philosophy":    {"midpoint": 8.0, "steepness": 0.8, "max": 18},
    "science":       {"midpoint": 7.5, "steepness": 0.9, "max": 16},
    "art":           {"midpoint": 6.0, "steepness": 1.1, "max": 12},
    "universal":     {"midpoint": 9.0, "steepness": 0.7, "max": 24},
    "vague":         {"midpoint": 8.0, "steepness": 0.7, "max": 16},
    # New v11 domains
    "ux":            {"midpoint": 4.5, "steepness": 1.5, "max": 8},
    "data":          {"midpoint": 4.0, "steepness": 1.5, "max": 8},
    "content":       {"midpoint": 3.0, "steepness": 2.0, "max": 6},
    "code_review":   {"midpoint": 4.0, "steepness": 1.5, "max": 7},
    "debug":         {"midpoint": 3.5, "steepness": 1.8, "max": 6},
    "project_context": {"midpoint": 2.0, "steepness": 2.5, "max": 4},
}


def get_depth_for_domain(domain: str, confidence: float = 1.0) -> int:
    """
    Get adaptive depth for a domain using sigmoid curve.

    Args:
        domain: Detected domain
        confidence: Detection confidence (adjusts depth)

    Returns:
        Recommended max loops for RDT
    """
    if domain not in DEPTH_CURVES:
        # Default to feature-like depth
        domain = "feature"

    curve = DEPTH_CURVES[domain]
    midpoint = curve["midpoint"]
    steepness = curve["steepness"]
    max_depth = curve["max"]

    # Sigmoid function
    # Low confidence → reduce depth
    # High confidence → full depth
    import math
    sigmoid = 1 / (1 + math.exp(-steepness * (confidence - midpoint)))

    depth = int(sigmoid * max_depth)
    return max(2, min(depth, max_depth))


# ── Fallback: V10 Keyword Matching ───────────────────────────────────────────

def detect_domain_keywords(task: str) -> str:
    """
    Fallback keyword-based detection (v10 style).
    Used only if neural detection fails.
    """
    task_lower = task.lower()

    # Direct keyword hits
    if any(kw in task_lower for kw in ["bug", "broken", "crash", "error", "fix", "not working"]):
        return "bug"
    elif any(kw in task_lower for kw in ["feature", "add", "implement", "create", "build"]):
        return "feature"
    elif any(kw in task_lower for kw in ["design", "beautiful", "ugly", "aesthetic", "visual"]):
        return "design"
    elif any(kw in task_lower for kw in ["fast", "optimize", "performance", "slow", "speed"]):
        return "performance"
    elif any(kw in task_lower for kw in ["test", "spec", "coverage", "assert"]):
        return "testing"
    elif any(kw in task_lower for kw in ["deploy", "production", "vercel", "build"]):
        return "deploy"
    elif any(kw in task_lower for kw in ["mobile", "responsive", "ios", "android", "touch"]):
        return "mobile"
    elif any(kw in task_lower for kw in ["security", "auth", "vulnerability", "xss", "inject"]):
        return "security"
    elif any(kw in task_lower for kw in ["architecture", "design system", "structure", "schema"]):
        return "architecture"
    elif any(kw in task_lower for kw in ["strategy", "roadmap", "priority", "planning"]):
        return "strategy"
    elif any(kw in task_lower for kw in ["philosophy", "ethics", "meaning", "principle"]):
        return "philosophy"
    elif any(kw in task_lower for kw in ["research", "hypothesis", "experiment", "study"]):
        return "science"
    elif any(kw in task_lower for kw in ["art", "creative", "innovative", "breakthrough"]):
        return "art"
    elif any(kw in task_lower for kw in ["improve", "better", "enhance", "refine"]):
        return "refactor"
    else:
        return "vague"
