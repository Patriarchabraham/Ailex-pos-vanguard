"""
AILEX Integrations — iac.py
Infrastructure as Code generator: Terraform, Docker, docker-compose, GitHub Actions.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class IaCResult:
    kind:       str   # "terraform" | "docker" | "compose" | "actions" | "k8s"
    code:       str
    saved_path: Optional[str]
    error:      Optional[str] = None


class IaCGenerator:
    """Generate infrastructure configuration files from descriptions."""

    SAVE_DIR = "/data/data/com.termux/files/home/ailex_vision/iac"
    MODEL    = "claude-sonnet-4-6"

    def __init__(self, client: Any = None):
        self.client = client
        os.makedirs(self.SAVE_DIR, exist_ok=True)

    def generate(self, description: str, kind: str = "docker",
                 context: str = "") -> IaCResult:
        if not self.client:
            return self._demo(kind, description)

        kind_prompts = {
            "terraform": "Terraform HCL configuration",
            "docker":    "Dockerfile",
            "compose":   "docker-compose.yml",
            "actions":   "GitHub Actions workflow YAML",
            "k8s":       "Kubernetes manifests (Deployment + Service)",
            "ansible":   "Ansible playbook",
            "pulumi":    "Pulumi TypeScript configuration",
        }
        target = kind_prompts.get(kind, "infrastructure configuration")
        try:
            resp = self.client.messages.create(
                model=self.MODEL, max_tokens=3000,
                messages=[{"role": "user", "content":
                    f"Generate a {target} for: {description}\n"
                    + (f"Context: {context[:500]}\n" if context else "")
                    + "Include comments. Follow best practices. Return ONLY the configuration file."}],
            )
            code = self._extract(resp.content[0].text, kind)
            ext  = {"terraform": "tf", "docker": "dockerfile", "compose": "yml",
                    "actions": "yml", "k8s": "yaml"}.get(kind, "txt")
            path = os.path.join(self.SAVE_DIR, f"{kind}_{hash(description) % 9999}.{ext}")
            with open(path, "w") as f:
                f.write(code)
            return IaCResult(kind=kind, code=code, saved_path=path)
        except Exception as e:
            return IaCResult(kind=kind, code="", saved_path=None, error=str(e))

    def from_project(self, context_summary: str, stack: list) -> list:
        """Generate full IaC suite for a project."""
        results = []
        if "Docker" in stack or "docker" in str(stack).lower():
            results.append(self.generate(f"Project: {context_summary}", "docker"))
            results.append(self.generate(f"Project: {context_summary}", "compose"))
        if any(x in str(stack) for x in ["AWS", "GCP", "Azure"]):
            results.append(self.generate(f"Project: {context_summary}", "terraform"))
        results.append(self.generate(
            f"CI/CD pipeline for: {context_summary}", "actions"
        ))
        return results

    def _extract(self, text: str, kind: str) -> str:
        for lang in ("terraform", "hcl", "dockerfile", "yaml", "yml", "json", ""):
            m = re.search(rf"```{lang}\s*\n([\s\S]+?)\n```", text, re.I)
            if m: return m.group(1).strip()
        return text.strip()

    def _demo(self, kind: str, desc: str) -> IaCResult:
        demos = {
            "docker": f"FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nCMD [\"python\", \"-m\", \"ailex_pilot.cli\"]\n",
            "compose": f"version: '3.9'\nservices:\n  app:\n    build: .\n    environment:\n      - ANTHROPIC_API_KEY=${{ANTHROPIC_API_KEY}}\n    volumes:\n      - .:/workspace\n",
        }
        return IaCResult(kind=kind, code=demos.get(kind, f"# {kind} for {desc}"), saved_path=None)
