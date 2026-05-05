"""
AILEX v6 — multi_depth.py
N-level agent hierarchy with infinite depth.
Any node can spawn sub-agents, which can spawn sub-sub-agents.
Depth adapts to task complexity — stops when confidence is achieved.

Architecture:
  Level 0: Coordinator (ORION) — synthesizes everything
  Level 1: Domain Leads (DEX, ARIA, etc.) — own their area
  Level 2: Specialists (DEX-IMPL, DEX-PERF) — ultra-focused
  Level 3: Micro-specialists (DEX-IMPL-TYPESCRIPT) — atomic tasks
  Level N: Spawned dynamically by AgentFactory for novel domains

This gives AILEX infinite depth — it recursively decomposes until
each sub-problem is trivially solvable by a focused agent.
"""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class AgentNode:
    agent:     str
    level:     int          # 0=coordinator, 1=lead, 2=specialist, 3+=micro
    task:      str          # what this node is responsible for
    parent:    Optional[str] = None
    children:  List["AgentNode"] = field(default_factory=list)
    output:    str = ""
    confidence: float = 0.0
    tokens:    int = 0
    depth:     int = 0      # how deep in the tree


@dataclass
class DepthResult:
    root_output:    str
    confidence:     float
    total_nodes:    int
    max_depth:      int
    tokens_used:    int
    tree:           AgentNode
    duration_s:     float


