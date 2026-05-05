"""
AILEX Real-Time Context — Vercel, GitHub, filesystem.
Called at AILEX bootstrap and during *context command.
Zero external dependencies.
"""
from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path


def vercel_status(token: str = "") -> str:
    tok = token or os.environ.get("VERCEL_TOKEN", "")
    if not tok:
        return _vercel_via_cli()
    try:
        req = urllib.request.Request(
            "https://api.vercel.com/v6/deployments?limit=6",
            headers={"Authorization": f"Bearer {tok}"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        deploys = data.get("deployments", [])
        if not deploys:
            return "Vercel: no deployments found"
        lines = []
        for d in deploys[:4]:
            state  = d.get("state", "?")
            name   = d.get("name", "?")
            url    = d.get("url", "")
            age    = _age(d.get("createdAt", 0))
            icon   = "✅" if state == "READY" else "❌" if state == "ERROR" else "🔄"
            lines.append(f"  {icon} {name} → {state} ({age}) — {url}")
        return "VERCEL DEPLOYMENTS:\n" + "\n".join(lines)
    except Exception as e:
        return _vercel_via_cli()


def _vercel_via_cli() -> str:
    try:
        out = subprocess.run(["vercel", "ls"], capture_output=True, text=True, timeout=15)
        if out.returncode == 0 and out.stdout.strip():
            lines = [l for l in out.stdout.strip().splitlines() if "Ready" in l or "Error" in l]
            return "VERCEL (CLI):\n" + "\n".join(f"  {l}" for l in lines[:4]) if lines else ""
    except Exception:
        pass
    return ""


def github_status(token: str = "", repo: str = "") -> str:
    tok  = token or os.environ.get("GITHUB_TOKEN", "")
    repo = repo  or os.environ.get("GITHUB_REPO", "")
    if not tok or not repo:
        return _github_via_cli(repo)
    try:
        prs = _gh_api(f"https://api.github.com/repos/{repo}/pulls?state=open&per_page=5", tok)
        issues = _gh_api(f"https://api.github.com/repos/{repo}/issues?state=open&per_page=3", tok)
        lines = []
        if prs:
            lines.append("  PRs abertas:")
            for p in prs[:3]:
                lines.append(f"    #{p['number']}: {p['title'][:60]} (@{p['user']['login']})")
        if issues:
            lines.append("  Issues abertas:")
            for i in issues[:3]:
                if "pull_request" not in i:
                    lines.append(f"    #{i['number']}: {i['title'][:60]}")
        return f"GITHUB ({repo}):\n" + "\n".join(lines) if lines else ""
    except Exception:
        return _github_via_cli(repo)


def _gh_api(url: str, token: str) -> list:
    req = urllib.request.Request(
        url,
        headers={"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"},
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def _github_via_cli(repo: str = "") -> str:
    try:
        cmd = ["gh", "pr", "list", "--limit", "5"]
        if repo:
            cmd += ["--repo", repo]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            return "GITHUB PRs:\n" + "\n".join(f"  {l}" for l in out.stdout.strip().splitlines()[:5])
    except Exception:
        pass
    return ""


def project_context(root: str = ".") -> str:
    """Quick snapshot of current project state."""
    p = Path(root)
    lines = []

    # package.json
    pkg = p / "package.json"
    if pkg.exists():
        try:
            data = json.loads(pkg.read_text())
            lines.append(f"Project: {data.get('name','?')} v{data.get('version','?')}")
        except Exception:
            pass

    # TypeScript errors
    try:
        out = subprocess.run(
            ["npx", "tsc", "--noEmit", "--pretty", "false"],
            capture_output=True, text=True, timeout=20, cwd=root
        )
        ts_errors = len([l for l in out.stderr.splitlines() if "error TS" in l])
        lines.append(f"TypeScript errors: {ts_errors}")
    except Exception:
        pass

    # Git status
    try:
        out = subprocess.run(["git", "status", "--short"], capture_output=True, text=True, timeout=5, cwd=root)
        changed = len(out.stdout.strip().splitlines())
        if changed:
            lines.append(f"Uncommitted files: {changed}")
    except Exception:
        pass

    return "\n".join(lines) if lines else ""


def full_context(root: str = ".") -> str:
    """Aggregate all real-time context for AILEX bootstrap."""
    parts = []
    v = vercel_status()
    if v:
        parts.append(v)
    g = github_status()
    if g:
        parts.append(g)
    p = project_context(root)
    if p:
        parts.append(p)
    return "\n\n".join(parts)


def _age(ts_ms: int) -> str:
    if not ts_ms:
        return "?"
    secs = (int(__import__("time").time()) * 1000 - ts_ms) // 1000
    if secs < 3600:
        return f"{secs//60}m ago"
    if secs < 86400:
        return f"{secs//3600}h ago"
    return f"{secs//86400}d ago"


if __name__ == "__main__":
    print(full_context())
