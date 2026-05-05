"""
AILEX v6 — neural_connectivity.py
Conexão neural: conectividade estrutural + funcional entre agentes.

Baseado em investigação sobre:
1. Structural connectivity (Sporns, 2011 — "Networks of the Brain"):
   Mapa de conexões anatómicas — quem pode falar com quem.

2. Functional connectivity (Friston, 1994 — Human Brain Mapping):
   Correlação temporal entre regiões durante actividade — quem ESTÁ a falar com quem.

3. Effective connectivity (Friston, 2003):
   Influência causal directa — quem está a INFLUENCIAR quem.

4. Rich-club organization (van den Heuvel & Sporns, 2011 — Journal of Neuroscience):
   Nós de alto grau (hubs) conectam-se preferencialmente entre si.
   Descoberta: ORION e leads formam um "rich club" — hub de integração.

5. Hub-and-spoke topology (Rogers et al., 2004):
   Hubs centrais (ORION) conectados a spokes especializados (agentes de domínio).
   Spokes não se conectam directamente — passa pelo hub.

Aplicado ao AILEX:
  - Mede a rede de conexões entre agentes em tempo real
  - Identifica hubs (agentes mais conectados = mais influentes)
  - Detecta bottlenecks (agentes que bloqueiam informação)
  - Optimiza rotas de informação entre agentes
  - Rich-club detection: quem forma o conselho executivo dinâmico
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple


@dataclass
class ConnectivityEdge:
    source:   str
    target:   str
    weight:   float    # 0-1 connection strength
    kind:     str      # "structural" | "functional" | "effective"


@dataclass
class ConnectivityMap:
    edges:           List[ConnectivityEdge]
    hubs:            List[Tuple[str, float]]   # (agent, centrality)
    bottlenecks:     List[str]
    rich_club:       List[str]                 # highly connected hub agents
    avg_degree:      float
    network_density: float
    hub_score:       Dict[str, float]
    info_flow:       Dict[str, float]          # how much info flows through each agent


class NeuralConnectivityMap:
    """
    Maps the live connectivity network between AILEX agents.
    Tracks who influences whom, identifies communication hubs,
    and optimises information flow.
    """

    # Base structural connections (always exist regardless of content)
    STRUCTURAL: List[Tuple[str, str]] = [
        ("ORION", "DEX"), ("ORION", "ARIA"), ("ORION", "QUINN"),
        ("ORION", "NOVA"), ("ORION", "FELIX"), ("ORION", "DARA"),
        ("DEX",   "QUINN"), ("DEX",  "ARIA"),
        ("ARIA",  "FELIX"), ("ARIA", "DARA"),
        ("NOVA",  "KAI"),   ("TITAN","MINERVA"),
        ("CHAOS", "ORION"),
    ]

    def map(
        self,
        contribs:   List[Any],
        h:          Any,
        domain:     str,
    ) -> ConnectivityMap:
        """Compute full connectivity map from current agent contributions."""
        agents = [c.agent for c in contribs]
        if not agents:
            return ConnectivityMap([], [], [], [], 0, 0, {}, {})

        # Build edges: structural + functional (from signal overlap)
        edges = self._build_edges(contribs, agents)

        # Compute degree centrality
        degree: Dict[str, float] = {a: 0.0 for a in agents}
        for e in edges:
            if e.source in degree: degree[e.source] += e.weight
            if e.target in degree: degree[e.target] += e.weight

        # Normalise degree
        max_deg = max(degree.values()) if any(degree.values()) else 1.0
        hub_score = {a: d / max_deg for a, d in degree.items()}

        # Identify hubs (top 30% by degree)
        sorted_agents = sorted(hub_score.items(), key=lambda x: -x[1])
        hub_threshold = 0.7
        hubs     = [(a, s) for a, s in sorted_agents if s >= hub_threshold]
        hub_names= [a for a, _ in hubs]

        # Rich club: hubs that connect to each other
        rich_club = [
            a for a in hub_names
            if any(e.source == a and e.target in hub_names for e in edges)
            or any(e.target == a and e.source in hub_names for e in edges)
        ]

        # Bottlenecks: agents with high betweenness (lie on many paths)
        bottlenecks = self._find_bottlenecks(edges, agents)

        # Information flow: how much info passes through each agent
        info_flow = self._info_flow(edges, agents, hub_score)

        n = len(agents)
        max_edges = n * (n - 1) / 2 if n > 1 else 1
        density   = len(edges) / max_edges

        avg_degree = sum(degree.values()) / max(1, len(degree))

        return ConnectivityMap(
            edges=edges,
            hubs=hubs[:5],
            bottlenecks=bottlenecks[:3],
            rich_club=rich_club[:5],
            avg_degree=round(avg_degree, 3),
            network_density=round(density, 3),
            hub_score=hub_score,
            info_flow=info_flow,
        )

    def _build_edges(
        self, contribs: List[Any], agents: List[str]
    ) -> List[ConnectivityEdge]:
        import re
        edges: List[ConnectivityEdge] = []
        seen: Set[Tuple[str,str]] = set()

        # Structural connections (always present if both agents active)
        active_set = set(agents)
        for src, tgt in self.STRUCTURAL:
            if src in active_set and tgt in active_set:
                key = (min(src,tgt), max(src,tgt))
                if key not in seen:
                    edges.append(ConnectivityEdge(src, tgt, 0.6, "structural"))
                    seen.add(key)

        # Functional connections (from signal content overlap)
        signals = {}
        for c in contribs:
            words = frozenset(re.findall(r"\w+", c.signal.lower()))
            stops = {"the","a","is","it","this","and","or","to","in","of"}
            signals[c.agent] = words - stops

        agent_list = list(signals.keys())
        for i, a1 in enumerate(agent_list):
            for a2 in agent_list[i+1:]:
                s1, s2 = signals[a1], signals[a2]
                if not s1 or not s2:
                    continue
                overlap = len(s1 & s2) / max(1, len(s1 | s2))
                if overlap > 0.15:
                    key = (min(a1,a2), max(a1,a2))
                    # Update existing or add new
                    existing = next((e for e in edges if (e.source,e.target)==(a1,a2)
                                     or (e.source,e.target)==(a2,a1)), None)
                    if existing:
                        existing.weight = min(1.0, existing.weight + overlap * 0.4)
                        existing.kind   = "functional"
                    elif key not in seen:
                        edges.append(ConnectivityEdge(a1, a2, overlap, "functional"))
                        seen.add(key)

        return edges

    def _find_bottlenecks(
        self, edges: List[ConnectivityEdge], agents: List[str]
    ) -> List[str]:
        """Agents that bridge otherwise disconnected parts of the network."""
        # Simple betweenness proxy: agents that appear in most shortest paths
        # Approximation: agents with high degree AND connections across clusters
        from_counts: Dict[str, int] = {}
        to_counts:   Dict[str, int] = {}
        for e in edges:
            from_counts[e.source] = from_counts.get(e.source, 0) + 1
            to_counts[e.target]   = to_counts.get(e.target, 0) + 1

        # Bottleneck = high both in-degree and out-degree (bridges)
        btw: Dict[str, int] = {}
        for a in agents:
            btw[a] = from_counts.get(a, 0) + to_counts.get(a, 0)

        return [a for a, _ in sorted(btw.items(), key=lambda x: -x[1])[:3]
                if btw[a] >= 3]

    def _info_flow(
        self,
        edges:     List[ConnectivityEdge],
        agents:    List[str],
        hub_score: Dict[str, float],
    ) -> Dict[str, float]:
        """Estimate information flow through each agent (normalised)."""
        flow: Dict[str, float] = {a: hub_score.get(a, 0.1) for a in agents}
        for e in edges:
            flow[e.source] = flow.get(e.source, 0) + e.weight * 0.2
            flow[e.target] = flow.get(e.target, 0) + e.weight * 0.2
        max_f = max(flow.values()) if flow and any(v > 0 for v in flow.values()) else 1.0
        return {a: round(f / max_f, 3) for a, f in flow.items()}

    def optimise_routing(
        self,
        conn_map: ConnectivityMap,
        contribs: List[Any],
    ) -> List[Any]:
        """
        Re-order contributions by information flow:
        high-flow agents contribute first → better context for later agents.
        """
        flow = conn_map.info_flow
        return sorted(contribs, key=lambda c: flow.get(c.agent, 0), reverse=True)

    def format(self, m: ConnectivityMap) -> str:
        lines = [
            f"Neural Connectivity: {len(m.edges)} edges | density={m.network_density:.0%}",
            f"Avg degree: {m.avg_degree:.2f}",
        ]
        if m.hubs:
            lines.append("Hubs (most connected):")
            for agent, score in m.hubs[:4]:
                bar = "█" * int(score * 8)
                lines.append(f"  {agent:10s} [{bar:8s}] {score:.0%}")
        if m.rich_club:
            lines.append(f"Rich club: {', '.join(m.rich_club)}")
        if m.bottlenecks:
            lines.append(f"Bottlenecks: {', '.join(m.bottlenecks)}")
        return "\n".join(lines)
