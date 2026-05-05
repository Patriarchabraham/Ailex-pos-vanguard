"""v5 — Full pipeline: streaming, multi-turn, A/B comparison, cost, feedback"""
from __future__ import annotations
import asyncio
import dataclasses
import json
import time
from typing import AsyncGenerator, Optional

from .config            import MythosCognitiveConfig, VERSION, OutputFmt
from .types             import (BeamState, CodaOutput, PipelineResult,
                                 StreamEvent, ConversationTurn, CostTracker)
from .components        import (Prelude, PreludeOutput, EpisodicMemory,
                                 EpisodicRecord, WorldModelState, scan_world, Coda)
from .recurrent_core    import RecurrentCore
from .tools             import ToolExecutor
from .execution_planner import build_execution_plan, build_structured_output


class AILEXMythosPipeline:
    """
    AILEX-MYTHOS v5 — Complete Cognitive AI Framework

    New in v5 vs v4:
      ✦ Beam diversity (primary/secondary/adversarial strategies — FIX-1)
      ✦ Contextual debate fallbacks (FIX-2)
      ✦ Proper re-entry condition (FIX-4)
      ✦ Execution plan generation (FIX-5)
      ✦ Prompt caching (FIX-6)
      ✦ Improved episodic similarity (FIX-7)
      ✦ Bayesian confidence combination (FIX-8)
      ✦ Insight quality scoring (FIX-9)
      ✦ World model reads file contents (FIX-10)
      ✦ Streaming output (FIX-11)
      ✦ Multi-turn conversation (FIX-12)
      ✦ Feedback loop from execution (FIX-13)
      ✦ Tool use: file read, search, command exec (FIX-14)
      ✦ Cost tracking USD (FIX-15)
      ✦ Working memory attention considers current loop (FIX-16)
      ✦ A/B comparison between pipeline versions (FIX-17)
      ✦ Structured output schema for executor (FIX-18)
      ✦ Meta-cognition updates domain curves in real time (FIX-19)
      ✦ Reasoning trace versioning and diff (FIX-20)
    """

    def __init__(
        self,
        cfg:          Optional[MythosCognitiveConfig] = None,
        project_root: str  = ".",
        scan_project: bool = True,
    ):
        self.cfg     = cfg or MythosCognitiveConfig()
        self.prelude = Prelude()
        self.memory  = EpisodicMemory()
        self.world   = WorldModelState()
        self.tools   = ToolExecutor(
            project_root=project_root,
            max_lines=self.cfg.max_file_read_lines,
            allow_commands=self.cfg.allow_command_exec,
        )
        self.core    = RecurrentCore(self.cfg, self.tools)
        self.coda    = Coda()
        self.cost    = CostTracker()

        # FIX-12: multi-turn conversation history
        self.conversation: list[ConversationTurn] = []

        if scan_project:
            try:   self.world = scan_world(project_root)
            except Exception: pass

        # Calibrate domain curves from history
        self.memory.calibrate(self.cfg.domain_curves)

    # ── Synchronous process ────────────────────────────────────────────────

    def process(
        self,
        request:         str,
        force_loops:     Optional[int] = None,
        override_domain: Optional[str] = None,
        generate_plan:   bool = True,
    ) -> PipelineResult:
        t0 = time.time()

        # FIX-12: inject conversation context into prelude
        conv_ctx = self._conversation_context()
        p = self.prelude.decode(request, world_ctx=self.world.to_ctx(), conv_ctx=conv_ctx)
        domain  = override_domain or p.domain
        self.cfg.min_loops = self.memory.suggest_min_loops(domain)
        self.memory.calibrate(self.cfg.domain_curves)

        episodic_ctx = self.memory.recall_ctx(request, domain)
        world_ctx    = self.world.to_ctx()
        rel_files    = self.world.relevant(domain, request)
        if rel_files:
            world_ctx += f" | Relevant:{','.join(rel_files[:2])}"

        context_e = p.to_embedding()
        beams = self.core.forward(
            request, domain, p.secondary_domains, context_e, p.ambiguity,
            episodic_ctx, p.causal_hints, world_ctx, force_loops,
        )

        # FIX-14: read relevant files for execution plan
        relevant_files_content = []
        if generate_plan and self.cfg.allow_file_read:
            relevant_files_content = self.tools.read_relevant_files(domain, request)

        # Build execution plan  (FIX-5)
        best_beam = max((b for b in beams if b.active), key=lambda b:b.score, default=beams[0])
        plan = None
        if generate_plan and best_beam.h.loop_depth > 0:
            plan = asyncio.run(build_execution_plan(
                best_beam.h, request, domain, self.cfg, relevant_files_content))
            best_beam.h.workspace.current_best = (
                plan.steps[0].description if plan.steps else best_beam.h.workspace.current_best
            )

        # Re-entrant verification (FIX-4: proper condition)
        reentry = 0
        coda, needs = self.coda.synthesize(beams, p, self.cfg, reentry, plan)
        while needs and reentry < self.cfg.max_reentry:
            reentry += 1
            extra = self.core.forward(
                f"{request} [REENTRY {reentry}: address {[k for k,v in coda.validation_results.items() if not v]}]",
                domain, p.secondary_domains, context_e, p.ambiguity*0.5,
                episodic_ctx, p.causal_hints, world_ctx,
                min(4, self.cfg.max_loop_iters//2),
            )
            beams = extra
            coda, needs = self.coda.synthesize(beams, p, self.cfg, reentry, plan)

        # Cost summary  (FIX-15)
        coda.cost_summary = self.cost.summary(self.cfg.agent_model)
        coda.tokens_used  = best_beam.h.token_budget_used

        # FIX-18: structured output
        if plan and coda.structured is None:
            coda.structured = asyncio.run(build_structured_output(
                best_beam.h, request, domain, plan, self.cfg))

        # Store episodic memory
        self.memory.store(EpisodicRecord(
            request=request, domain=domain,
            secondary_domains=p.secondary_domains,
            loops_run=coda.loops_run, confidence=coda.final_confidence,
            quality=coda.avg_quality,
            key_insights=best_beam.h.recent_insights[:5],
            workspace_summary=best_beam.h.workspace.current_best[:200],
        ))

        # FIX-12: add to conversation
        self.conversation.append(ConversationTurn("user", request, domain))
        self.conversation.append(ConversationTurn("assistant", coda.workspace_final, domain))

        result = PipelineResult(
            prelude=p, beam_winner=best_beam, coda=coda,
            all_beams=beams, total_time_s=round(time.time()-t0, 2),
        )
        return result

    # ── Streaming process (FIX-11) ─────────────────────────────────────────

    async def process_stream(
        self, request: str, force_loops: Optional[int] = None,
    ) -> AsyncGenerator[StreamEvent, None]:
        conv_ctx = self._conversation_context()
        p = self.prelude.decode(request, conv_ctx=conv_ctx)
        domain = p.domain
        context_e = p.to_embedding()

        yield StreamEvent(type="prelude", data=dataclasses.asdict(p))

        async for event in self.core.forward_stream(
            request, domain, p.secondary_domains, context_e,
            p.ambiguity, self.memory.recall_ctx(request, domain),
            p.causal_hints, self.world.to_ctx(), force_loops,
        ):
            if event.type == "beams_complete":
                beams: list[BeamState] = event.data
                best  = max((b for b in beams if b.active), key=lambda b:b.score, default=beams[0])
                plan  = await build_execution_plan(best.h, request, domain, self.cfg)
                coda, _ = self.coda.synthesize(beams, p, self.cfg, 0, plan)
                yield StreamEvent(type="coda", data=dataclasses.asdict(coda))
                if plan:
                    yield StreamEvent(type="plan", data=plan.as_json())
                yield StreamEvent(type="done", data=None)
            else:
                yield event

    # ── Feedback (FIX-13) ─────────────────────────────────────────────────

    def record_feedback(self, request: str, outcome: str, quality_delta: float = 0.0) -> None:
        """Record whether execution of the plan succeeded."""
        self.memory.record_feedback(request, outcome)
        # Update domain curve based on outcome
        p = self.prelude.decode(request)
        if "success" in outcome.lower() and quality_delta > 0:
            self.cfg.nudge_curve(p.domain, -0.5)  # succeeded, can halt sooner
        elif "fail" in outcome.lower():
            self.cfg.nudge_curve(p.domain, +1.0)  # failed, need more loops

    # ── A/B Comparison (FIX-17) ───────────────────────────────────────────

    def compare(self, request: str, other_cfg: MythosCognitiveConfig) -> dict:
        """Run same request with current config vs other_cfg, return comparison."""
        r_a = self.process(request, generate_plan=False)
        other = AILEXMythosPipeline(cfg=other_cfg, scan_project=False)
        r_b   = other.process(request, generate_plan=False)
        return {
            "request":    request,
            "config_a":   {"max_loops": self.cfg.max_loop_iters, "beams": self.cfg.beam_width},
            "config_b":   {"max_loops": other_cfg.max_loop_iters, "beams": other_cfg.beam_width},
            "result_a":   {"T": r_a.coda.loops_run, "conf": r_a.coda.final_confidence,
                           "quality": r_a.coda.avg_quality, "time": r_a.total_time_s},
            "result_b":   {"T": r_b.coda.loops_run, "conf": r_b.coda.final_confidence,
                           "quality": r_b.coda.avg_quality, "time": r_b.total_time_s},
            "winner":     "A" if r_a.coda.avg_quality >= r_b.coda.avg_quality else "B",
        }

    # ── Multi-turn helpers (FIX-12) ───────────────────────────────────────

    def _conversation_context(self) -> str:
        if not self.conversation: return ""
        recent = self.conversation[-4:]  # last 2 turns
        parts  = [f"{t.role.upper()}:{t.content[:60]}" for t in recent]
        return " | ".join(parts)

    def clear_conversation(self) -> None:
        self.conversation.clear()

    # ── Trace diff (FIX-20) ───────────────────────────────────────────────

    def trace_diff(self, result: PipelineResult, loop_a: int, loop_b: int) -> str:
        return result.beam_winner.h.workspace.diff(loop_a, loop_b)

    # ── Report ────────────────────────────────────────────────────────────

    def report(self, r: PipelineResult, fmt: OutputFmt = "full") -> str:
        p, coda, h = r.prelude, r.coda, r.beam_winner.h
        sep = "─" * 72

        if fmt == "json":
            return json.dumps({"version":VERSION,"prelude":dataclasses.asdict(p),
                               "coda":dataclasses.asdict(coda),"time":r.total_time_s},
                              indent=2, default=str)

        if fmt == "concise":
            beams_str = f"beams={len(r.all_beams)}[{'/'.join(b.strategy[0] for b in r.all_beams)}]"
            return (f"⚡🧠 AILEX-MYTHOS v{VERSION} | {coda.domain}"
                    + (f"+{coda.secondary_domains}" if coda.secondary_domains else "")
                    + f" | {beams_str} T={coda.loops_run}"
                    + (f"×{coda.reentry_cycles+1}R" if coda.reentry_cycles else "")
                    + f" ACT={coda.final_confidence:.1%} q={coda.avg_quality:.2f}"
                    + f" WER≈{coda.response_error_rate:.1%}"
                    + (f" ${self.cost.cost_usd(self.cfg.agent_model):.4f}" if self.cost.calls else "")
                    + f" {r.total_time_s}s")

        if fmt == "plan_only":
            if coda.structured and coda.structured.execution_plan:
                return str(coda.structured.execution_plan)
            return "(no plan generated — set generate_plan=True)"

        if fmt == "trace_only":
            lines = [f"TRACE [{coda.domain}] beams={len(r.all_beams)}"]
            for loop in h.loop_history:
                bt  = " ↩BT"    if loop.backtracked    else ""
                db  = " ⚖DEBATE" if loop.debate         else ""
                mc  = f" 🧠{loop.meta.recommendation}" if loop.meta else ""
                lines.append(
                    f"  T={loop.loop:02d}[{loop.abstraction:14s}|{loop.phase:11s}|{loop.beam_strategy}]"
                    f" conf={loop.cumulative:.3f} q={loop.quality_score:.2f} {loop.active_agents}"
                    + bt+db+mc + (" [HALT]" if loop.halted else ""))
            return "\n".join(lines)

        # Full format
        beam_info = (f"beams={len(r.all_beams)} "
                     f"strategies=[{'/'.join(b.strategy for b in r.all_beams)}] "
                     f"winner=#{r.beam_winner.beam_id}({r.beam_winner.strategy}) score={r.beam_winner.score:.2f}")
        lines = [
            f"⚡🧠 AILEX-MYTHOS v{VERSION}  [{r.total_time_s}s]",
            sep,
            f"PRELUDE  [{p.detected_lang.upper()}]",
            f"  Input:    {p.raw_input!r}",
            f"  Domain:   {p.domain}" + (f" + {p.secondary_domains}" if p.secondary_domains else "")
            + f"  conf={p.confidence:.0%} ambiguity={p.ambiguity:.0%}",
            f"  Action:   {p.action}  →  {p.target[:60]}",
            f"  Implicit: {'; '.join(p.implicit[:2])}",
            f"  Causal:   {', '.join(p.causal_hints) if p.causal_hints else 'none'}",
            f"  Project:  {self.world.to_ctx()[:80]}",
        ]
        if p.conversation_context:
            lines.append(f"  Context:  {p.conversation_context[:80]}")

        if coda.early_exit:
            lines += [sep, f"⚠ EARLY EXIT — ambiguity {p.ambiguity:.0%}", sep]
            return "\n".join(lines)

        lines += [sep, f"RECURRENT CORE  {beam_info}",
                  f"  T={coda.loops_run}"+(f"+{coda.reentry_cycles}R" if coda.reentry_cycles else "")
                  + f" ACT={coda.final_confidence:.1%} q(EMA)={coda.avg_quality:.2f}"
                  + f" tok={coda.tokens_used}" + (f" ${self.cost.cost_usd(self.cfg.agent_model):.4f}" if self.cost.calls else "")]

        for loop in h.loop_history:
            bt = " ↩BT" if loop.backtracked else ""
            cf = f" ⚡{[f'{a}↔{b}' for a,b in loop.conflicts]}" if loop.conflicts else ""
            mc = f" 🧠{loop.meta.recommendation}(Δ{loop.meta.curve_nudge:+.1f})" if loop.meta else ""
            db = ""
            if loop.debate:
                db = f"\n      ⚖ {loop.debate.agent_a}↔{loop.debate.agent_b}: {loop.debate.resolution[:70]}"
            lines.append(
                f"  T={loop.loop:02d}[{loop.abstraction:14s}][{loop.phase:11s}][{loop.beam_strategy}]"
                f" conf={loop.cumulative:.3f} q={loop.quality_score:.2f} {loop.active_agents}"
                + bt+cf+mc+(" [HALT]" if loop.halted else "")+db)

        # FIX-20: workspace trace
        if len(h.workspace.trace) >= 2:
            first, last = h.workspace.trace[0], h.workspace.trace[-1]
            lines += [sep, "WORKSPACE TRACE (diff first→last)",
                      f"  T={first['loop']}: {first['new_understanding'][:70]}",
                      f"  T={last['loop']}: {last['new_understanding'][:70]}"]

        lines += [sep,
                  f"CODA  status={coda.status.upper()}"+(f" [REENTRY×{coda.reentry_cycles}]" if coda.reentry_cycles else ""),
                  f"  Agents:  {', '.join(coda.agents_activated)}",
                  "  Valid:   " + " ".join(f"{k}={'✓' if v else '✗'}" for k,v in coda.validation_results.items()),
                  f"  WER:     {coda.response_error_rate:.1%}"]
        if coda.debate_summaries:
            lines.append("  Debates:")
            for d in coda.debate_summaries[:2]: lines.append(f"    ⚖ {d[:80]}")
        if coda.meta_summary: lines.append(f"  Meta:    {coda.meta_summary[:80]}")
        if coda.consistency_flags:
            for f_ in coda.consistency_flags: lines.append(f"  ⚠ CONSISTENCY: {f_}")
        lines.append("  Risks:")
        for rk in coda.digital_twin_risks[:4]: lines.append(f"    ⚠ {rk}")

        # FIX-5: execution plan
        if coda.structured and coda.structured.execution_plan:
            plan = coda.structured.execution_plan
            lines += [sep, f"EXECUTION PLAN ({len(plan.steps)} steps, est. {plan.estimated_total})"]
            for s in plan.steps[:6]:
                dep = f" [after {s.depends_on}]" if s.depends_on else ""
                lines.append(f"  {s.step:02d}.[{s.action.upper():12s}] {s.target[:35]}: {s.description[:50]}{dep}")
            lines.append(f"  ROLLBACK: {plan.rollback_plan[:70]}")
            lines.append(f"  SUCCESS:  {' / '.join(plan.success_criteria[:2])}")

        lines += [sep,
                  f"— AILEX-MYTHOS v{VERSION} · {beam_info.split()[0]}"
                  f" · T={coda.loops_run} · {len(coda.agents_activated)}agents"
                  f" · ACT={coda.final_confidence:.3f} · WER≈{coda.response_error_rate:.1%}"
                  + (f" · ${self.cost.cost_usd(self.cfg.agent_model):.4f}" if self.cost.calls else "")
                  + f" · {r.total_time_s}s"]
        return "\n".join(lines)

    def memory_summary(self) -> str:
        return self.memory.summary()
