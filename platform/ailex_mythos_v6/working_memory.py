"""
AILEX v6 — working_memory.py
Working memory as g-factor (Baddeley, Conway, Engle).
The core bottleneck of intelligence is working memory capacity.

Key insight from research: WM is NOT a passive store — it actively:
  1. FOCUSES attention on relevant information
  2. REHEARSES important signals
  3. TRANSFORMS information into actionable form
  4. ACTIVELY FORGETS low-value content (critical!)

Applied to AILEX:
- HiddenState.knowledge is the working memory
- Active forgetting: remove stale/low-confidence signals
- Prioritisation: weight recent + high-quality signals more
- Transformation: compress raw agent outputs into structured knowledge
- Rehearsal: reinforce signals that appear across multiple agents
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class WorkingMemorySlot:
    agent:       str
    signal:      str      # compressed signal
    confidence:  float
    loop:        int
    weight:      float    # current salience weight
    reinforced:  int = 1  # times this was confirmed by other agents
    ts:          float = field(default_factory=time.time)


class WorkingMemoryOptimiser:
    """
    Manages AILEX's working memory (HiddenState.knowledge) with active
    cognitive processes: focus, rehearsal, transformation, forgetting.

    Implements Baddeley's multi-component model adapted for AI:
    - Phonological loop → recent signal rehearsal
    - Visuospatial sketchpad → structural pattern holding
    - Central executive → attentional focus and management
    - Episodic buffer → integration with long-term memory
    """

    CAPACITY       = 7   # Miller's Law: 7±2 meaningful chunks
    DECAY_RATE     = 0.15  # confidence decay per loop
    REHEARSAL_BOOST= 0.12  # boost when signal confirmed by another agent

    def __init__(self, capacity: int = CAPACITY):
        self.capacity = capacity
        self._slots: Dict[str, WorkingMemorySlot] = {}

    def update(
        self,
        knowledge: Dict,
        loop:      int,
        quality:   float,
    ) -> Dict:
        """
        Update working memory with new knowledge from a loop.
        1. Integrate new signals
        2. Reinforce cross-confirmed signals
        3. Decay old signals
        4. Forget below threshold
        5. Return optimised knowledge dict
        """
        # Step 1: Integrate new knowledge into slots
        for agent, info in knowledge.items():
            if isinstance(info, dict):
                conf   = info.get("confidence", 0.5)
                signal = info.get("signal", "")[:200]
                l      = info.get("loop", loop)
            else:
                conf, signal, l = 0.5, str(info)[:200], loop

            if agent in self._slots:
                slot = self._slots[agent]
                # Rehearsal: boost if similar signal persists
                if self._similar(signal, slot.signal):
                    slot.confidence = min(0.97, slot.confidence + self.REHEARSAL_BOOST)
                    slot.reinforced += 1
                slot.signal = signal
                slot.loop   = l
            else:
                self._slots[agent] = WorkingMemorySlot(
                    agent=agent, signal=signal,
                    confidence=conf, loop=l, weight=conf,
                )

        # Step 2: Cross-reinforcement — agents that agree boost each other
        self._cross_reinforce()

        # Step 3: Decay
        for slot in self._slots.values():
            age_penalty = max(0, (loop - slot.loop)) * self.DECAY_RATE
            slot.weight = slot.confidence * (1 - age_penalty * 0.3)

        # Step 4: Active forgetting — prune beyond capacity
        if len(self._slots) > self.capacity:
            self._forget(quality)

        # Step 5: Transform back to knowledge dict
        return {
            agent: {
                "signal":     slot.signal,
                "confidence": slot.confidence,
                "weight":     slot.weight,
                "loop":       slot.loop,
                "reinforced": slot.reinforced,
            }
            for agent, slot in self._slots.items()
        }

    def _cross_reinforce(self) -> None:
        """Boost agents whose signals are corroborated by others."""
        agents  = list(self._slots.values())
        for i, s1 in enumerate(agents):
            for s2 in agents[i+1:]:
                if self._similar(s1.signal, s2.signal):
                    s1.confidence = min(0.97, s1.confidence + self.REHEARSAL_BOOST * 0.5)
                    s2.confidence = min(0.97, s2.confidence + self.REHEARSAL_BOOST * 0.5)
                    s1.reinforced += 1
                    s2.reinforced += 1

    def _forget(self, quality: float) -> None:
        """
        Active forgetting: remove lowest-weight slots.
        Higher quality run → more aggressive pruning (efficiency).
        Biology: high-IQ brains are better at suppressing irrelevant info.
        """
        # Sort by composite value: weight × reinforced × recency
        ranked = sorted(
            self._slots.items(),
            key=lambda x: x[1].weight * math.sqrt(x[1].reinforced),
        )
        # Always protect ORION
        forget_count = max(0, len(self._slots) - self.capacity)
        forgettable  = [(a, s) for a, s in ranked if a != "ORION"]
        for agent, _ in forgettable[:forget_count]:
            del self._slots[agent]

    def _similar(self, a: str, b: str) -> bool:
        """Check if two signals are semantically similar (keyword overlap)."""
        wa = set(a.lower().split())
        wb = set(b.lower().split())
        if not wa or not wb:
            return False
        return len(wa & wb) / max(len(wa | wb), 1) > 0.25

    def get_active_focus(self) -> List[str]:
        """
        Return the agents currently in attentional focus (top-N by weight).
        Biology: central executive selects what gets conscious processing.
        """
        ranked = sorted(
            self._slots.items(),
            key=lambda x: x[1].weight * x[1].reinforced,
            reverse=True,
        )
        return [agent for agent, _ in ranked[:5]]

    def rehearse_key_insight(self, insight: str) -> None:
        """
        Explicitly rehearse an important insight.
        Stores as a synthetic 'MEMORY' slot with high weight.
        """
        self._slots["MEMORY"] = WorkingMemorySlot(
            agent="MEMORY", signal=insight[:300],
            confidence=0.9, loop=0, weight=0.95,
        )

    def capacity_used(self) -> float:
        return len(self._slots) / self.capacity

    def summary(self) -> str:
        lines = [f"Working Memory: {len(self._slots)}/{self.capacity} slots used"]
        for agent, slot in sorted(
            self._slots.items(), key=lambda x: -x[1].weight
        ):
            lines.append(
                f"  {agent:10s} conf={slot.confidence:.2f} "
                f"weight={slot.weight:.2f} reinforced={slot.reinforced}x"
            )
        return "\n".join(lines)
