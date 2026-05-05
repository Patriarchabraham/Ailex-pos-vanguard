"""
v6 — Project Grounding

Agents that read actual code files produce qualitatively better output.
This module injects real file content into every agent prompt before Claude is called.

Quality multiplier: ~10x — agents stop reasoning in a vacuum.
"""
from __future__ import annotations

import os
import re
from typing import Optional

MAX_CHARS_PER_FILE = 3_500
MAX_FILES          = 4
CLAUDE_MD_MAX      = 2_500

_PRIORITY_FILES = {
    "PlayerContext", "GlobalPlayer", "MusicLibrary", "videos",
    "App", "Hero", "Navigation", "ErrorBoundary",
}


def _score_file(fpath: str, request_lower: str) -> float:
    """Score how relevant a file is to the current request."""
    basename = os.path.basename(fpath)
    name     = re.sub(r"\.(tsx?|js)$", "", basename).lower()
    score    = 0.0

    # Direct name match in request
    if name in request_lower:
        score += 3.0

    # Priority file bonus
    for priority in _PRIORITY_FILES:
        if priority.lower() in name:
            score += 1.5
            break

    # Word overlap
    words = re.findall(r"[a-z]+", name)
    for word in words:
        if len(word) >= 4 and word in request_lower:
            score += 0.6

    return score


def _find_relevant_files(request: str, project_root: str) -> list[str]:
    import glob as _glob

    request_lower = request.lower()
    all_src: list[str] = (
        _glob.glob(f"{project_root}/src/**/*.tsx", recursive=True) +
        _glob.glob(f"{project_root}/src/**/*.ts",  recursive=True)
    )

    scored = [(f, _score_file(f, request_lower)) for f in all_src]
    scored = [(f, s) for f, s in scored if s > 0]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [f for f, _ in scored[:MAX_FILES]]


def build_grounding_context(
    request:      str,
    project_root: Optional[str] = None,
) -> str:
    """
    Build a grounding string to prepend to every agent prompt.
    Contains: CLAUDE.md + top-N relevant source files.
    """
    if not project_root or not os.path.isdir(project_root):
        return ""

    parts: list[str] = []

    # 1. CLAUDE.md — project-level context
    claude_md = os.path.join(project_root, "CLAUDE.md")
    if os.path.exists(claude_md):
        try:
            content = open(claude_md).read()[:CLAUDE_MD_MAX]
            parts.append(f"## PROJECT CONTEXT (CLAUDE.md)\n{content}")
        except Exception:
            pass

    # 2. Relevant source files
    rel_files = _find_relevant_files(request, project_root)
    for fpath in rel_files:
        try:
            content = open(fpath).read()[:MAX_CHARS_PER_FILE]
            rel     = os.path.relpath(fpath, project_root)
            parts.append(f"## FILE: {rel}\n```typescript\n{content}\n```")
        except Exception:
            pass

    if not parts:
        return ""

    header = (
        "[GROUNDING] Real project files injected — reason about ACTUAL code, not hypotheticals.\n"
        "─" * 60 + "\n"
    )
    return header + "\n\n".join(parts) + "\n" + "─" * 60
