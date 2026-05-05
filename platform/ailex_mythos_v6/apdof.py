"""
AILEX v6 — apdof.py
APDOF: Adaptive Probabilistic Degrees of Freedom

Baseado em investigação sobre liberdades cognitivas do sistema nervoso:

1. Degrees of Freedom (DOF) em sistemas cognitivos (Bernstein, 1967):
   O sistema nervoso resolve o "problema das redundâncias" — mais graus de
   liberdade do que o necessário. Cérebros inteligentes aproveitam esta
   redundância de forma ADAPTATIVA.

2. Probabilistic cognition (Knill & Pouget, 2004 — Nature Neuroscience):
   O cérebro opera como um motor de inferência Bayesiana — cada decisão
   é uma distribuição de probabilidade, não um valor fixo.

3. Adaptive DOF (Latash, 2012 — Motor Control):
   Sistemas altamente inteligentes REDUZEM os graus de liberdade activos
   em contextos familiares e EXPANDEM em contextos novos.

Aplicado ao AILEX:
  - APDOF activo = quantas dimensões independentes de raciocínio estão activas
  - Em domínios familiares: reduzir DOF (eficiência, menor custo)
  - Em domínios novos/ambíguos: expandir DOF (exploração, cobertura máxima)
  - Probabilistic weighting: cada agente tem uma distribuição de confiança,
    não um valor pontual
  - Adaptive compression: comprimir o espaço de busca quando há evidência suficiente
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class APDOFState:
    active_dof:       int        # graus de liberdade activos neste momento
    max_dof:          int        # máximo teórico (= número de agentes)
    dof_ratio:        float      # active/max (1.0 = exploração total, 0.3 = focado)
    mode:             str        # "explore" | "exploit" | "compress"
    entropy:          float      # entropia das distribuições de confiança
    effective_n:      float      # N efectivo de agentes independentes
    redundancy:       float      # proporção de raciocínio redundante
    novel_dims:       int        # dimensões genuinamente novas neste loop
    compressed:       bool       # se DOF foi comprimido neste step
    recommendation:   str        # o que o sistema deve fazer


class APDOFEngine:
    """
    Adaptive Probabilistic Degrees of Freedom engine.

    Gere o espaço de raciocínio do AILEX de forma adaptativa:
    - Domínio familiar + alta confiança → comprimir DOF (eficiência)
    - Domínio novo + baixa confiança → expandir DOF (exploração)
    - Conflito entre agentes → aumentar DOF para resolver tensão
    - Consenso entre agentes → reduzir DOF (redundância eliminada)
    """

    # Thresholds
    COMPRESS_THRESHOLD  = 0.85    # confiança acima desta → comprimir DOF
    EXPLORE_THRESHOLD   = 0.50    # confiança abaixo desta → expandir DOF
    REDUNDANCY_THRESHOLD= 0.40    # redundância acima desta → cortar agentes

    def compute(
        self,
        contribs:   List[Any],
        h:          Any,
        domain:     str,
        ambiguity:  float,
        loop:       int,
    ) -> APDOFState:
        """Compute current APDOF state."""
        if not contribs:
            return APDOFState(0,0,0,"explore",0,0,0,0,False,"No agents — expand DOF")

        n = len(contribs)

        # Distribuição de probabilidade das confianças (Bayesian view)
        confs  = [c.confidence for c in contribs]
        probs  = self._normalise(confs)

        # Entropia de Shannon da distribuição de confiança
        # Alta entropia = incerteza distribuída = explora mais DOF
        # Baixa entropia = concentrada num agente = pode comprimir
        entropy = self._shannon_entropy(probs)

        # N efectivo (Effective Sample Size — ESS):
        # Quantos agentes genuinamente independentes existem?
        # ESS = 1 se um agente domina tudo; ESS = n se todos iguais
        effective_n = self._effective_n(probs)

        # Redundância: quanto do raciocínio é repetido entre agentes
        redundancy = self._redundancy(contribs)

        # Dimensões novas: agentes com sinal substancialmente diferente dos anteriores
        novel_dims = self._count_novel_dimensions(contribs, h)

        # Determinar modo (explore / exploit / compress)
        avg_conf = sum(confs) / len(confs)
        mode, active_dof, compressed = self._determine_mode(
            avg_conf, entropy, effective_n, redundancy, ambiguity, n
        )

        recommendation = self._recommend(mode, active_dof, n, redundancy, novel_dims)

        return APDOFState(
            active_dof=active_dof,
            max_dof=n,
            dof_ratio=round(active_dof / max(1, n), 3),
            mode=mode,
            entropy=round(entropy, 4),
            effective_n=round(effective_n, 2),
            redundancy=round(redundancy, 3),
            novel_dims=novel_dims,
            compressed=compressed,
            recommendation=recommendation,
        )

    def _normalise(self, values: List[float]) -> List[float]:
        total = sum(values)
        if total == 0:
            return [1 / len(values)] * len(values)
        return [v / total for v in values]

    def _shannon_entropy(self, probs: List[float]) -> float:
        """H = -Σ p·log(p) — measures uncertainty in the distribution."""
        h = 0.0
        for p in probs:
            if p > 0:
                h -= p * math.log2(p)
        # Normalise to [0, 1] by dividing by log2(n)
        max_h = math.log2(max(2, len(probs)))
        return h / max_h

    def _effective_n(self, probs: List[float]) -> float:
        """
        ESS = 1 / Σ(p²) — effective number of independent agents.
        From importance sampling / particle filter theory.
        ESS=1 means one agent dominates; ESS=n means equal weight.
        """
        sum_sq = sum(p * p for p in probs)
        return 1.0 / max(0.001, sum_sq)

    def _redundancy(self, contribs: List[Any]) -> float:
        """
        Proportion of signals that are redundant (duplicate information).
        Based on pairwise keyword overlap.
        """
        import re
        if len(contribs) < 2:
            return 0.0
        signals = []
        for c in contribs:
            words = frozenset(re.findall(r"\w+", c.signal.lower()))
            signals.append(words)
        redundant_pairs = 0
        total_pairs     = 0
        for i in range(len(signals)):
            for j in range(i + 1, len(signals)):
                overlap = len(signals[i] & signals[j]) / max(1, len(signals[i] | signals[j]))
                if overlap > 0.5:
                    redundant_pairs += 1
                total_pairs += 1
        return redundant_pairs / max(1, total_pairs)

    def _count_novel_dimensions(self, contribs: List[Any], h: Any) -> int:
        """Count agents whose output adds a genuinely new dimension."""
        if not hasattr(h, "knowledge") or not h.knowledge:
            return len(contribs)
        import re
        past_words = set()
        for info in h.knowledge.values():
            sig = info.get("signal", "") if isinstance(info, dict) else str(info)
            past_words |= set(re.findall(r"\w+", sig.lower()))
        novel = 0
        for c in contribs:
            curr_words = set(re.findall(r"\w+", c.signal.lower()))
            new_words  = curr_words - past_words
            if len(new_words) / max(1, len(curr_words)) > 0.3:
                novel += 1
        return novel

    def _determine_mode(
        self,
        avg_conf:   float,
        entropy:    float,
        eff_n:      float,
        redundancy: float,
        ambiguity:  float,
        n:          int,
    ) -> Tuple[str, int, bool]:
        """
        Determine DOF mode based on current state.
        Returns (mode, active_dof, compressed).
        """
        if avg_conf >= self.COMPRESS_THRESHOLD and redundancy >= self.REDUNDANCY_THRESHOLD:
            # High confidence + high redundancy → compress
            # Keep only ESS agents (the effective independent ones)
            active = max(2, int(eff_n))
            return "compress", active, True

        if avg_conf <= self.EXPLORE_THRESHOLD or ambiguity > 0.6:
            # Low confidence or high ambiguity → explore all DOF
            return "explore", n, False

        # Default: exploit with moderate DOF
        active = max(2, min(n, int(eff_n * 1.5)))
        return "exploit", active, False

    def _recommend(
        self,
        mode:      str,
        active:    int,
        total:     int,
        redundancy:float,
        novel:     int,
    ) -> str:
        if mode == "compress":
            return (
                f"Compress: reduce to {active}/{total} active agents — "
                f"{redundancy:.0%} redundancy detected"
            )
        if mode == "explore":
            return (
                f"Explore: maintain all {total} DOF — "
                f"low confidence, {novel} novel dimensions found"
            )
        return (
            f"Exploit: focus on {active}/{total} effective agents — "
            f"balanced exploration/exploitation"
        )

    def adjust_routing(
        self,
        state:     APDOFState,
        contribs:  List[Any],
    ) -> List[Any]:
        """
        Apply APDOF to agent contributions:
        If in compress mode, return only top-N by confidence.
        """
        if not state.compressed or state.active_dof >= len(contribs):
            return contribs
        # Keep ORION + top agents by confidence
        orion  = [c for c in contribs if c.agent == "ORION"]
        others = sorted(
            [c for c in contribs if c.agent != "ORION"],
            key=lambda c: c.confidence, reverse=True,
        )
        return orion + others[:state.active_dof]

    def format(self, state: APDOFState) -> str:
        bar = "█" * int(state.dof_ratio * 10) + "░" * (10 - int(state.dof_ratio * 10))
        return (
            f"APDOF [{state.mode.upper()}]\n"
            f"  Active DOF:   {state.active_dof}/{state.max_dof}  [{bar}] {state.dof_ratio:.0%}\n"
            f"  Entropy:      {state.entropy:.4f}  (0=certain, 1=maximum uncertainty)\n"
            f"  Effective N:  {state.effective_n:.2f}  independent agents\n"
            f"  Redundancy:   {state.redundancy:.0%}\n"
            f"  Novel dims:   {state.novel_dims}\n"
            f"  Compressed:   {state.compressed}\n"
            f"  → {state.recommendation}"
        )