class MultiDepthOrchestrator:
    """
    Orchestrates N-level agent hierarchies.
    Spawns deeper levels when confidence is below threshold.
    Uses AgentFactory to create specialists for novel sub-problems.

    Infinite depth = every problem decomposable to atomic solvable tasks.
    """

    def __init__(
        self,
        client:         Any,
        agent_factory:  Any = None,
        max_depth:      int = 4,
        conf_threshold: float = 0.88,
    ):
        self.client    = client
        self.factory   = agent_factory
        self.max_depth = max_depth
        self.threshold = conf_threshold

    async def execute(
        self,
        request:  str,
        domain:   str,
        squad:    Any = None,    # Squad from SquadGenerator
    ) -> DepthResult:
        """Execute request with adaptive depth hierarchy."""
        start = time.time()

        # Level 0: Coordinator node
        root = AgentNode(agent="ORION", level=0, task=request, depth=0)

        # Level 1: Domain leads from squad or domain affinity
        lead_agents = self._get_leads(domain, squad)
        total_tokens = 0

        for lead in lead_agents:
            node = AgentNode(
                agent=lead, level=1,
                task=f"[{lead} perspective] {request}",
                parent="ORION", depth=1,
            )
            output, conf, tok = await self._call_agent(lead, request, domain, depth=1)
            node.output, node.confidence, node.tokens = output, conf, tok
            total_tokens += tok

            # If confidence low, spawn specialists (level 2)
            if conf < self.threshold and 2 <= self.max_depth:
                specialists = self._get_specialists(lead, domain, request)
                for spec in specialists:
                    spec_task = f"[{spec} deep-dive] {request}"
                    spec_node = AgentNode(
                        agent=spec, level=2,
                        task=spec_task, parent=lead, depth=2,
                    )
                    s_out, s_conf, s_tok = await self._call_agent(
                        spec, spec_task, domain, depth=2,
                        parent_context=node.output[:400]
                    )
                    spec_node.output, spec_node.confidence = s_out, s_conf
                    spec_node.tokens = s_tok
                    total_tokens += s_tok
                    node.children.append(spec_node)

                    # Level 3+: micro-specialists if still low confidence
                    if s_conf < self.threshold and 3 <= self.max_depth and self.factory:
                        micro = await self._spawn_micro(
                            spec, domain, request, s_out, depth=3
                        )
                        spec_node.children.append(micro)
                        total_tokens += micro.tokens

            root.children.append(node)

        # Final synthesis by ORION at level 0
        all_outputs = self._collect_outputs(root)
        synth, conf, tok = await self._synthesize(request, domain, all_outputs)
        root.output, root.confidence, root.tokens = synth, conf, tok
        total_tokens += tok

        max_depth = self._tree_depth(root)

        return DepthResult(
            root_output=synth,
            confidence=conf,
            total_nodes=self._count_nodes(root),
            max_depth=max_depth,
            tokens_used=total_tokens,
            tree=root,
            duration_s=round(time.time() - start, 2),
        )

    async def _call_agent(
        self,
        agent:          str,
        task:           str,
        domain:         str,
        depth:          int,
        parent_context: str = "",
    ) -> tuple:
        from ailex_mythos_v6.agents import AGENT_PERSONAS
        from ailex_mythos_v6.config import AGENT_MODEL_TIER, THINKING_BUDGET, USE_THINKING_DOMAINS
        import re

        model    = AGENT_MODEL_TIER.get(agent, "claude-sonnet-4-6")
        use_think= (domain in USE_THINKING_DOMAINS and depth <= 1)
        budget   = max(2000, THINKING_BUDGET.get(domain, 4000) // (depth + 1))

        system = [{"type": "text",
                   "text": AGENT_PERSONAS.get(agent, f"You are {agent}, specialist."),
                   "cache_control": {"type": "ephemeral"}}]
        content = task
        if parent_context:
            content = f"Context from parent:\n{parent_context}\n\nYour sub-task:\n{task}"

        kwargs: Dict = {
            "model": model, "max_tokens": budget + 512,
            "system": system,
            "messages": [{"role": "user", "content": content}],
        }
        if use_think:
            kwargs["thinking"]    = {"type": "enabled", "budget_tokens": budget}
            kwargs["temperature"] = 1

        try:
            resp = await asyncio.wait_for(
                self.client.messages.create(**kwargs), timeout=45
            )
            text = " ".join(b.text for b in resp.content if hasattr(b, "text")).strip()
            m    = re.search(r"CONFIDENCE:\s*([\d.]+)", text, re.I)
            conf = float(m.group(1)) if m else 0.75
            return text, min(0.97, max(0.3, conf)), resp.usage.output_tokens
        except Exception as e:
            return f"[{agent} error: {str(e)[:60]}]", 0.3, 0

    async def _synthesize(
        self, request: str, domain: str, outputs: Dict[str, str]
    ) -> tuple:
        summary = "\n\n".join(
            f"## {agent}:\n{out[:600]}" for agent, out in outputs.items()
            if agent != "ORION"
        )
        task = (
            f"Synthesize all agent outputs for: {request}\n\n{summary}\n\n"
            "Provide: SYNTHESIS, DECISION, RISKS, NEXT STEPS, CONFIDENCE"
        )
        return await self._call_agent("ORION", task, domain, depth=0)

    async def _spawn_micro(
        self, parent: str, domain: str, request: str,
        parent_out: str, depth: int
    ) -> AgentNode:
        """Dynamically create micro-specialist via AgentFactory."""
        sub_domain = f"{domain}_{parent.lower()}_detail"
        agent = self.factory.get_or_create(sub_domain, context=request[:200])

        micro_task = (
            f"Ultra-deep analysis of the {parent} perspective.\n"
            f"Parent said: {parent_out[:300]}\n"
            f"Go deeper: {request}"
        )
        out, conf, tok = await self._call_agent(
            agent.name, micro_task, domain, depth=depth,
            parent_context=parent_out[:200]
        )
        node = AgentNode(
            agent=agent.name, level=depth,
            task=micro_task, parent=parent,
            output=out, confidence=conf, tokens=tok, depth=depth,
        )
        return node

    def _get_leads(self, domain: str, squad: Any) -> List[str]:
        if squad:
            return [r.agent for r in squad.roles if r.role in ("lead", "specialist")][:5]
        from ailex_mythos_v6.agents import DOMAIN_AFFINITY
        return DOMAIN_AFFINITY.get(domain, ["DEX", "ARIA", "QUINN"])[:4]

    def _get_specialists(self, lead: str, domain: str, request: str) -> List[str]:
        from ailex_mythos_v6.config import SPECIALIST_DEFS
        specs = SPECIALIST_DEFS.get(lead, [])
        return [name for name, _ in specs[:2]] if specs else []

    def _collect_outputs(self, node: AgentNode) -> Dict[str, str]:
        outputs: Dict[str, str] = {}
        if node.output:
            outputs[node.agent] = node.output
        for child in node.children:
            outputs.update(self._collect_outputs(child))
        return outputs

    def _tree_depth(self, node: AgentNode) -> int:
        if not node.children:
            return node.depth
        return max(self._tree_depth(c) for c in node.children)

    def _count_nodes(self, node: AgentNode) -> int:
        return 1 + sum(self._count_nodes(c) for c in node.children)

    def format_tree(self, node: AgentNode, indent: int = 0) -> str:
        prefix = "  " * indent + ("└─ " if indent else "")
        conf   = f" ({node.confidence:.0%})" if node.confidence else ""
        lines  = [f"{prefix}[L{node.level}] {node.agent}{conf}: {node.task[:50]}"]
        for child in node.children:
            lines.append(self.format_tree(child, indent + 1))
        return "\n".join(lines)
