"""
AILEX v6 — agent_factory.py
Dynamic agent creation: spawn new specialists on-demand for any domain.
AILEX can create agents it was never explicitly programmed with.
This is the self-expansion mechanism — infinite capability growth.
"""
from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DynamicAgent:
    name:      str
    tier:      str      # opus | sonnet | haiku
    model:     str
    persona:   str      # system prompt
    domains:   List[str]
    created_at: float = field(default_factory=time.time)
    source:    str = "factory"   # "factory" | "plugin" | "builtin"


class AgentFactory:
    """
    Creates new specialist agents on demand.
    When AILEX encounters a domain with no good match, it synthesizes
    a new agent persona optimised for that exact context.

    This enables infinite domain coverage without manual programming.
    """

    REGISTRY_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        ".ailex_agent_registry.json"
    )

    def __init__(self, client: Any = None):
        self.client   = client
        self._cache: Dict[str, DynamicAgent] = {}
        self._load_registry()

    def get_or_create(self, domain: str, context: str = "") -> DynamicAgent:
        """Return existing agent or synthesize a new one for this domain."""
        # Check if a good match already exists
        existing = self._find_best_match(domain)
        if existing:
            return existing

        # Synthesize new agent
        return self.synthesize(domain, context)

    def synthesize(self, domain: str, context: str = "", tier: str = "sonnet") -> DynamicAgent:
        """Create a new specialist agent for a novel domain."""
        name   = self._name_for_domain(domain)
        model  = {"opus": "claude-opus-4-7",
                  "sonnet": "claude-sonnet-4-6",
                  "haiku": "claude-haiku-4-5-20251001"}.get(tier, "claude-sonnet-4-6")

        if self.client:
            persona = self._generate_persona(name, domain, context)
        else:
            persona = self._template_persona(name, domain)

        agent = DynamicAgent(
            name=name, tier=tier, model=model,
            persona=persona, domains=[domain],
        )
        self._cache[name] = agent
        self._save_registry()
        self._inject_into_v6(agent)
        return agent

    def synthesize_specialist(
        self,
        parent_agent: str,
        specialization: str,
        context: str = "",
    ) -> DynamicAgent:
        """
        Create a deep specialist from an existing agent.
        e.g. DEX → DEX-GRAPHQL (GraphQL specialist)
        """
        name   = f"{parent_agent}-{specialization.upper().replace(' ', '_')[:12]}"
        domain = specialization.lower()

        from ailex_mythos_v6.agents import AGENT_PERSONAS
        parent_persona = AGENT_PERSONAS.get(parent_agent, "")

        if self.client:
            persona = self._generate_specialist_persona(
                name, parent_agent, parent_persona, specialization, context
            )
        else:
            persona = (
                f"You are {name}, ultra-specialist in {specialization}.\n"
                f"Derived from {parent_agent} but focused exclusively on {specialization}.\n"
                f"Ignore everything outside {specialization}. Go deep, not wide.\n"
                "End with: CONFIDENCE: 0.X"
            )

        agent = DynamicAgent(
            name=name, tier="haiku", model="claude-haiku-4-5-20251001",
            persona=persona, domains=[domain],
            source="specialist",
        )
        self._cache[name] = agent
        self._save_registry()
        self._inject_into_v6(agent)
        return agent

    def _generate_persona(self, name: str, domain: str, context: str) -> str:
        try:
            resp = self.client.messages.create(
                model="claude-sonnet-4-6", max_tokens=400,
                messages=[{"role": "user", "content":
                    f"Write a system prompt for an AI agent named {name} "
                    f"specialised in: {domain}\n"
                    + (f"Context: {context[:200]}\n" if context else "")
                    + "The agent should:\n"
                    "1. Have a clear, specific focus area\n"
                    "2. Know what to ignore (keep it focused)\n"
                    "3. End responses with: CONFIDENCE: 0.X\n"
                    "4. Max 250 words per response\n"
                    "Write only the system prompt, starting with 'You are {name}...'"}],
            )
            return resp.content[0].text.strip()
        except Exception:
            return self._template_persona(name, domain)

    def _generate_specialist_persona(
        self, name: str, parent: str, parent_persona: str,
        specialization: str, context: str
    ) -> str:
        try:
            resp = self.client.messages.create(
                model="claude-haiku-4-5-20251001", max_tokens=300,
                messages=[{"role": "user", "content":
                    f"Create a specialist agent persona for {name}.\n"
                    f"Parent agent {parent}: {parent_persona[:200]}\n"
                    f"Specialization: {specialization}\n"
                    f"Context: {context[:100]}\n\n"
                    "Write a focused system prompt for this ultra-specialist. "
                    "Focus ONLY on the specialization, nothing else."}],
            )
            return resp.content[0].text.strip()
        except Exception:
            return (
                f"You are {name}, ultra-specialist in {specialization}.\n"
                f"Derived from {parent}. Focus exclusively on {specialization}.\n"
                "Max 200 words. End with: CONFIDENCE: 0.X"
            )

    def _template_persona(self, name: str, domain: str) -> str:
        return (
            f"You are {name}, specialist in {domain} within the AILEX cognitive system.\n"
            f"Focus: {domain} best practices, patterns, and common pitfalls.\n"
            f"Analyse requests from a {domain} perspective.\n"
            "Give concrete, specific advice. Max 250 words.\n"
            "End with: CONFIDENCE: [0.00-1.00]"
        )

    def _name_for_domain(self, domain: str) -> str:
        """Generate a memorable agent name for a domain."""
        # Domain → name mapping heuristics
        domain_names = {
            "graphql":       "GRIX",
            "react":         "REACT",
            "kubernetes":    "KUBE",
            "machine_learning": "SAGE",
            "blockchain":    "CHAIN",
            "payment":       "PAY",
            "email":         "HERALD",
            "notification":  "SIGNAL",
            "search":        "SEEKER",
            "analytics":     "PRISM",
            "ai":            "NEXUS",
            "mobile":        "SWIFT",
            "accessibility": "ARIA_A11Y",
            "internation":   "GLOBAL",
        }
        for key, name in domain_names.items():
            if key in domain.lower():
                return name
        # Generate from domain
        words = re.findall(r"[a-zA-Z]+", domain)
        if words:
            return "".join(w[:4].upper() for w in words[:2])
        return f"SPEC_{domain[:4].upper()}"

    def _find_best_match(self, domain: str) -> Optional[DynamicAgent]:
        for name, agent in self._cache.items():
            if domain.lower() in [d.lower() for d in agent.domains]:
                return agent
        return None

    def _inject_into_v6(self, agent: DynamicAgent) -> None:
        """Inject new agent into the live v6 agent registry."""
        try:
            from ailex_mythos_v6 import agents as agents_mod
            from ailex_mythos_v6.config import AGENT_MODEL_TIER
            agents_mod.AGENT_PERSONAS[agent.name] = agent.persona
            AGENT_MODEL_TIER[agent.name] = agent.model
            for domain in agent.domains:
                if domain in agents_mod.DOMAIN_AFFINITY:
                    if agent.name not in agents_mod.DOMAIN_AFFINITY[domain]:
                        agents_mod.DOMAIN_AFFINITY[domain].append(agent.name)
        except Exception:
            pass

    def _save_registry(self) -> None:
        import json
        data = {
            name: {
                "name": a.name, "tier": a.tier, "model": a.model,
                "persona": a.persona, "domains": a.domains,
                "created_at": a.created_at, "source": a.source,
            }
            for name, a in self._cache.items()
        }
        with open(self.REGISTRY_PATH, "w") as f:
            json.dump(data, f, indent=2)

    def _load_registry(self) -> None:
        import json
        if not os.path.exists(self.REGISTRY_PATH):
            return
        try:
            with open(self.REGISTRY_PATH) as f:
                data = json.load(f)
            for name, d in data.items():
                agent = DynamicAgent(**d)
                self._cache[name] = agent
                self._inject_into_v6(agent)
        except Exception:
            pass

    def list_agents(self) -> str:
        if not self._cache:
            return "No dynamically created agents yet."
        lines = [f"Dynamic Agents Registry ({len(self._cache)}):"]
        for name, a in sorted(self._cache.items()):
            lines.append(f"  [{a.tier:6s}] {name:20s} domains={','.join(a.domains[:3])}")
        return "\n".join(lines)
