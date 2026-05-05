"""
AILEX v6 — squad_generator.py
Dynamic squad composition: assembles the right team for any task.
Squads are purpose-built agent groups with defined roles, protocols,
and success criteria — beyond static domain affinity.
"""
from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class SquadRole:
    agent:        str
    role:         str         # "lead" | "specialist" | "reviewer" | "critic"
    focus:        str         # what this agent focuses on in this squad
    tier:         str         # opus | sonnet | haiku
    model:        str
    weight:       float = 1.0


@dataclass
class Squad:
    id:           str
    name:         str
    mission:      str
    domain:       str
    roles:        List[SquadRole]
    protocol:     str         # execution protocol
    success_def:  str         # how we know squad succeeded
    max_loops:    int = 8
    created_at:   float = field(default_factory=time.time)


@dataclass
class SquadResult:
    squad:        Squad
    outputs:      Dict[str, str]   # agent → output
    synthesis:    str
    confidence:   float
    loops_run:    int
    duration_s:   float
    tokens_used:  int = 0


# Pre-defined squad blueprints by mission type
SQUAD_BLUEPRINTS: Dict[str, Dict] = {
    "feature_squad": {
        "name": "Feature Squad",
        "roles": [
            {"agent": "NOVA",  "role": "lead",       "focus": "product scope and user value"},
            {"agent": "DEX",   "role": "specialist",  "focus": "implementation approach"},
            {"agent": "ARIA",  "role": "specialist",  "focus": "architecture and design"},
            {"agent": "QUINN", "role": "reviewer",    "focus": "quality and test coverage"},
            {"agent": "UMA",   "role": "specialist",  "focus": "user experience"},
            {"agent": "ORION", "role": "synthesizer", "focus": "unified recommendation"},
        ],
        "protocol": "Define → Design → Implement → Review → Ship",
        "max_loops": 6,
    },
    "bug_squad": {
        "name": "Bug Hunting Squad",
        "roles": [
            {"agent": "DEX",    "role": "lead",      "focus": "root cause identification"},
            {"agent": "QUINN",  "role": "specialist", "focus": "regression and test coverage"},
            {"agent": "ARIA",   "role": "specialist", "focus": "systemic architectural issues"},
            {"agent": "LOGOS",  "role": "reviewer",   "focus": "logical correctness proof"},
            {"agent": "NEWTON", "role": "critic",     "focus": "edge case enumeration"},
            {"agent": "ORION",  "role": "synthesizer","focus": "unified fix recommendation"},
        ],
        "protocol": "Reproduce → Diagnose → Fix → Verify → Prevent",
        "max_loops": 4,
    },
    "architecture_squad": {
        "name": "Architecture Council",
        "roles": [
            {"agent": "ARIA",    "role": "lead",       "focus": "system design"},
            {"agent": "TITAN",   "role": "specialist",  "focus": "systems strategy"},
            {"agent": "ATLAS",   "role": "specialist",  "focus": "infrastructure scale"},
            {"agent": "NEXUS",   "role": "specialist",  "focus": "coupling and integration"},
            {"agent": "CHAOS",   "role": "critic",      "focus": "constitutional review"},
            {"agent": "NEWTON",  "role": "reviewer",    "focus": "formal correctness"},
            {"agent": "ORION",   "role": "synthesizer", "focus": "unified architecture decision"},
        ],
        "protocol": "Assess → Design → Challenge → Refine → Decide",
        "max_loops": 10,
    },
    "security_squad": {
        "name": "Red Team + Blue Team",
        "roles": [
            {"agent": "ARIA",   "role": "lead",       "focus": "security architecture"},
            {"agent": "NEWTON", "role": "specialist",  "focus": "formal security proofs"},
            {"agent": "CHAOS",  "role": "red-team",   "focus": "attack surface analysis"},
            {"agent": "FELIX",  "role": "specialist",  "focus": "infrastructure security"},
            {"agent": "LOGOS",  "role": "reviewer",   "focus": "logical vulnerability detection"},
            {"agent": "ORION",  "role": "synthesizer","focus": "threat model synthesis"},
        ],
        "protocol": "Threat Model → Attack → Defend → Harden → Certify",
        "max_loops": 8,
    },
    "data_squad": {
        "name": "Data Engineering Squad",
        "roles": [
            {"agent": "DARA",  "role": "lead",        "focus": "data model and schema"},
            {"agent": "DEX",   "role": "specialist",   "focus": "query and ORM implementation"},
            {"agent": "VEGA",  "role": "specialist",   "focus": "analytics and metrics"},
            {"agent": "ARIA",  "role": "reviewer",     "focus": "data architecture impact"},
            {"agent": "NEWTON","role": "critic",       "focus": "data integrity proofs"},
            {"agent": "ORION", "role": "synthesizer",  "focus": "unified data strategy"},
        ],
        "protocol": "Model → Migrate → Index → Validate → Monitor",
        "max_loops": 6,
    },
    "devops_squad": {
        "name": "Platform Engineering Squad",
        "roles": [
            {"agent": "FELIX",   "role": "lead",       "focus": "CI/CD and deployment"},
            {"agent": "ATLAS",   "role": "specialist",  "focus": "infrastructure design"},
            {"agent": "MERCURY", "role": "specialist",  "focus": "speed and automation"},
            {"agent": "GAIA",    "role": "specialist",  "focus": "system health"},
            {"agent": "CAESAR",  "role": "reviewer",    "focus": "execution plan"},
            {"agent": "ORION",   "role": "synthesizer", "focus": "deployment strategy"},
        ],
        "protocol": "Plan → Build → Test → Deploy → Monitor",
        "max_loops": 5,
    },
    "strategy_squad": {
        "name": "Strategy & Roadmap Squad",
        "roles": [
            {"agent": "MINERVA", "role": "lead",       "focus": "strategic intelligence"},
            {"agent": "TITAN",   "role": "specialist",  "focus": "systems thinking"},
            {"agent": "KAI",     "role": "specialist",  "focus": "trade-offs and prioritization"},
            {"agent": "PYTHIA",  "role": "specialist",  "focus": "predictive analysis"},
            {"agent": "HEGEL",   "role": "specialist",  "focus": "dialectical synthesis"},
            {"agent": "SAGE",    "role": "critic",      "focus": "first principles"},
            {"agent": "ORION",   "role": "synthesizer", "focus": "strategic recommendation"},
        ],
        "protocol": "Assess → Frame → Analyse → Decide → Plan",
        "max_loops": 8,
    },
    "research_squad": {
        "name": "Research & Innovation Squad",
        "roles": [
            {"agent": "TESLA",     "role": "lead",       "focus": "engineering innovation"},
            {"agent": "NEWTON",    "role": "specialist",  "focus": "scientific rigor"},
            {"agent": "PROMETHEUS","role": "specialist",  "focus": "creative breakthrough"},
            {"agent": "VEGA",      "role": "specialist",  "focus": "data and evidence"},
            {"agent": "DARWIN",    "role": "specialist",  "focus": "iterative evolution"},
            {"agent": "SPINOZA",   "role": "critic",      "focus": "first principles"},
            {"agent": "ORION",     "role": "synthesizer", "focus": "research synthesis"},
        ],
        "protocol": "Discover → Hypothesise → Experiment → Validate → Apply",
        "max_loops": 10,
    },
}


