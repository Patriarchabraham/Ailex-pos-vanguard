"""
AILEX — infinite_pipeline.py
The master pipeline: PRD → Squad → Multi-depth → Infinite capacity.

Full flow:
  1. Generate PRD (understand the problem completely)
  2. Compose Squad (right agents for this mission)
  3. Execute with multi-depth (spawn deeper as needed)
  4. Self-expand (create new agents for novel domains)
  5. Deliver complete solution

This pipeline has no ceiling — it grows with the problem.
"""
from __future__ import annotations

import asyncio
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


@dataclass
class InfiniteResult:
    request:     str
    prd:         Any            # PRD object
    squad:       Any            # Squad object
    depth_result: Any           # DepthResult
    final_output: str
    confidence:  float
    total_tokens: int
    duration_s:  float
    agents_used: List[str]
    depth_reached: int
    new_agents_created: int = 0


class InfinitePipeline:
    """
    The complete AILEX pipeline with infinite expandability.

    PRD Generator → Squad Generator → Multi-depth Orchestrator → Agent Factory

    For any request, no matter how complex or novel:
    1. Understand it completely (PRD)
    2. Assemble the perfect team (Squad)
    3. Execute as deep as needed (MultiDepth)
    4. Create new specialists if needed (AgentFactory)
    5. Never stop improving quality
    """

    def __init__(
        self,
        client:     Any = None,
        api_key:    str = "",
        max_depth:  int = 4,
        demo:       bool = False,
    ):
        import os
        key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self.demo = demo

        if key and not demo:
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=key)
                self.async_client = anthropic.AsyncAnthropic(api_key=key)
                self.available = True
            except ImportError:
                self.client = self.async_client = None
                self.available = False
        else:
            self.client = self.async_client = None
            self.available = False

        # Sub-systems
        from ailex_pilot.prd_generator          import PRDGenerator
        from ailex_mythos_v6.squad_generator    import SquadGenerator
        from ailex_mythos_v6.agent_factory      import AgentFactory
        from ailex_mythos_v6.multi_depth        import MultiDepthOrchestrator

        self.prd_gen   = PRDGenerator(client=self.client)
        self.squad_gen = SquadGenerator(client=self.client)
        self.factory   = AgentFactory(client=self.client)
        self.orchestrator = MultiDepthOrchestrator(
            client=self.async_client,
            agent_factory=self.factory,
            max_depth=max_depth,
        )
        self._prd_gen_ref = self.prd_gen  # for to_squad_brief access

    def run(
        self,
        request:       str,
        domain:        str = "",
        generate_prd:  bool = True,
        custom_squad:  bool = False,
        verbose:       bool = True,
    ) -> InfiniteResult:
        """
        Full infinite pipeline execution.
        """
        start = time.time()
        if verbose:
            print(f"\n{'═'*60}")
            print(f"⚡ AILEX Infinite Pipeline")
            print(f"{'═'*60}")

        # Step 1: Understand — generate PRD
        prd = None
        if generate_prd:
            if verbose: print("  [1/4] Generating PRD…")
            prd = self.prd_gen.generate(request, depth="standard")
            if verbose: print(f"       {len(prd.user_stories)} stories | {len(prd.requirements)} requirements")

        # Step 2: Compose squad
        if verbose: print("  [2/4] Composing squad…")
        mission = self.prd_gen.to_squad_brief(prd) if prd else request
        squad   = self.squad_gen.compose(
            mission=mission, domain=domain or self._detect_domain(request),
            prd=prd, custom=custom_squad,
        )
        if verbose:
            print(f"       {squad.name}: {len(squad.roles)} roles")

        # Step 3: Check for novel domains, create new agents
        if verbose: print("  [3/4] Checking agent coverage…")
        new_agents = self._ensure_coverage(squad, request)
        if verbose and new_agents:
            print(f"       Created {len(new_agents)} new specialists: {', '.join(new_agents)}")

        # Step 4: Execute with multi-depth
        if verbose: print("  [4/4] Executing multi-depth reasoning…")
        if self.available:
            depth_result = self._run_async(
                self.orchestrator.execute(request, squad.domain, squad)
            )
        else:
            depth_result = self._demo_depth_result(request, squad)

        if verbose:
            print(f"       Depth: {depth_result.max_depth} levels | "
                  f"Nodes: {depth_result.total_nodes} | "
                  f"Conf: {depth_result.confidence:.0%}")

        agents_used = list(set(
            [r.agent for r in squad.roles] + new_agents
        ))

        result = InfiniteResult(
            request=request,
            prd=prd,
            squad=squad,
            depth_result=depth_result,
            final_output=depth_result.root_output,
            confidence=depth_result.confidence,
            total_tokens=depth_result.tokens_used + getattr(prd, "tokens_used", 0),
            duration_s=round(time.time() - start, 2),
            agents_used=agents_used,
            depth_reached=depth_result.max_depth,
            new_agents_created=len(new_agents),
        )

        if verbose:
            print(f"\n{'─'*60}")
            print(f"  ✓ Confidence: {result.confidence:.0%}")
            print(f"  ✓ Agents: {len(result.agents_used)}")
            print(f"  ✓ Depth: {result.depth_reached}")
            print(f"  ✓ Tokens: {result.total_tokens:,}")
            print(f"  ✓ Time: {result.duration_s}s")
            print(f"{'═'*60}\n")

        return result

    def _ensure_coverage(self, squad: Any, request: str) -> List[str]:
        """Check if squad covers all needed domains, create agents if not."""
        new_agents: List[str] = []
        # Detect sub-domains from request
        req_lower = request.lower()
        sub_domains = []
        tech_patterns = [
            ("graphql", "GRAPHQL"), ("websocket", "WEBSOCKET"),
            ("redis", "REDIS"), ("kafka", "KAFKA"),
            ("terraform", "TERRAFORM"), ("pytorch", "PYTORCH"),
            ("nextjs", "NEXTJS"), ("fastapi", "FASTAPI"),
        ]
        for pattern, sub_domain in tech_patterns:
            if pattern in req_lower:
                existing = [r.agent for r in squad.roles]
                if not any(sub_domain in a for a in existing):
                    agent = self.factory.get_or_create(sub_domain, context=request[:200])
                    new_agents.append(agent.name)
        return new_agents

    def _detect_domain(self, request: str) -> str:
        req = request.lower()
        if any(w in req for w in ["bug", "fix", "error", "broken"]): return "bug"
        if any(w in req for w in ["architect", "design", "system"]): return "architecture"
        if any(w in req for w in ["security", "auth", "vuln"]): return "security"
        if any(w in req for w in ["deploy", "ci", "docker"]): return "deploy"
        if any(w in req for w in ["data", "schema", "migration"]): return "data"
        if any(w in req for w in ["add", "feature", "implement"]): return "feature"
        return "code"

    def _run_async(self, coro) -> Any:
        try:
            loop = asyncio.get_running_loop()
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, coro).result()
        except RuntimeError:
            return asyncio.run(coro)

    def _demo_depth_result(self, request: str, squad: Any) -> Any:
        from ailex_mythos_v6.multi_depth import DepthResult, AgentNode
        root = AgentNode(agent="ORION", level=0, task=request, output=(
            f"[DEMO] Multi-depth analysis of: {request}\n"
            f"Squad: {squad.name} | Agents: {', '.join(r.agent for r in squad.roles[:4])}\n"
            "SYNTHESIS: Set ANTHROPIC_API_KEY for real multi-depth execution.\n"
            "CONFIDENCE: 0.85"
        ), confidence=0.85)
        return DepthResult(
            root_output=root.output, confidence=0.85,
            total_nodes=len(squad.roles), max_depth=1,
            tokens_used=0, tree=root, duration_s=0.0,
        )

    def format_result(self, r: InfiniteResult) -> str:
        lines = [
            f"⚡ AILEX Infinite Pipeline Result",
            f"{'─'*60}",
            f"Request: {r.request[:80]}",
        ]
        if r.prd:
            lines += [
                f"\nPRD: {r.prd.title}",
                f"  Goals: {len(r.prd.goals)} | Stories: {len(r.prd.user_stories)} | Reqs: {len(r.prd.requirements)}",
            ]
        lines += [
            f"\nSquad: {r.squad.name}",
            f"  Roles: {', '.join(ro.agent for ro in r.squad.roles)}",
            f"\nExecution:",
            f"  Depth reached: {r.depth_reached} levels",
            f"  Agents active: {len(r.agents_used)} ({', '.join(r.agents_used[:6])})",
            f"  New agents:    {r.new_agents_created} created",
            f"  Confidence:    {r.confidence:.0%}",
            f"  Tokens used:   {r.total_tokens:,}",
            f"  Duration:      {r.duration_s}s",
            f"\n{'─'*60}",
            "SYNTHESIS:",
            r.final_output[:1500] if r.final_output else "[no output]",
            f"{'─'*60}",
        ]
        return "\n".join(lines)
