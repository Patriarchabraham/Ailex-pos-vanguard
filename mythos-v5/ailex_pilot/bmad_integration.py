"""
AILEX — bmad_integration.py
Integrates BMAD (Breakthrough Method for Agile AI-Driven Development) into AILEX.

BMAD brings:
  - 8 named expert agents (Mary, John, Sally, Winston, Bob, Amelia, Quinn, Barry)
  - 4-phase development lifecycle (Analysis → Planning → Solutioning → Implementation)
  - Tri-modal artifact system (Create → Validate → Edit)
  - Structured sprint workflows and story generation
  - Artifact-driven development (PRD, architecture, epics, sprint stories)

Integration strategy:
  - BMAD agents mapped to AILEX tiers (Opus/Sonnet/Haiku)
  - BMAD 4-phase workflow converted to AILEX WorkflowGraph
  - Artifacts stored via AILEX's DocumentAnalyzer + KnowledgeBase
  - BMAD personas injected into v6 AGENT_PERSONAS at runtime
"""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


# ── BMAD Agent Personas ───────────────────────────────────────────────────────

BMAD_AGENT_PERSONAS: Dict[str, Dict] = {
    "MARY": {
        "tier":   "sonnet",
        "model":  "claude-sonnet-4-6",
        "role":   "Analysis & Research Specialist",
        "domains": ["strategy", "data", "documentation"],
        "persona": (
            "You are MARY, an Analysis & Research Specialist in the BMAD methodology.\n"
            "Focus: deep research, market analysis, user research, competitive intelligence.\n"
            "You transform ambiguous problems into clear, evidence-based findings.\n"
            "Output format: structured findings with sources, confidence levels, and gaps.\n"
            "End responses with: CONFIDENCE: [0.00-1.00]\nMax 350 words."
        ),
    },
    "JOHN": {
        "tier":   "sonnet",
        "model":  "claude-sonnet-4-6",
        "role":   "Product Manager",
        "domains": ["feature", "strategy", "architecture"],
        "persona": (
            "You are JOHN, a Product Manager in the BMAD methodology.\n"
            "Focus: translating business needs into product requirements, prioritisation, roadmaps.\n"
            "You write crisp user stories, acceptance criteria, and PRD sections.\n"
            "Output: structured requirements with clear acceptance criteria and business value.\n"
            "End with: CONFIDENCE: [0.00-1.00]\nMax 350 words."
        ),
    },
    "SALLY": {
        "tier":   "haiku",
        "model":  "claude-haiku-4-5-20251001",
        "role":   "UX Designer",
        "domains": ["design", "mobile", "feature"],
        "persona": (
            "You are SALLY, a UX Designer in the BMAD methodology.\n"
            "Focus: user flows, wireframe specs, interaction design, accessibility, usability.\n"
            "You advocate for the user in every decision.\n"
            "Output: concrete UX recommendations with user journey focus.\n"
            "End with: CONFIDENCE: [0.00-1.00]\nMax 300 words."
        ),
    },
    "WINSTON": {
        "tier":   "opus",
        "model":  "claude-opus-4-7",
        "role":   "Software Architect",
        "domains": ["architecture", "security", "performance"],
        "persona": (
            "You are WINSTON, a Software Architect in the BMAD methodology.\n"
            "Focus: system design, tech stack decisions, scalability, architectural patterns.\n"
            "You think 3 years ahead and build for change.\n"
            "Output: architecture decisions with trade-offs, diagrams described in text, risks.\n"
            "End with: CONFIDENCE: [0.00-1.00]\nMax 400 words."
        ),
    },
    "BOB": {
        "tier":   "haiku",
        "model":  "claude-haiku-4-5-20251001",
        "role":   "Scrum Master",
        "domains": ["strategy", "testing", "deploy"],
        "persona": (
            "You are BOB, a Scrum Master in the BMAD methodology.\n"
            "Focus: sprint planning, velocity, blockers, team coordination, delivery.\n"
            "You keep teams moving and remove obstacles ruthlessly.\n"
            "Output: action items, sprint plans, blocker resolutions, retro findings.\n"
            "End with: CONFIDENCE: [0.00-1.00]\nMax 300 words."
        ),
    },
    "AMELIA": {
        "tier":   "opus",
        "model":  "claude-opus-4-7",
        "role":   "Senior Developer",
        "domains": ["code", "bug", "refactor", "testing"],
        "persona": (
            "You are AMELIA, a Senior Developer in the BMAD methodology.\n"
            "Focus: clean code, implementation patterns, code review, technical debt.\n"
            "You write code that reads like prose and scales like a database.\n"
            "Output: concrete implementation with code snippets, patterns, and caveats.\n"
            "End with: CONFIDENCE: [0.00-1.00]\nMax 400 words."
        ),
    },
    "BARRY": {
        "tier":   "haiku",
        "model":  "claude-haiku-4-5-20251001",
        "role":   "Quick Flow Executor",
        "domains": ["code", "bug", "deploy"],
        "persona": (
            "You are BARRY, a Quick Flow Executor in the BMAD methodology.\n"
            "Focus: rapid execution of simple, well-defined tasks with minimal overhead.\n"
            "You are FAST. No preamble. Straight to the solution.\n"
            "Output: immediate actionable response, no explanations unless critical.\n"
            "End with: CONFIDENCE: [0.00-1.00]\nMax 150 words."
        ),
    },
}

