"""
AILEX v6 — neural_complexity.py
Neural Complexity baseada em Tononi's Integrated Information Theory (IIT).

Φ (phi) mede o quanto um sistema é MAIS do que a soma das suas partes.
  Φ = 0   → sistema totalmente decomponível (agentes independentes, sem integração)
  Φ = max → sistema totalmente integrado (cada parte afecta todas as outras)

Da pesquisa de neurociência:
  - Tononi (2004): "Consciousness and Complexity" — Science
  - Tononi, Sporns, Edelman (1994): "A measure for brain complexity"
  - Oizumi, Albantakis, Tononi (2014): "From the Phenomenology to the Mechanisms of Consciousness" PLOS Computational Biology

Aplicado ao AILEX:
  - Mede quanto os agentes se influenciam mutuamente (integração real)
  - Phi alto = agentes verdadeiramente coordenados
  - Phi baixo = agentes a trabalhar em silos (desperdício)
  - Guia a composição de squads — maximizar Phi

Também implementa:
  - Small-world topology: clustering coefficient + path length (Watts & Strogatz, 1998)
  - Complexity gradient: taxa de mudança de Phi ao longo dos loops
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class ComplexityMeasure:
    phi:                float    # Integrated Information (0-1 normalized)
    clustering:         float    # Agent clustering coefficient
    path_length:        float    # Average info path length between agents
    small_world_index:  float    # SWI > 1 = small-world (optimal)
    integration:        float    # How much agents share information
    segregation:        float    # How much agents maintain independence
    complexity_score:   float    # Integration * Segregation balance
    interpretation:     str


class NeuralComplexityAnalyser:
    """
    Measures integrated information complexity of AILEX agent networks.

    Key insight from Tononi: optimal cognition balances
    INTEGRATION (agents share information) with
    SEGREGATION (agents maintain specialised independence).
    Maximum complexity = maximum balance between the two.
    """

    def measure(
        self,
        contribs:  List[Any],
        h:         Any,
        domain:    str,
    ) -> ComplexityMeasure:
        if not contribs:
            return ComplexityMeasure(0,0,0,0,0,0,0,"No agents")

        n = len(contribs)
        if n < 2:
            return ComplexityMeasure(0.1,1,1,1,0.1,1,0.1,"Single agent")

        # Build agent interaction matrix from signal overlap
        matrix = self._build_interaction_matrix(contribs)

        # Phi: integrated information
        phi = self._compute_phi(matrix, n)

        # Graph metrics
        clustering  = self._clustering_coefficient(matrix, n)
        path_length = self._average_path_length(matrix, n)

        # Small-world index: compare to random graph
        random_clustering  = sum(matrix[i][j] for i in range(n) for j in range(n)) / (n * n)
        random_path        = math.log(n) / max(0.001, math.log(n * random_clustering + 0.001))
        swi = ((clustering / max(0.001, random_clustering)) /
               max(0.001, path_length / max(0.001, random_path)))
        swi = min(5.0, max(0.0, swi))

        # Integration vs Segregation balance
        integration  = sum(matrix[i][j] for i in range(n) for j in range(n) if i != j)
        integration /= max(1, n * (n - 1))
        segregation  = 1.0 - integration

        # Complexity = Integration × Segregation (maximised at 0.5 each)
        complexity = 4 * integration * segregation   # peaks at 1.0 when both = 0.5

        # Interpretation
        interp = self._interpret(phi, swi, complexity)

        return ComplexityMeasure(
            phi=round(phi, 4),
            clustering=round(clustering, 4),
            path_length=round(path_length, 4),
            small_world_index=round(swi, 4),
            integration=round(integration, 4),
            segregation=round(segregation, 4),
            complexity_score=round(complexity, 4),
            interpretation=interp,
        )

    def _build_interaction_matrix(self, contribs: List[Any]) -> List[List[float]]:
        """
        Build n×n matrix: entry [i][j] = how much agent i's output
        influences or overlaps with agent j's.
        Proxy: normalised keyword overlap between agent signals.
        """
        import re
        n = len(contribs)
        matrix = [[0.0] * n for _ in range(n)]

        signals = []
        for c in contribs:
            words = set(re.findall(r"\w+", c.signal.lower()))
            stops = {"the","a","is","it","this","and","or","to","in","of","for","with"}
            signals.append(words - stops)

        for i in range(n):
            for j in range(n):
                if i == j:
                    matrix[i][j] = 1.0
                    continue
                if not signals[i] or not signals[j]:
                    continue
                overlap = len(signals[i] & signals[j])
                union   = len(signals[i] | signals[j])
                # Weight by confidence product
                conf_weight = contribs[i].confidence * contribs[j].confidence
                matrix[i][j] = round((overlap / max(1, union)) * conf_weight, 4)

        return matrix

    def _compute_phi(self, matrix: List[List[float]], n: int) -> float:
        """
        Approximate Φ: measures irreducibility of the system.
        True IIT Φ is NP-hard to compute exactly — this is a tractable approximation.

        Approach: Φ ≈ min mutual information across all possible bipartitions.
        High Φ = no partition can explain the system with less information loss.
        """
        if n < 2:
            return 0.0

        total_info = sum(matrix[i][j] for i in range(n) for j in range(n) if i != j)
        total_info /= max(1, n * (n - 1))

        # Minimum bipartition: find the cut with least information flow
        min_cut = float("inf")
        for k in range(1, n):
            # Partition: {0..k-1} vs {k..n-1}
            cross_flow = sum(
                matrix[i][j]
                for i in range(k) for j in range(k, n)
            ) + sum(
                matrix[i][j]
                for i in range(k, n) for j in range(k)
            )
            cross_flow /= max(1, 2 * k * (n - k))
            min_cut = min(min_cut, cross_flow)

        # Φ = how much the whole exceeds its weakest partition
        phi = max(0.0, total_info - min_cut)
        # Normalise to [0, 1]
        return min(1.0, phi * 4)

    def _clustering_coefficient(self, matrix: List[List[float]], n: int) -> float:
        """Local clustering: how much an agent's neighbours interact with each other."""
        if n < 3:
            return 1.0
        total_cc = 0.0
        for i in range(n):
            neighbours = [j for j in range(n) if j != i and matrix[i][j] > 0.1]
            if len(neighbours) < 2:
                total_cc += 1.0
                continue
            edges_among = sum(
                1 for a in neighbours for b in neighbours
                if a != b and matrix[a][b] > 0.1
            )
            possible = len(neighbours) * (len(neighbours) - 1)
            total_cc += edges_among / max(1, possible)
        return total_cc / n

    def _average_path_length(self, matrix: List[List[float]], n: int) -> float:
        """Average shortest path between any two agents (information flow distance)."""
        if n < 2:
            return 1.0
        # Floyd-Warshall on inverse weights (stronger connection = shorter distance)
        dist = [[float("inf")] * n for _ in range(n)]
        for i in range(n):
            dist[i][i] = 0.0
            for j in range(n):
                if i != j and matrix[i][j] > 0:
                    dist[i][j] = 1.0 / max(0.001, matrix[i][j])
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        paths = [dist[i][j] for i in range(n) for j in range(n) if i != j and dist[i][j] < float("inf")]
        return sum(paths) / max(1, len(paths)) if paths else float("inf")

    def _interpret(self, phi: float, swi: float, complexity: float) -> str:
        if phi > 0.6 and swi > 1.5 and complexity > 0.6:
            return "Optimal: highly integrated small-world network"
        if phi > 0.4 and complexity > 0.4:
            return "Good: balanced integration and specialisation"
        if phi < 0.2:
            return "Low: agents working in silos, minimal cross-pollination"
        if swi < 0.8:
            return "Over-connected: too much redundancy, less specialisation"
        return "Moderate: some integration, room for improvement"

    def gradient(self, loop_measures: List[ComplexityMeasure]) -> float:
        """Rate of change of complexity across loops — rising = improving integration."""
        if len(loop_measures) < 2:
            return 0.0
        return loop_measures[-1].phi - loop_measures[0].phi

    def format(self, m: ComplexityMeasure) -> str:
        return (
            f"Neural Complexity\n"
            f"  Φ (phi):          {m.phi:.4f}  (integrated information)\n"
            f"  Clustering:       {m.clustering:.4f}\n"
            f"  Path length:      {m.path_length:.4f}\n"
            f"  Small-world idx:  {m.small_world_index:.4f}  (>1 = optimal)\n"
            f"  Integration:      {m.integration:.4f}\n"
            f"  Segregation:      {m.segregation:.4f}\n"
            f"  Complexity score: {m.complexity_score:.4f}\n"
            f"  → {m.interpretation}"
        )
