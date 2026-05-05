"""v4 — World Model: project context scanner and state tracker"""
from __future__ import annotations
import os
import json
import time
from dataclasses import dataclass, field
from pathlib import Path

SCAN_EXTENSIONS = {
    ".ts", ".tsx", ".js", ".jsx", ".py", ".json", ".md",
    ".css", ".html", ".yaml", ".yml", ".toml", ".env.example",
}
IGNORE_DIRS = {"node_modules", ".git", ".vercel", "dist", "build", "__pycache__", ".cache"}


@dataclass
class ProjectFile:
    path:       str
    size_bytes: int
    extension:  str
    lines:      int
    summary:    str   # first meaningful line or purpose hint


@dataclass
class WorldModelState:
    project_root:    str = ""
    files:           list[ProjectFile] = field(default_factory=list)
    tech_stack:      list[str] = field(default_factory=list)
    entry_points:    list[str] = field(default_factory=list)
    config_files:    list[str] = field(default_factory=list)
    test_files:      list[str] = field(default_factory=list)
    last_scanned:    float = 0.0
    file_count:      int = 0
    total_lines:     int = 0

    def to_context_str(self) -> str:
        if not self.project_root:
            return "(no project context)"
        parts = [f"Project: {self.project_root}"]
        if self.tech_stack:
            parts.append(f"Stack: {', '.join(self.tech_stack[:6])}")
        if self.entry_points:
            parts.append(f"Entry: {', '.join(self.entry_points[:3])}")
        parts.append(f"Files: {self.file_count} ({self.total_lines:,} lines)")
        if self.config_files:
            parts.append(f"Config: {', '.join(self.config_files[:4])}")
        return " | ".join(parts)

    def relevant_files(self, domain: str) -> list[str]:
        """Return files most relevant to the given domain."""
        domain_patterns = {
            "bug":          [".ts", ".tsx", ".test.ts", ".spec.ts"],
            "deploy":       ["vercel.json", "Dockerfile", ".github", "vite.config"],
            "testing":      [".test.", ".spec.", "vitest", "jest"],
            "data":         ["schema", "migration", "prisma", "model"],
            "design":       [".css", ".scss", "globals", "theme"],
            "documentation":["README", ".md", "CHANGELOG"],
        }
        patterns = domain_patterns.get(domain, [])
        result: list[str] = []
        for f in self.files:
            if any(p.lower() in f.path.lower() for p in patterns):
                result.append(f.path)
        return result[:5]


class ProjectScanner:
    """Scans the file system to build a world model of the current project."""

    def scan(self, root: str = ".") -> WorldModelState:
        root_path = Path(root).resolve()
        if not root_path.exists():
            return WorldModelState()

        state = WorldModelState(
            project_root=str(root_path),
            last_scanned=time.time(),
        )
        tech_stack_indicators: list[str] = []

        for path in root_path.rglob("*"):
            if any(d in path.parts for d in IGNORE_DIRS):
                continue
            if not path.is_file():
                continue
            if path.suffix not in SCAN_EXTENSIONS and path.name not in {
                "package.json", "tsconfig.json", "vite.config.ts",
                "Dockerfile", ".env.example", "CLAUDE.md",
            }:
                continue

            rel = str(path.relative_to(root_path))
            try:
                content = path.read_text(errors="replace")
                lines = content.count("\n")
                summary = self._extract_summary(path.name, content)
            except (OSError, PermissionError):
                lines, summary = 0, ""

            state.files.append(ProjectFile(
                path=rel,
                size_bytes=path.stat().st_size,
                extension=path.suffix,
                lines=lines,
                summary=summary,
            ))
            state.total_lines += lines

            # Detect tech stack
            if path.name == "package.json":
                state.config_files.append(rel)
                try:
                    pkg = json.loads(path.read_text())
                    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
                    for dep in ["react", "next", "vite", "typescript", "framer-motion",
                                "prisma", "express", "fastapi", "django", "vue", "svelte"]:
                        if dep in deps:
                            tech_stack_indicators.append(dep)
                except Exception:
                    pass
            elif path.name in ("vite.config.ts", "next.config.js", "tsconfig.json"):
                state.config_files.append(rel)
            elif path.suffix in (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx"):
                state.test_files.append(rel)
            elif path.name in ("main.tsx", "index.tsx", "app.tsx", "App.tsx", "main.ts"):
                state.entry_points.append(rel)

        state.tech_stack    = list(dict.fromkeys(tech_stack_indicators))[:8]
        state.file_count    = len(state.files)
        return state

    def _extract_summary(self, filename: str, content: str) -> str:
        if filename.endswith(".json"):
            return "configuration"
        if filename.endswith(".md"):
            first = content.strip().split("\n")[0]
            return first[:80].lstrip("#").strip()
        # Find first non-import, non-blank line
        for line in content.split("\n"):
            stripped = line.strip()
            if (stripped
                    and not stripped.startswith("//")
                    and not stripped.startswith("import ")
                    and not stripped.startswith("from ")
                    and not stripped.startswith("*")
                    and len(stripped) > 10):
                return stripped[:80]
        return ""