class SquadGenerator:
    """
    Dynamically composes agent squads for specific missions.
    Can use pre-built blueprints or generate custom squads via Claude.
    """

    def __init__(self, client: Any = None):
        self.client = client

    def compose(
        self,
        mission:    str,
        domain:     str = "",
        prd:        Any = None,
        custom:     bool = False,
    ) -> Squad:
        """Compose the right squad for this mission."""
        import uuid

        # Match to blueprint
        blueprint_key = self._match_blueprint(domain, mission)

        if custom and self.client:
            return self._compose_with_claude(mission, domain, prd)

        blueprint = SQUAD_BLUEPRINTS.get(blueprint_key, SQUAD_BLUEPRINTS["feature_squad"])
        from ailex_mythos_v6.config import AGENT_MODEL_TIER

        roles = [
            SquadRole(
                agent=r["agent"],
                role=r["role"],
                focus=r["focus"],
                tier=self._tier(r["agent"]),
                model=AGENT_MODEL_TIER.get(r["agent"], "claude-sonnet-4-6"),
                weight={"lead": 1.5, "synthesizer": 1.3, "critic": 1.2,
                        "red-team": 1.2, "specialist": 1.0, "reviewer": 0.9}.get(r["role"], 1.0),
            )
            for r in blueprint["roles"]
        ]

        success_def = self._success_definition(domain, mission)

        return Squad(
            id=str(uuid.uuid4())[:8],
            name=blueprint["name"],
            mission=mission,
            domain=domain or blueprint_key.replace("_squad", ""),
            roles=roles,
            protocol=blueprint["protocol"],
            success_def=success_def,
            max_loops=blueprint.get("max_loops", 6),
        )

    def _compose_with_claude(self, mission: str, domain: str, prd: Any) -> Squad:
        """Use Claude to design a custom squad for unusual missions."""
        import uuid
        from ailex_mythos_v6.config import AGENT_MODEL_TIER

        prd_context = ""
        if prd:
            prd_context = f"\nPRD areas: {', '.join(set(r.area for r in prd.requirements))}"

        try:
            resp = self.client.messages.create(
                model="claude-sonnet-4-6", max_tokens=1000,
                messages=[{"role": "user", "content":
                    f"Design an agent squad for mission: {mission}\nDomain: {domain}{prd_context}\n\n"
                    "Choose 4-7 agents from this list: DEX ARIA QUINN UMA NOVA KAI RIVER ZARA DARA FELIX "
                    "TESLA NEWTON TITAN MINERVA ATLAS NEXUS VEGA SAGE PROMETHEUS MUSE AURORA ECHO "
                    "DARWIN PYTHIA CAESAR MERCURY GAIA LOGOS SOCRATES SPINOZA HEGEL ORION CHAOS\n\n"
                    "Format:\nNAME: [squad name]\nPROTOCOL: [step1 → step2 → step3]\n"
                    "ROLES:\nagent:AGENT_NAME|role:lead/specialist/reviewer/critic|focus:what they focus on\n"
                    "(one per line, always include ORION as synthesizer last)"}],
            )
            text = resp.content[0].text
            roles: List[SquadRole] = []
            for line in text.split("\n"):
                m = re.search(r"agent:(\w+)\|role:(\w+)\|focus:(.+)", line, re.I)
                if m:
                    agent = m.group(1).upper()
                    roles.append(SquadRole(
                        agent=agent, role=m.group(2), focus=m.group(3).strip(),
                        tier=self._tier(agent),
                        model=AGENT_MODEL_TIER.get(agent, "claude-sonnet-4-6"),
                    ))
            name_m     = re.search(r"NAME:\s*(.+)", text, re.I)
            protocol_m = re.search(r"PROTOCOL:\s*(.+)", text, re.I)
            return Squad(
                id=str(uuid.uuid4())[:8],
                name=name_m.group(1).strip() if name_m else "Custom Squad",
                mission=mission, domain=domain,
                roles=roles or SQUAD_BLUEPRINTS["feature_squad"]["roles"],
                protocol=protocol_m.group(1).strip() if protocol_m else "Analyse → Design → Implement → Review",
                success_def=self._success_definition(domain, mission),
            )
        except Exception:
            return self.compose(mission, domain)

    def _match_blueprint(self, domain: str, mission: str) -> str:
        text = (domain + " " + mission).lower()
        mapping = {
            "bug_squad":          ["bug", "fix", "error", "broken", "crash"],
            "architecture_squad": ["architect", "design", "system", "redesign", "hipaa", "scale"],
            "security_squad":     ["security", "auth", "xss", "csrf", "vuln", "penetr"],
            "data_squad":         ["database", "schema", "migration", "query", "data"],
            "devops_squad":       ["deploy", "ci", "cd", "docker", "kubernetes", "infra"],
            "strategy_squad":     ["strategy", "roadmap", "plan", "priorit", "decision"],
            "research_squad":     ["research", "innovat", "explore", "prototype", "poc"],
            "feature_squad":      ["feature", "add", "implement", "build", "create"],
        }
        for key, keywords in mapping.items():
            if any(kw in text for kw in keywords):
                return key
        return "feature_squad"

    def _tier(self, agent: str) -> str:
        from ailex_mythos_v6.config import AGENT_MODEL_TIER
        model = AGENT_MODEL_TIER.get(agent, "")
        return "opus" if "opus" in model else "sonnet" if "sonnet" in model else "haiku"

    def _success_definition(self, domain: str, mission: str) -> str:
        definitions = {
            "bug":          "Root cause identified, fix implemented, regression test added, CI passes",
            "architecture": "Architecture documented, trade-offs explicit, migration path defined",
            "security":     "Threat model complete, vulnerabilities patched, security review passed",
            "data":         "Schema designed, migration written, rollback tested, queries optimised",
            "deploy":       "Zero-downtime deployment, monitoring in place, rollback verified",
            "strategy":     "Decision documented, trade-offs explicit, next steps assigned",
            "feature":      "Feature complete, tested, documented, user-facing release ready",
        }
        return definitions.get(domain, f"Mission '{mission[:40]}' completed with confidence ≥ 0.95")

    def run_squad(
        self,
        squad:    Squad,
        request:  str,
        client:   Any,
        pipeline: Any = None,
    ) -> SquadResult:
        """Execute a squad against a request."""
        start    = time.time()
        outputs: Dict[str, str] = {}
        tokens   = 0

        from ailex_mythos_v6.agents import AGENT_PERSONAS
        from ailex_mythos_v6.config import AGENT_MODEL_TIER, THINKING_BUDGET, USE_THINKING_DOMAINS
        import asyncio

        async def call_role(role: SquadRole) -> tuple:
            system = [{
                "type": "text",
                "text": (AGENT_PERSONAS.get(role.agent, f"You are {role.agent}.") +
                         f"\nIn this squad your specific focus: {role.focus}"),
                "cache_control": {"type": "ephemeral"},
            }]
            domain = squad.domain
            use_think = domain in USE_THINKING_DOMAINS and role.role in ("lead", "synthesizer", "critic")
            budget    = THINKING_BUDGET.get(domain, 4000)
            kwargs: Dict = {
                "model":      role.model,
                "max_tokens": budget + 1024,
                "system":     system,
                "messages":   [{"role": "user", "content":
                    f"Squad mission: {squad.mission}\n"
                    f"Your role: {role.role} — {role.focus}\n"
                    f"Protocol: {squad.protocol}\n\n"
                    f"Request: {request}\n\n"
                    + (f"Other agents said:\n" + "\n".join(
                        f"{a}: {o[:200]}" for a, o in outputs.items()
                    ) if outputs else "You are first.")
                }],
            }
            if use_think:
                kwargs["thinking"]    = {"type": "enabled", "budget_tokens": budget}
                kwargs["temperature"] = 1
            resp  = await asyncio.wait_for(client.messages.create(**kwargs), timeout=60)
            text  = " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
            return role.agent, text, resp.usage.output_tokens

        # Run leads first, then specialists, then reviewers/critics, then synthesizer
        order = ["lead", "specialist", "reviewer", "critic", "red-team", "synthesizer"]
        by_role: Dict[str, List[SquadRole]] = {}
        for r in squad.roles:
            by_role.setdefault(r.role, []).append(r)

        try:
            loop = asyncio.get_running_loop()
            import concurrent.futures
            def run_async(coro):
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, coro)
                    return future.result()
        except RuntimeError:
            def run_async(coro):
                return asyncio.run(coro)

        for phase in order:
            roles_in_phase = by_role.get(phase, [])
            if not roles_in_phase:
                continue
            async def run_phase(roles):
                return await asyncio.gather(*[call_role(r) for r in roles])
            results = run_async(run_phase(roles_in_phase))
            for agent, text, tok in results:
                outputs[agent] = text
                tokens += tok

        synthesis = outputs.get("ORION", list(outputs.values())[-1] if outputs else "")
        conf_m    = re.search(r"CONFIDENCE:\s*([\d.]+)", synthesis, re.I)
        confidence = float(conf_m.group(1)) if conf_m else 0.85

        return SquadResult(
            squad=squad,
            outputs=outputs,
            synthesis=synthesis,
            confidence=min(0.99, confidence),
            loops_run=1,
            duration_s=round(time.time() - start, 2),
            tokens_used=tokens,
        )

    def format_squad(self, squad: Squad) -> str:
        lines = [
            f"Squad: {squad.name}  [{squad.id}]",
            f"Mission: {squad.mission[:80]}",
            f"Protocol: {squad.protocol}",
            f"Success: {squad.success_def[:80]}",
            f"Max loops: {squad.max_loops}",
            "",
            "Roles:",
        ]
        for r in squad.roles:
            tier_icon = {"opus": "🔵", "sonnet": "🟢", "haiku": "🟡"}.get(r.tier, "⚪")
            lines.append(f"  {tier_icon} [{r.role:12s}] {r.agent:10s} — {r.focus[:50]}")
        return "\n".join(lines)
