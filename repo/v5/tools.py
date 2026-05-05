"""v5 — Tool Executor: file read, command exec, codebase search (FIX-14)"""
from __future__ import annotations
import os
import re
import subprocess
from pathlib import Path
from typing import Optional

ALLOWED_COMMANDS = {
    "npm test", "npm run test", "npm run build", "npm run lint",
    "tsc --noEmit", "tsc -b",
    "python -m pytest",
}
MAX_OUTPUT_CHARS = 3000


class ToolExecutor:
    """Safe tool execution for LLM agents.
    read_file, list_dir, search_codebase always allowed.
    run_command requires cfg.allow_command_exec = True.
    """

    def __init__(self, project_root: str = ".", max_lines: int = 80,
                 allow_commands: bool = False):
        self.root          = Path(project_root).resolve()
        self.max_lines     = max_lines
        self.allow_commands = allow_commands

    def read_file(self, path: str) -> str:
        """Read a project file, clamped to max_lines."""
        full = (self.root / path).resolve()
        if not str(full).startswith(str(self.root)):
            return f"[DENIED: path outside project root]"
        if not full.exists():
            return f"[NOT FOUND: {path}]"
        try:
            lines = full.read_text(errors="replace").splitlines()
            total = len(lines)
            shown = lines[:self.max_lines]
            suffix = f"\n... ({total - self.max_lines} more lines)" if total > self.max_lines else ""
            return "\n".join(shown) + suffix
        except Exception as e:
            return f"[READ ERROR: {e}]"

    def list_dir(self, path: str = ".") -> str:
        """List directory contents (non-recursive, filtered)."""
        full = (self.root / path).resolve()
        if not str(full).startswith(str(self.root)):
            return "[DENIED]"
        ignore = {"node_modules", ".git", "dist", "build", "__pycache__"}
        try:
            entries = [
                f.name + ("/" if f.is_dir() else "")
                for f in sorted(full.iterdir())
                if f.name not in ignore and not f.name.startswith(".")
            ]
            return "\n".join(entries[:40])
        except Exception as e:
            return f"[LIST ERROR: {e}]"

    def search_codebase(self, pattern: str, file_glob: str = "*.{ts,tsx,js,py}") -> str:
        """Search codebase with grep-style pattern."""
        try:
            results: list[str] = []
            for ext in ["ts","tsx","js","jsx","py","css","json"]:
                for fp in self.root.rglob(f"*.{ext}"):
                    if any(d in fp.parts for d in ("node_modules",".git","dist","build")):
                        continue
                    try:
                        text = fp.read_text(errors="replace")
                        for i, line in enumerate(text.splitlines(), 1):
                            if re.search(pattern, line, re.IGNORECASE):
                                rel = str(fp.relative_to(self.root))
                                results.append(f"{rel}:{i}: {line.strip()[:100]}")
                    except Exception:
                        pass
                    if len(results) >= 20:
                        break
                if len(results) >= 20:
                    break
            return "\n".join(results[:20]) if results else f"[NO MATCHES for '{pattern}']"
        except Exception as e:
            return f"[SEARCH ERROR: {e}]"

    def run_command(self, cmd: str, timeout: int = 15) -> str:
        """Run a whitelisted command (only if allow_commands=True)."""
        if not self.allow_commands:
            return "[COMMAND EXEC DISABLED — set cfg.allow_command_exec=True]"
        cmd_stripped = cmd.strip().lower()
        if not any(cmd_stripped.startswith(a.lower()) for a in ALLOWED_COMMANDS):
            return f"[DENIED: '{cmd}' not in allowed commands: {sorted(ALLOWED_COMMANDS)}]"
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                cwd=str(self.root), timeout=timeout
            )
            output = (result.stdout + result.stderr)[:MAX_OUTPUT_CHARS]
            return output if output else "[NO OUTPUT]"
        except subprocess.TimeoutExpired:
            return f"[TIMEOUT after {timeout}s]"
        except Exception as e:
            return f"[EXEC ERROR: {e}]"

    def read_relevant_files(self, domain: str, request: str) -> list[tuple[str, str]]:
        """Read files most relevant to the domain + request keywords."""
        patterns_by_domain = {
            "bug":          ["*.test.ts", "*.test.tsx", "*.spec.ts"],
            "deploy":       ["vercel.json", "vite.config.*", ".env.example"],
            "testing":      ["*.test.*", "*.spec.*", "vitest.config.*"],
            "design":       ["globals.css", "*.css", "theme.*"],
            "documentation":["README*", "*.md"],
            "data":         ["*schema*", "*migration*", "*model*", "prisma*"],
        }
        keywords = re.findall(r"\w{4,}", request.lower())
        results: list[tuple[str, str]] = []

        for ext in ["ts","tsx","js","jsx"]:
            for fp in list(self.root.rglob(f"*.{ext}"))[:30]:
                if any(d in fp.parts for d in ("node_modules",".git","dist","build")):
                    continue
                name = fp.name.lower()
                if any(kw in name for kw in keywords[:3]):
                    rel     = str(fp.relative_to(self.root))
                    content = self.read_file(rel)
                    results.append((rel, content))
                    if len(results) >= 3:
                        break
            if len(results) >= 3:
                break
        return results