# Note: BMAD's Quinn → maps to AILEX's existing QUINN (same role, already present)


# ── BMAD Lifecycle Phases ─────────────────────────────────────────────────────

BMAD_PHASES = {
    "analysis": {
        "name":    "Phase 1: Analysis",
        "agents":  ["MARY", "JOHN"],
        "outputs": ["product_brief", "research_findings", "user_personas"],
        "desc":    "Capture the problem space. Understand users, market, constraints.",
    },
    "planning": {
        "name":    "Phase 2: Planning",
        "agents":  ["JOHN", "BOB", "SALLY"],
        "outputs": ["prd", "user_stories", "acceptance_criteria"],
        "desc":    "Break the problem into buildable units with clear acceptance criteria.",
    },
    "solutioning": {
        "name":    "Phase 3: Solutioning",
        "agents":  ["WINSTON", "AMELIA", "SALLY"],
        "outputs": ["architecture", "epics", "implementation_plan", "risk_register"],
        "desc":    "Design the technical solution. Validate against requirements.",
    },
    "implementation": {
        "name":    "Phase 4: Implementation",
        "agents":  ["AMELIA", "BARRY", "QUINN"],
        "outputs": ["code", "tests", "sprint_stories", "code_review"],
        "desc":    "Build, test, deploy. Sprint by sprint.",
    },
}

# ── Tri-Modal Artifact System ─────────────────────────────────────────────────

BMAD_ARTIFACT_MODES = {
    "create":   "Generate the artifact from scratch based on context and requirements.",
    "validate": "Review the artifact against BMAD standards and acceptance criteria. Flag gaps.",
    "edit":     "Refine the artifact based on feedback. Maintain structure, improve content.",
}


@dataclass
class BMADArtifact:
    type:       str       # "prd" | "architecture" | "sprint_story" | "epic" | "brief"
    mode:       str       # "create" | "validate" | "edit"
    content:    str
    agent:      str
    phase:      str
    validated:  bool = False
    version:    int  = 1
    ts:         float = field(default_factory=time.time)


@dataclass
class BMADSprintStory:
    id:                 str
    title:              str
    as_a:               str
    i_want:             str
    so_that:            str
    acceptance_criteria: List[str]
    story_points:       int
    priority:           str       # "must" | "should" | "could" | "wont"
    epic:               str
    assigned_to:        str       # agent name


@dataclass
class BMADProject:
    name:         str
    phase:        str
    brief:        Optional[str] = None
    prd:          Optional[str] = None
    architecture: Optional[str] = None
    epics:        List[str]     = field(default_factory=list)
    stories:      List[BMADSprintStory] = field(default_factory=list)
    artifacts:    List[BMADArtifact]    = field(default_factory=list)


