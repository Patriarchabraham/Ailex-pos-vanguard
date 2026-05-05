"""v4 — Full AILEX-MYTHOS Pipeline"""
from __future__ import annotations
import json
import time
from typing import Optional

from .config        import MythosCognitiveConfig, VERSION, OutputFmt
from .types         import BeamState, CodaOutput, PipelineResult
from .prelude       import Prelude, PreludeOutput
from .recurrent_core import RecurrentCore
from .coda          import Coda
from .memory        import EpisodicMemory, EpisodicRecord, causal_hints
from .world_model   import ProjectScanner, WorldModelState


class AILEXMythosPipeline:
    """
    AILEX-MYTHOS v4 — Complete Cognitive AI Framework.

    Three-stage pipeline:
      PRELUDE  (auto NLP) → RECURRENT CORE (beam search × ACT) → CODA (re-entrant)

    Features vs v3:
      ✦ Real LLM reasoning via Anthropic API
      ✦ Beam search (K=3) over reasoning trajectories
      ✦ Working memory (7±2 capacity, attention-based)
      ✦ Debate engine (conflicting agents argue, ORION resolves)
      ✦ Meta-cognition (circular, drift, inconsistency detection)
      ✦ Global Workspace (Baars 1988)
      ✦ Episodic memory with similarity recall
      ✦ World model (project file scanner)
      ✦ Hierarchical abstraction levels per loop
      ✦ Re-entrant verification (Coda → Core → Coda)
      ✦ Compute-optimal budget allocation
      ✦ Causal reasoning patterns injected into context
    """

    def __init__(
        self,
        cfg:         Optional[MythosCognitiveConfig] = None,
        project_root: str = ".",
        scan_world:   bool = True,
    ):
        self.cfg     = cfg or MythosCognitiveConfig()
        self.prelude = Prelude()
        self.core    = RecurrentCore(self.cfg)
        self.coda    = Coda()
        self.memory  = EpisodicMemory()
        self.world   = WorldModelState()
        if scan_world:
            try:
                scanner   = ProjectScanner()
                self.world = scanner.scan(project_root)
            except Exception:
                pass
        # Calibrate domain curves from history
        self.memory.calibrate_curves(self.cfg.domain_curves)

    def process(
        self,
        request:         str,
        force_loops:     Optional[int] = None,
        override_domain: Optional[str] = None,
        output_format:   OutputFmt     = "full",
    ) -> PipelineResult:
        t0 = time.time()

        # ── PRELUDE ──────────────────────────────────────────────────────────
        p = self.prelude.decode(request, world_context=self.world.to_context_str())
        domain = override_domain or p.domain

        # ── Compute budget ────────────────────────────────────────────────────
        self.cfg.min_loops = self.memory.suggest_min_loops(domain)

        # ── Episodic recall ────────────────────────────────────────────────────
        episodic_ctx = self.memory.recall_context_str(request, domain)

        # ── Causal hints ──────────────────────────────────────────────────────
        hints = p.causal_hints

        # ── World model context ───────────────────────────────────────────────
        world_ctx = self.world.to_context_str()
        rel_files  = self.world.relevant_files(domain)
        if rel_files:
            world_ctx += f" | Relevant: {', '.join(rel_files[:3])}"

        # ── RECURRENT CORE (beam search) ──────────────────────────────────────
        context_e = p.to_embedding()
        beams = self.core.forward(
            request=request,
            domain=domain,
            secondary=p.secondary_domains,
            context_embedding=context_e,
            prelude_ambiguity=p.ambiguity,
            episodic_ctx=episodic_ctx,
            causal_hints_list=hints,
            world_ctx=world_ctx,
            force_loops=force_loops,
        )

        # ── CODA (with re-entrant verification) ───────────────────────────────
        reentry = 0
        coda_out, needs_reentry = self.coda.synthesize(beams, p, self.cfg, reentry)

        while needs_reentry and reentry < self.cfg.max_reentry_cycles:
            reentry += 1
            # Re-enter core with failure signal injected
            reentry_request = (
                f"{request} [REENTRY {reentry}: fix failed validation: "
                f"{[k for k,v in coda_out.validation_results.items() if not v]}]"
            )
            extra_beams = self.core.forward(
                request=reentry_request,
                domain=domain,
                secondary=p.secondary_domains,
                context_embedding=context_e,
                prelude_ambiguity=p.ambiguity * 0.5,  # reduced ambiguity on reentry
                episodic_ctx=episodic_ctx,
                causal_hints_list=hints,
                world_ctx=world_ctx,
                force_loops=min(4, self.cfg.max_loop_iters // 2),
            )
            beams = extra_beams
            coda_out, needs_reentry = self.coda.synthesize(beams, p, self.cfg, reentry)

        # ── Store in episodic memory ──────────────────────────────────────────
        best_beam = max((b for b in beams if b.active), key=lambda b: b.score, default=beams[0])
        insights  = best_beam.h.recent_insights[:5]
        ws_summary = best_beam.h.workspace.current_best_understanding[:200]

        self.memory.store(EpisodicRecord(
            request=request, domain=domain,
            secondary_domains=p.secondary_domains,
            loops_run=coda_out.loops_run,
            confidence=coda_out.final_confidence,
            quality=coda_out.avg_quality,
            key_insights=insights,
            workspace_summary=ws_summary,
        ))
        self.memory.calibrate_curves(self.cfg.domain_curves)

        return PipelineResult(
            prelude=p,
            beam_winner=best_beam,
            coda=coda_out,
            all_beams=beams,
            total_time_s=round(time.time() - t0, 2),
        )

    def report(self, result: PipelineResult, fmt: OutputFmt = "full") -> str:
        p    = result.prelude
        coda = result.coda
        h    = result.beam_winner.h
        sep  = "─" * 72

        if fmt == "json":
            import dataclasses
            return json.dumps({
                "version": VERSION,
                "prelude": dataclasses.asdict(p),
                "coda":    dataclasses.asdict(coda),
                "time_s":  result.total_time_s,
            }, indent=2, default=str)

        if fmt == "concise":
            return (
                f"⚡🧠 AILEX-MYTHOS v{VERSION} | {coda.domain}"
                + (f"+{coda.secondary_domains}" if coda.secondary_domains else "")
                + f" | T={coda.loops_run}"
                + (f"×{coda.reentry_cycles+1}" if coda.reentry_cycles else "")
                + f" | ACT={coda.final_confidence:.1%} | q={coda.avg_quality:.2f}"
                + f" | WER≈{coda.response_error_rate:.1%} | {coda.tokens_used}tok"
                + f" | {result.total_time_s}s"
            )

        if fmt == "trace_only":
            lines = [f"TRACE [{coda.domain}] beams={len(result.all_beams)}"]
            for loop in h.loop_history:
                bt  = " ↩BT"       if loop.backtracked else ""
                dbg = f" ⚖DEBATE"   if loop.debate     else ""
                mc  = f" 🧠{loop.meta.recommendation.upper()}" if loop.meta else ""
                lines.append(
                    f"  T={loop.loop:02d} [{loop.abstraction:14s}|{loop.phase:11s}]"
                    f" conf={loop.cumulative:.3f} q={loop.quality_score:.2f}"
                    f" agents={loop.active_agents}" + bt + dbg + mc
                    + (" [HALT]" if loop.halted else "")
                )
            return "\n".join(lines)

        if fmt == "debate_only":
            if not coda.debate_summaries:
                return "No debates occurred in this pipeline run."
            lines = [f"DEBATES [{coda.domain}]"]
            for d in coda.debate_summaries:
                lines.append(f"  ⚖ {d}")
            return "\n".join(lines)

        # Full format
        lines = [
            f"⚡🧠 AILEX-MYTHOS v{VERSION}  [{result.total_time_s}s]",
            sep,
            f"PRELUDE (L1–L4)  [{p.detected_lang.upper()}]",
            f"  Input:    {p.raw_input!r}",
            f"  Domain:   {p.domain}"
            + (f" + {p.secondary_domains}" if p.secondary_domains else "")
            + f"  conf={p.confidence:.0%} ambiguity={p.ambiguity:.0%}",
            f"  Action:   {p.action}  →  {p.target[:60]}",
            f"  Implicit: {'; '.join(p.implicit[:2])}",
            f"  Causal:   {', '.join(p.causal_hints) if p.causal_hints else 'none'}",
            f"  Spec:     {p.spec[:100]}",
        ]

        if self.world.project_root:
            lines.append(f"  Project:  {self.world.to_context_str()[:80]}")

        if coda.early_exit:
            lines += [sep, f"⚠ EARLY EXIT — ambiguity {p.ambiguity:.0%} ≥ threshold",
                      "  Request too vague. Clarification needed.", sep]
            return "\n".join(lines)

        beam_info = f"beams={len(result.all_beams)} (winner=#{result.beam_winner.beam_id} score={result.beam_winner.score:.2f})"
        lines += [
            sep,
            f"RECURRENT CORE  {beam_info}",
            f"  T={coda.loops_run}"
            + (f" + {coda.reentry_cycles}×reentry" if coda.reentry_cycles else "")
            + f" | ACT={coda.final_confidence:.1%}"
            + f" | EMA quality={coda.avg_quality:.2f}"
            + f" | tokens={coda.tokens_used}",
        ]

        for loop in h.loop_history:
            bt   = " ↩BT"    if loop.backtracked else ""
            cf   = f" ⚡{[f'{a}↔{b}' for a,b in loop.conflicts]}" if loop.conflicts else ""
            mc   = f" 🧠{loop.meta.recommendation}" if loop.meta else ""
            dbate = ""
            if loop.debate:
                dbate = f"\n      ⚖ {loop.debate.agent_a}↔{loop.debate.agent_b}: {loop.debate.resolution[:70]}"
            lines.append(
                f"  T={loop.loop:02d} [{loop.abstraction:14s}] [{loop.phase:11s}]"
                f" conf={loop.cumulative:.3f} q={loop.quality_score:.2f}"
                f" {loop.active_agents}" + bt + cf + mc
                + (" [HALT]" if loop.halted else "")
                + dbate
            )

        lines += [
            sep,
            f"GLOBAL WORKSPACE (final)",
            f"  {h.workspace.to_context_str()[:120]}",
            sep,
            f"CODA (L5–L8)  status={coda.status.upper()}"
            + (f" [REENTRY×{coda.reentry_cycles}]" if coda.reentry_cycles else ""),
            f"  Agents:     {', '.join(coda.agents_activated)}",
            f"  Validation: "
            + " ".join(f"{k}={'✓' if v else '✗'}" for k, v in coda.validation_results.items()),
            f"  WER:        {coda.response_error_rate:.1%}",
        ]

        if coda.debate_summaries:
            lines.append("  Debates:")
            for d in coda.debate_summaries[:2]:
                lines.append(f"    ⚖ {d[:80]}")

        if coda.meta_summary:
            lines.append(f"  Meta:       {coda.meta_summary[:80]}")

        if coda.consistency_flags:
            for flag in coda.consistency_flags:
                lines.append(f"  ⚠ CONSISTENCY: {flag}")

        lines.append("  Digital Twin:")
        for risk in coda.digital_twin_risks[:4]:
            lines.append(f"    ⚠ {risk}")

        lines += [
            sep,
            f"— AILEX-MYTHOS v{VERSION} · beams={len(result.all_beams)}"
            f" · T={coda.loops_run} · {len(coda.agents_activated)} agents"
            f" · ACT={coda.final_confidence:.3f} · WER≈{coda.response_error_rate:.1%}"
            f" · {coda.tokens_used}tok · {result.total_time_s}s",
        ]
        return "\n".join(lines)

    def memory_summary(self) -> str:
        return self.memory.summary()
