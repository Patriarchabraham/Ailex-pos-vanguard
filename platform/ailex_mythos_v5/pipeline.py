"""
AILEX-MYTHOS v5 — pipeline.py
AILEXMythosPipeline: orchestrates Prelude → RecurrentCore → Coda.
"""
from __future__ import annotations

import json
import os
from typing import Optional, Tuple

from .agents   import AnthropicAgentPool
from .coda     import Coda
from .config   import VERSION, MythosCognitiveConfig
from .core     import RecurrentCore
from .memory   import SessionMemory
from .prelude  import Prelude
from .routing  import HiddenState
from .types    import CodaOutput, PreludeOutput


class AILEXMythosPipeline:
    def __init__(
        self,
        cfg:     Optional[MythosCognitiveConfig] = None,
        api_key: Optional[str] = None,
        demo:    bool = False,
    ):
        self.cfg     = cfg or MythosCognitiveConfig()
        self.prelude = Prelude()
        self.coda    = Coda()
        self.memory  = SessionMemory()

        self.agent_pool = None if demo else AnthropicAgentPool(api_key=api_key)
        real_pool       = self.agent_pool if (self.agent_pool and self.agent_pool.available) else None

        self.core     = RecurrentCore(self.cfg, agent_pool=real_pool)
        self.real_api = bool(real_pool)

    def process(
        self,
        request:         str,
        force_loops:     Optional[int] = None,
        override_domain: Optional[str] = None,
        output_format:   str           = "full",
        stream_orion:    bool          = False,
    ) -> Tuple[PreludeOutput, HiddenState, CodaOutput]:
        p      = self.prelude.decode(request)
        domain = override_domain or p.domain

        min_loops = self.memory.suggest_min_loops(domain) if force_loops is None else 1
        self.cfg.min_loops = min_loops
        self.memory.calibrate_curves(self.cfg)

        h = self.core.forward(
            p.to_embedding(), domain, p.secondary_domains,
            p.ambiguity, force_loops,
            request=request, stream_orion=stream_orion,
        )

        coda = self.coda.synthesize(h, p, self.cfg, real_api=self.real_api)
        self.memory.record(request, domain, coda.loops_run, coda.final_confidence, coda.avg_quality)

        return p, h, coda

    def report(
        self,
        p:    PreludeOutput,
        h:    HiddenState,
        coda: CodaOutput,
        fmt:  str = "full",
    ) -> str:
        mode_tag = "REAL API" if coda.real_api else "DEMO"

        if fmt == "json":
            def _to_dict(obj):
                if hasattr(obj, "dict"):
                    return obj.dict()
                if hasattr(obj, "__dataclass_fields__"):
                    from dataclasses import asdict
                    return asdict(obj)
                return str(obj)
            return json.dumps({
                "prelude": _to_dict(p),
                "coda":    _to_dict(coda),
                "version": VERSION,
            }, indent=2, default=str)

        if fmt == "concise":
            return (
                f"AILEX-MYTHOS v{VERSION} [{mode_tag}] | domain={coda.domain} "
                f"T={coda.loops_run} ACT={coda.final_confidence:.1%} "
                f"WER≈{coda.response_error_rate:.1%} tokens={coda.tokens_used}"
            )

        if fmt == "trace_only":
            lines = [f"TRACE [{coda.domain}] [{mode_tag}]"]
            for loop in h.loop_history:
                bt  = " ↩BT" if loop.backtracked else ""
                arb = f" ⚖{loop.arbitration[:40]}..." if loop.arbitration else ""
                lines.append(
                    f"  T={loop.loop:02d} [{loop.mode:11s}] "
                    f"conf={loop.cumulative:.3f} q={loop.quality_score:.2f}"
                    + bt + arb
                    + (" [HALT]" if loop.halted else "")
                )
            return "\n".join(lines)

        # Full report
        sep = "─" * 72
        lines = [
            f"AILEX-MYTHOS v{VERSION}  [{mode_tag}]",
            sep,
            f"PRELUDE  [{p.detected_lang.upper()}]",
            f"  Input:      {p.raw_input!r}",
            f"  Domain:     {p.domain}"
            + (f" + {p.secondary_domains}" if p.secondary_domains else "")
            + f"  (conf={p.confidence:.0%}, ambiguity={p.ambiguity:.0%})",
            f"  Action:     {p.action}",
            f"  Implicit:   {'; '.join(p.implicit[:2])}",
            f"  Spec:       {p.spec}",
        ]

        if coda.early_exit:
            lines += [
                sep,
                f"EARLY EXIT — ambiguity {p.ambiguity:.0%} >= threshold",
                f"Request too vague. Clarification needed.",
                sep,
                f"— AILEX-MYTHOS v{VERSION} · EARLY EXIT",
            ]
            return "\n".join(lines)

        lines += [
            sep,
            f"RECURRENT CORE  T={coda.loops_run} | ACT={coda.final_confidence:.1%} | "
            f"quality(EMA)={coda.avg_quality:.2f} | tokens={coda.tokens_used}",
        ]

        for loop in h.loop_history:
            bt  = " ↩BT" if loop.backtracked else ""
            cf  = f" [{[f'{a}↔{b}' for a,b in loop.conflicts]}]" if loop.conflicts else ""
            arb = (
                f"\n      ORION: {loop.arbitration[:80]}..."
                if loop.arbitration else ""
            )
            lines.append(
                f"  T={loop.loop:02d} [{loop.mode:11s}] "
                f"conf={loop.cumulative:.3f} q={loop.quality_score:.2f} "
                f"agents={loop.active_agents}"
                + bt + cf
                + (" [HALT]" if loop.halted else "")
                + arb
            )

        if coda.real_api and h.loop_history:
            last_orion = next(
                (c for c in reversed(h.loop_history[-1].contributions) if c.agent == "ORION"),
                None,
            )
            if last_orion and "synthesis_failed" not in last_orion.flags:
                lines += [sep, "ORION SYNTHESIS (last loop)", last_orion.signal[:1000]]

        lines += [
            sep,
            f"CODA  status={coda.status.upper()}",
            f"  Agents:      {', '.join(coda.agents_activated)}",
            f"  Domains:     {coda.domain}"
            + (f" + {coda.secondary_domains}" if coda.secondary_domains else ""),
            f"  Validation:  {', '.join(coda.validation_passes)}",
            f"  Conflicts:   {coda.conflicts_resolved if coda.conflicts_resolved else 'none'}",
            f"  WER:         {coda.response_error_rate:.1%}",
            "  Digital Twin:",
        ]
        for risk in coda.digital_twin_risks:
            lines.append(f"    {risk}")

        if coda.arbitrations:
            lines.append("  ORION Arbitrations:")
            for arb in coda.arbitrations[:2]:
                lines.append(f"    {arb[:100]}")

        lines += [
            sep,
            f"— AILEX-MYTHOS v{VERSION} · [{mode_tag}] · T={coda.loops_run} · "
            f"{len(coda.agents_activated)} agents · ACT={coda.final_confidence:.3f} · "
            f"WER≈{coda.response_error_rate:.1%}",
        ]
        return "\n".join(lines)
