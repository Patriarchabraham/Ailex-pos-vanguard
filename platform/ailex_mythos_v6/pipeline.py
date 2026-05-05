"""AILEX-MYTHOS v6 — pipeline.py"""
from __future__ import annotations
import json, os, sys
from typing import Optional, Tuple
from .agents   import AnthropicAgentPool
from .coda     import Coda
from .config   import VERSION, MythosCognitiveConfig
from .core     import RecurrentCore
from .memory   import SessionMemory
from .prelude  import Prelude
from .routing  import HiddenState
from .types    import CodaOutput, CritiqueResult, PreludeOutput

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


class AILEXMythosPipeline:
    def __init__(self, cfg: Optional[MythosCognitiveConfig] = None,
                 api_key: Optional[str] = None, demo: bool = False):
        self.cfg     = cfg or MythosCognitiveConfig()
        self.prelude = Prelude()
        self.coda    = Coda()
        self.memory  = SessionMemory()
        pool         = None if demo else AnthropicAgentPool(api_key=api_key)
        real_pool    = pool if (pool and pool.available) else None
        self.core    = RecurrentCore(self.cfg, agent_pool=real_pool)
        self.real_api = bool(real_pool)

    def process(self, request: str, force_loops: Optional[int] = None,
                override_domain: Optional[str] = None,
                output_format: str = "full") -> Tuple[PreludeOutput, HiddenState, CodaOutput]:
        p      = self.prelude.decode(request)
        domain = override_domain or p.domain
        min_l  = self.memory.suggest_min_loops(domain) if force_loops is None else 1
        self.cfg.min_loops = min_l
        self.memory.calibrate_curves(self.cfg)
        h, critique = self.core.forward(
            p.to_embedding(), domain, p.secondary_domains,
            p.ambiguity, force_loops, request=request,
        )
        coda = self.coda.synthesize(h, p, self.cfg, self.real_api, critique)
        self.memory.record(request, domain, coda.loops_run,
                           coda.final_confidence, coda.avg_quality)
        return p, h, coda

    def report(self, p: PreludeOutput, h: HiddenState, coda: CodaOutput,
               fmt: str = "full") -> str:
        mode_tag = "REAL API" if coda.real_api else "DEMO"

        if fmt == "json":
            return json.dumps({"prelude": p.model_dump(), "coda": coda.model_dump(),
                                "version": VERSION}, indent=2, default=str)

        if fmt == "concise":
            spec_info = f" specs={coda.specialists_run}" if coda.specialists_run else ""
            nl_info   = f" neural=[{','.join(coda.neural_layers_used)}]" if coda.neural_layers_used else ""
            chaos_info = f" chaos={coda.critique.severity}" if coda.critique else ""
            return (f"AILEX-MYTHOS v{VERSION} [{mode_tag}] | domain={coda.domain} "
                    f"T={coda.loops_run} ACT={coda.final_confidence:.1%} "
                    f"WER≈{coda.response_error_rate:.1%}{spec_info}{nl_info}{chaos_info}")

        if fmt == "trace_only":
            lines = [f"TRACE [{coda.domain}] [{mode_tag}] v{VERSION}"]
            for loop in h.loop_history:
                bt  = " ↩BT" if loop.backtracked else ""
                nl  = f" NL:[{','.join(loop.neural_insights.get('active_layers',[]))}]" if loop.neural_insights else ""
                lines.append(f"  T={loop.loop:02d} [{loop.mode:11s}] "
                              f"conf={loop.cumulative:.3f} q={loop.quality_score:.2f}"
                              + bt + nl + (" [HALT]" if loop.halted else ""))
            return "\n".join(lines)

        sep = "─" * 76
        lines = [
            f"AILEX-MYTHOS v{VERSION}  [{mode_tag}]  ◆ 33 AGENTS · 8 NEURAL LAYERS · CHAOS CRITIC",
            sep,
            f"PRELUDE  [{p.detected_lang.upper()}]",
            f"  Input:      {p.raw_input!r}",
            f"  Domain:     {p.domain}" + (f" + {p.secondary_domains}" if p.secondary_domains else "")
            + f"  (conf={p.confidence:.0%}, ambiguity={p.ambiguity:.0%})",
            f"  Action:     {p.action}",
            f"  Implicit:   {'; '.join(p.implicit[:2])}",
        ]
        if coda.neural_layers_used:
            lines.append(f"  Neural:     {', '.join(coda.neural_layers_used)}")
        lines.append(f"  Spec:       {p.spec}")

        if coda.early_exit:
            lines += [sep, f"EARLY EXIT — ambiguity {p.ambiguity:.0%}", sep]
            return "\n".join(lines)

        lines += [sep,
            f"RECURRENT CORE  T={coda.loops_run} | ACT={coda.final_confidence:.1%} | "
            f"quality(EMA)={coda.avg_quality:.2f} | tokens={coda.tokens_used} | "
            f"specialists={coda.specialists_run}"]

        for loop in h.loop_history:
            bt  = " ↩BT" if loop.backtracked else ""
            cf  = f" [{[f'{a}↔{b}' for a,b in loop.conflicts]}]" if loop.conflicts else ""
            nl  = ""
            if loop.neural_insights:
                gaps   = loop.neural_insights.get("knowledge_gaps", [])
                errors = loop.neural_insights.get("prediction_errors", [])
                if gaps or errors:
                    nl = f"\n      Neural: {'; '.join((gaps+errors)[:2])}"
            arb = f"\n      ORION: {loop.arbitration[:80]}..." if loop.arbitration else ""
            lines.append(
                f"  T={loop.loop:02d} [{loop.mode:11s}] conf={loop.cumulative:.3f} "
                f"q={loop.quality_score:.2f} agents={loop.active_agents}"
                + bt + cf + (" [HALT]" if loop.halted else "") + nl + arb
            )

        if coda.real_api and h.loop_history:
            last_orion = next(
                (c for c in reversed(h.loop_history[-1].contributions) if c.agent == "ORION"), None
            )
            if last_orion and "synthesis_failed" not in last_orion.flags:
                lines += [sep, "ORION SYNTHESIS (post-CHAOS revision)", last_orion.signal[:1200]]

        if coda.critique:
            c = coda.critique
            lines += [sep,
                f"CHAOS CRITIQUE  severity={c.severity} | principle={c.violated_principle} | "
                f"rounds={c.rounds_taken} | conf={c.confidence:.2f}",
                f"  Flaw: {c.flaw[:120]}" if c.flaw else "  Flaw: none"]

        lines += [sep, f"CODA  status={coda.status.upper()}",
            f"  Agents:      {', '.join(coda.agents_activated)}",
            f"  Validation:  {', '.join(coda.validation_passes)}",
            f"  Conflicts:   {coda.conflicts_resolved if coda.conflicts_resolved else 'none'}",
            f"  WER:         {coda.response_error_rate:.1%}",
            "  Digital Twin:"]
        for risk in coda.digital_twin_risks:
            lines.append(f"    {risk}")
        lines += [sep,
            f"— AILEX-MYTHOS v{VERSION} · [{mode_tag}] · 33 agents · "
            f"T={coda.loops_run} · {coda.specialists_run} specialists · "
            f"ACT={coda.final_confidence:.3f} · "
            f"CHAOS={coda.critique.severity if coda.critique else 'N/A'} · "
            f"WER≈{coda.response_error_rate:.1%}"]
        return "\n".join(lines)
