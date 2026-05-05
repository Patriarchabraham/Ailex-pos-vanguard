"""
AILEX v6 — neural_depth_intensity.py
Profundidade neural por intensidade (Neural Depth by Intensity — NDI).

Baseado em investigação sobre:
1. Cortical depth processing (Weiler et al., 2022 — Nature Neuroscience):
   Diferentes camadas corticais (L1-L6) processam com intensidades diferentes.
   Camadas superficiais: detecção rápida, baixa intensidade
   Camadas profundas: integração lenta, alta intensidade

2. Deep processing theory (Craik & Lockhart, 1972 — Journal of Verbal Learning):
   Processamento mais profundo = codificação mais duradoura e precisa.
   Profundidade = número de transformações que a informação atravessa.

3. Neural depth of field (Yamins & DiCarlo, 2016 — Nature Neuroscience):
   Hierarquias profundas de processamento modelam melhor a percepção complexa.

Aplicado ao AILEX:
  NDI determina QUANTAS camadas de transformação cada sinal atravessa
  antes de chegar ao ORION:
  - Sinal simples (bug fix) → 1 camada (directo)
  - Sinal médio (feature) → 2 camadas (análise + síntese)
  - Sinal complexo (architecture) → 3+ camadas (análise + integração + meta-síntese)
  A intensidade de cada camada escala com a complexidade detectada.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class DepthLayer:
    level:       int     # 0=surface, 1=medium, 2=deep, 3=meta
    name:        str     # "surface" | "analysis" | "integration" | "meta"
    intensity:   float   # 0-1 processing intensity at this layer
    agents:      List[str]
    transforms:  List[str]  # transformations applied
    output:      str = ""


@dataclass
class NDIProfile:
    domain:      str
    depth:       int        # number of active layers
    intensity:   float      # average intensity across layers
    layers:      List[DepthLayer]
    peak_layer:  int        # layer with highest intensity
    total_transforms: int
    recommendation: str


# Domain → depth profile mapping
DOMAIN_DEPTH_PROFILES: Dict[str, Dict] = {
    "bug":          {"depth": 2, "intensity": 0.7, "peak": 1},
    "code":         {"depth": 2, "intensity": 0.65, "peak": 1},
    "documentation":{"depth": 1, "intensity": 0.4, "peak": 0},
    "testing":      {"depth": 2, "intensity": 0.6, "peak": 1},
    "refactor":     {"depth": 2, "intensity": 0.65, "peak": 1},
    "deploy":       {"depth": 2, "intensity": 0.7, "peak": 1},
    "design":       {"depth": 2, "intensity": 0.6, "peak": 1},
    "mobile":       {"depth": 2, "intensity": 0.65, "peak": 1},
    "feature":      {"depth": 3, "intensity": 0.75, "peak": 2},
    "performance":  {"depth": 3, "intensity": 0.75, "peak": 2},
    "data":         {"depth": 3, "intensity": 0.80, "peak": 2},
    "security":     {"depth": 3, "intensity": 0.85, "peak": 2},
    "strategy":     {"depth": 3, "intensity": 0.80, "peak": 2},
    "architecture": {"depth": 4, "intensity": 0.90, "peak": 3},
    "vague":        {"depth": 4, "intensity": 0.85, "peak": 3},
}

LAYER_DEFINITIONS = [
    {"level": 0, "name": "surface",     "transforms": ["detect", "classify", "route"]},
    {"level": 1, "name": "analysis",    "transforms": ["decompose", "pattern_match", "evaluate"]},
    {"level": 2, "name": "integration", "transforms": ["synthesise", "reconcile", "infer"]},
    {"level": 3, "name": "meta",        "transforms": ["reflect", "abstract", "generalise"]},
]

# Which agents operate at which layer
AGENT_LAYER_MAP: Dict[str, int] = {
    # Surface (L0): fast detection
    "QUINN": 0, "DARWIN": 0, "MERCURY": 0, "ECHO": 0,
    # Analysis (L1): deep analysis
    "DEX": 1, "DARA": 1, "VEGA": 1, "LOGOS": 1, "NEWTON": 1,
    # Integration (L2): cross-signal synthesis
    "ARIA": 2, "FELIX": 2, "NOVA": 2, "ZARA": 2, "UMA": 2,
    # Meta (L3): abstract reasoning
    "ORION": 3, "CHAOS": 3, "TITAN": 3, "SAGE": 3, "MINERVA": 3,
    "PROMETHEUS": 3, "HEGEL": 3, "SPINOZA": 3,
}


class NeuralDepthIntensity:
    """
    Manages processing depth and intensity for AILEX agent hierarchy.
    Deeper processing = higher quality but more compute.
    Intensity scales per layer based on domain complexity.
    """

    def profile(self, domain: str, ambiguity: float, loop: int) -> NDIProfile:
        """Compute depth-intensity profile for current context."""
        base = DOMAIN_DEPTH_PROFILES.get(domain, {"depth": 2, "intensity": 0.7, "peak": 1})

        # Increase depth if ambiguous or early in loop
        depth = base["depth"]
        if ambiguity > 0.5: depth = min(4, depth + 1)
        if loop <= 2:        depth = min(4, depth + 1)

        intensity  = base["intensity"] * (1 + ambiguity * 0.2)
        intensity  = min(1.0, intensity)

        # Build active layers
        layers: List[DepthLayer] = []
        for ld in LAYER_DEFINITIONS[:depth]:
            # Intensity increases with depth (deeper = more processing)
            layer_intensity = intensity * (0.6 + ld["level"] * 0.15)
            layer_intensity = min(1.0, layer_intensity)
            agents = [a for a, l in AGENT_LAYER_MAP.items() if l == ld["level"]]
            layers.append(DepthLayer(
                level=ld["level"], name=ld["name"],
                intensity=round(layer_intensity, 3),
                agents=agents[:4],
                transforms=ld["transforms"],
            ))

        avg_intensity = sum(l.intensity for l in layers) / max(1, len(layers))

        return NDIProfile(
            domain=domain, depth=depth,
            intensity=round(avg_intensity, 3),
            layers=layers,
            peak_layer=base["peak"],
            total_transforms=sum(len(l.transforms) for l in layers),
            recommendation=self._recommend(depth, avg_intensity, domain),
        )

    def route_agents_by_layer(
        self,
        contribs: List[Any],
        profile:  NDIProfile,
    ) -> Dict[int, List[Any]]:
        """Organise contributions by processing layer."""
        by_layer: Dict[int, List[Any]] = {i: [] for i in range(profile.depth)}
        for c in contribs:
            layer = AGENT_LAYER_MAP.get(c.agent, 1)
            layer = min(layer, profile.depth - 1)
            by_layer[layer].append(c)
        return by_layer

    def compute_layer_output(
        self,
        by_layer: Dict[int, List[Any]],
        profile:  NDIProfile,
    ) -> str:
        """
        Produce a depth-structured synthesis.
        Each layer transforms the output of the layer below.
        """
        cumulative = ""
        for layer_def in profile.layers:
            level   = layer_def.level
            agents  = by_layer.get(level, [])
            if not agents:
                continue
            signals = " | ".join(c.signal[:100] for c in agents)
            transforms = " → ".join(layer_def.transforms)
            cumulative += (
                f"\n[L{level} {layer_def.name.upper()} "
                f"intensity={layer_def.intensity:.0%}] "
                f"transforms: {transforms}\n"
                f"  {signals[:200]}\n"
            )
        return cumulative.strip()

    def _recommend(self, depth: int, intensity: float, domain: str) -> str:
        if depth >= 4 and intensity > 0.85:
            return f"Maximum depth activated for {domain} — meta-reasoning engaged"
        if depth >= 3:
            return f"Deep processing for {domain} — integration layer active"
        if depth == 2:
            return f"Standard depth for {domain} — analysis + synthesis"
        return f"Surface processing for {domain} — fast detection mode"

    def format(self, profile: NDIProfile) -> str:
        lines = [
            f"Neural Depth: {profile.depth} layers | Avg intensity: {profile.intensity:.0%}",
            f"Domain: {profile.domain} | Peak layer: L{profile.peak_layer}",
        ]
        for layer in profile.layers:
            bar = "█" * int(layer.intensity * 10)
            lines.append(
                f"  L{layer.level} [{layer.name:11s}] {bar:10s} {layer.intensity:.0%} "
                f"agents={','.join(layer.agents[:3])}"
            )
        lines.append(f"  → {profile.recommendation}")
        return "\n".join(lines)