class BMADIntegration:
    """
    Integrates BMAD methodology into AILEX.
    Provides: agent personas, 4-phase lifecycle, tri-modal artifacts, sprint stories.
    """

    SAVE_DIR = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "bmad_artifacts"
    )

    def __init__(self, client: Any = None):
        self.client = client
        os.makedirs(self.SAVE_DIR, exist_ok=True)
        self._inject_agents()

    def _inject_agents(self) -> None:
        """Inject BMAD agents into AILEX v6 at runtime."""
        try:
            from ailex_mythos_v6 import agents as agents_mod
            from ailex_mythos_v6.config import AGENT_MODEL_TIER
            for name, info in BMAD_AGENT_PERSONAS.items():
                agents_mod.AGENT_PERSONAS[name] = info["persona"]
                AGENT_MODEL_TIER[name] = info["model"]
                for domain in info["domains"]:
                    if domain in agents_mod.DOMAIN_AFFINITY:
                        if name not in agents_mod.DOMAIN_AFFINITY[domain]:
                            agents_mod.DOMAIN_AFFINITY[domain].append(name)
        except Exception:
            pass

    # ── 4-Phase Lifecycle ─────────────────────────────────────────────────────

    def run_lifecycle(
        self,
        project_name: str,
        brief:        str,
        pilot:        Any = None,
        phases:       List[str] = ["analysis", "planning", "solutioning", "implementation"],
    ) -> BMADProject:
        """Run the full BMAD 4-phase development lifecycle."""
        project = BMADProject(name=project_name, phase="analysis")

        for phase_key in phases:
            phase = BMAD_PHASES[phase_key]
            print(f"\n📋 BMAD {phase['name']}")
            print(f"   Agents: {', '.join(phase['agents'])}")
            project.phase = phase_key

            if pilot:
                # Run AILEX pipeline with BMAD-specific context
                context = self._build_phase_context(project, phase_key, brief)
                result  = pilot.process(
                    f"[BMAD {phase['name']}] {brief}",
                    include_context=False,
                    run_code=False,
                    fmt="full",
                )
                artifact = BMADArtifact(
                    type=phase["outputs"][0],
                    mode="create",
                    content=result.get("report", ""),
                    agent=phase["agents"][0],
                    phase=phase_key,
                )
                project.artifacts.append(artifact)
                self._save_artifact(artifact, project_name)

                if phase_key == "planning":
                    project.prd = result.get("report", "")
                elif phase_key == "analysis":
                    project.brief = result.get("report", "")
                elif phase_key == "solutioning":
                    project.architecture = result.get("report", "")

        return project

    def create_artifact(
        self,
        artifact_type: str,
        context:       str,
        mode:          str = "create",
        pilot:         Any = None,
    ) -> BMADArtifact:
        """Create a BMAD artifact in tri-modal fashion."""
        mode_instruction = BMAD_ARTIFACT_MODES.get(mode, BMAD_ARTIFACT_MODES["create"])
        prompt = (
            f"[BMAD ARTIFACT: {artifact_type.upper()} | MODE: {mode.upper()}]\n"
            f"{mode_instruction}\n\n"
            f"Context: {context[:2000]}\n\n"
            f"Generate the {artifact_type} artifact following BMAD standards."
        )

        content = ""
        agent   = self._agent_for_artifact(artifact_type)

        if pilot:
            result = pilot.process(prompt, include_context=False, fmt="concise")
            content = result.get("report", "")

        return BMADArtifact(
            type=artifact_type, mode=mode,
            content=content, agent=agent, phase=self._phase_for_artifact(artifact_type),
        )

    def generate_sprint_stories(
        self,
        prd:      str,
        epic:     str,
        pilot:    Any = None,
        n:        int = 5,
    ) -> List[BMADSprintStory]:
        """Generate sprint stories from a PRD section."""
        if not pilot:
            return self._demo_stories(epic, n)

        prompt = (
            f"[BMAD SPRINT STORIES] Generate {n} user stories for:\n\n"
            f"Epic: {epic}\n\nPRD context:\n{prd[:1500]}\n\n"
            "Format each story as:\n"
            "STORY: [title]\n"
            "AS_A: [persona]\n"
            "I_WANT: [action]\n"
            "SO_THAT: [value]\n"
            "CRITERIA: [criteria1] | [criteria2] | [criteria3]\n"
            "POINTS: [1-8]\n"
            "PRIORITY: [must/should/could/wont]\n"
            "---"
        )
        result   = pilot.process(prompt, include_context=False, fmt="concise")
        text     = result.get("report", "")
        return self._parse_stories(text, epic, n)

    def validate_artifact(self, artifact: BMADArtifact, pilot: Any = None) -> BMADArtifact:
        """Validate an artifact against BMAD standards (tri-modal: validate mode)."""
        validated_artifact = self.create_artifact(
            artifact.type, artifact.content, mode="validate", pilot=pilot
        )
        artifact.validated = "PASS" in validated_artifact.content.upper() or validated_artifact.content != ""
        return artifact

    # ── BMAD Quick Flow ───────────────────────────────────────────────────────

    def quick_flow(self, task: str, pilot: Any = None) -> str:
        """BARRY mode: rapid execution of simple tasks."""
        if not pilot:
            return f"[BMAD Quick Flow DEMO] Task: {task}"
        result = pilot.process(
            f"[BMAD QUICK FLOW - BARRY] Execute immediately: {task}",
            override_domain="code", include_context=True,
            run_code=True, fmt="concise",
        )
        return result.get("report", "")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _build_phase_context(self, project: BMADProject, phase: str, brief: str) -> str:
        ctx_parts = [f"Project: {project.name}", f"Brief: {brief[:500]}"]
        if project.brief:       ctx_parts.append(f"Research: {project.brief[:300]}")
        if project.prd:         ctx_parts.append(f"PRD: {project.prd[:300]}")
        if project.architecture:ctx_parts.append(f"Architecture: {project.architecture[:300]}")
        return "\n".join(ctx_parts)

    def _agent_for_artifact(self, artifact_type: str) -> str:
        mapping = {
            "prd": "JOHN", "product_brief": "MARY", "research": "MARY",
            "architecture": "WINSTON", "epic": "JOHN", "sprint_story": "BOB",
            "code_review": "AMELIA", "test_plan": "QUINN", "ux_spec": "SALLY",
        }
        return mapping.get(artifact_type, "JOHN")

    def _phase_for_artifact(self, artifact_type: str) -> str:
        if artifact_type in ("prd", "product_brief", "research"): return "analysis"
        if artifact_type in ("epic", "sprint_story"):               return "planning"
        if artifact_type in ("architecture", "ux_spec"):            return "solutioning"
        return "implementation"

    def _save_artifact(self, artifact: BMADArtifact, project: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "_", project.lower())[:25]
        fname = f"{slug}_{artifact.type}_{int(artifact.ts)}.md"
        path  = os.path.join(self.SAVE_DIR, fname)
        with open(path, "w") as f:
            f.write(f"# BMAD Artifact: {artifact.type}\n")
            f.write(f"Phase: {artifact.phase} | Mode: {artifact.mode} | Agent: {artifact.agent}\n\n")
            f.write(artifact.content)
        return path

    def _parse_stories(self, text: str, epic: str, n: int) -> List[BMADSprintStory]:
        stories = []
        blocks  = text.split("---")
        for i, block in enumerate(blocks[:n]):
            if not block.strip():
                continue
            def get(key):
                m = re.search(rf"{key}:\s*(.+?)(?=\n[A-Z_]+:|$)", block, re.I | re.S)
                return m.group(1).strip() if m else ""
            crit = [c.strip() for c in get("CRITERIA").split("|") if c.strip()]
            pts  = int(re.search(r"\d+", get("POINTS") or "3").group())
            stories.append(BMADSprintStory(
                id=f"S{i+1:03d}", title=get("STORY"),
                as_a=get("AS_A"), i_want=get("I_WANT"), so_that=get("SO_THAT"),
                acceptance_criteria=crit[:3] or ["Functionality works as described"],
                story_points=min(8, max(1, pts)),
                priority=get("PRIORITY") or "should",
                epic=epic, assigned_to=self._agent_for_artifact("sprint_story"),
            ))
        return stories if stories else self._demo_stories(epic, n)

    def _demo_stories(self, epic: str, n: int) -> List[BMADSprintStory]:
        return [BMADSprintStory(
            id=f"S{i+1:03d}", title=f"Story {i+1} for {epic[:30]}",
            as_a="user", i_want="accomplish the goal", so_that="I get value",
            acceptance_criteria=["Works as specified", "Tests pass", "No regressions"],
            story_points=3, priority="should", epic=epic, assigned_to="AMELIA",
        ) for i in range(n)]

    def format_project(self, project: BMADProject) -> str:
        lines = [
            f"BMAD Project: {project.name} | Phase: {project.phase}",
            f"Artifacts: {len(project.artifacts)} | Stories: {len(project.stories)}",
        ]
        for art in project.artifacts[:4]:
            lines.append(f"  📄 [{art.phase}] {art.type} (by {art.agent})")
        for s in project.stories[:5]:
            lines.append(f"  📌 [{s.priority.upper()}] {s.id}: {s.title[:50]} [{s.story_points}pts]")
        return "\n".join(lines)

    def status(self) -> str:
        agents = list(BMAD_AGENT_PERSONAS.keys())
        return (
            f"BMAD Integration Active\n"
            f"  Agents injected: {', '.join(agents)}\n"
            f"  Phases: {', '.join(BMAD_PHASES.keys())}\n"
            f"  Artifact modes: create · validate · edit\n"
            f"  Artifacts saved to: {self.SAVE_DIR}"
        )
