"""v6 — Pipeline v6.1: wires all neural layers + grounding + multi-round CHAOS"""
from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass, field
from typing import Optional, Any

from .config                import V6Config
from .recurrent_core        import RecurrentCoreV6, V6HiddenState
from .neural_layers         import NeuralLayerBundle
from .grounding             import build_grounding_context
from .constitutional_critic import run_critique_loop

try:
    import anthropic as _anthro
    _HAS_ANTHROPIC = True
except ImportError:
    _anthro = None  # type: ignore
    _HAS_ANTHROPIC = False

VERSION = "6.1.0"

# ── Minimal Prelude ───────────────────────────────────────────────────────────
import math
import re
from collections import defaultdict

_SIGNALS: dict[str, list[str]] = {
    "bug":           ["fix","bug","error","broken","crash","fail","not working","corrigir","erro","quebrado"],
    "feature":       ["add","implement","create","build","new feature","adicionar","implementar","criar"],
    "architecture":  ["redesign","refactor architecture","scalab","microservice","migrate","arquitectura"],
    "design":        ["design","UI","UX","layout","style","visual","responsive","aparência"],
    "deploy":        ["deploy","vercel","production","release","CI","CD","publicar","lançar"],
    "data":          ["database","schema","migration","SQL","model","prisma","postgres","banco de dados"],
    "strategy":      ["roadmap","priorit","plan","strategy","trade-off","estratégia","roteiro"],
    "performance":   ["slow","performance","optim","bundle","cache","lighthouse","lento","desempenho"],
    "security":      ["security","auth","XSS","CSRF","injection","CVE","token","segurança"],
    "testing":       ["test","spec","coverage","vitest","jest","e2e","teste","cobertura"],
    "refactor":      ["refactor","clean up","simplif","dead code","refatorar","limpar"],
    "documentation": ["document","readme","comment","JSDoc","guide","tutorial","documentar"],
    "mobile":        ["mobile","responsive","breakpoint","touch","iOS","Android","móvel"],
    "code":          ["implement","write","function","class","component","hook","escrever","função"],
}

_PT_MARKERS = {
    "de","do","da","em","para","que","nao","codigo","aplique","como",
    "cada","linha","analize","aplica","corrigir","criar","adicionar",
    "fazer","preciso","quero","precisa","esta","isso","aqui","novo",
}


@dataclass
class PreludeV6:
    raw:       str
    domain:    str
    secondary: list[str]
    action:    str
    ambiguity: float
    lang:      str


def _decode(request: str) -> PreludeV6:
    text  = request.lower()
    words = re.findall(r"\w+", text)
    n     = max(len(words), 1)
    scores: dict[str, float] = defaultdict(float)
    for dom, kws in _SIGNALS.items():
        idf = 1.0 / math.log(max(len(kws), 2))
        for kw in kws:
            if kw.lower() in text:
                scores[dom] += len(kw.split()) / n * idf

    _detected_lang = "pt" if len(_PT_MARKERS & set(words)) >= 2 else "en"

    if not scores:
        return PreludeV6(raw=request, domain="vague", secondary=[],
                         action="execute", ambiguity=1.0, lang=_detected_lang)

    total    = sum(scores.values())
    norm     = {d: s / total for d, s in scores.items()}
    ranked   = sorted(norm.items(), key=lambda x: x[1], reverse=True)
    top_d, top_s = ranked[0]
    entropy  = -sum(p * math.log(p) for p in norm.values() if p > 0)
    max_ent  = math.log(len(norm)) if len(norm) > 1 else 1
    ambiguity = entropy / (max_ent + 1e-9)
    secondary = [d for d, s in ranked[1:] if s >= top_s * 0.25][:2]

    for act, kws in [
        ("fix",     ["fix","repair","corrigir","correggere"]),
        ("create",  ["add","create","build","adicionar","criar"]),
        ("deploy",  ["deploy","publicar","release"]),
        ("analyze", ["analyze","audit","analize"]),
        ("improve", ["improve","melhorar","better"]),
    ]:
        if any(k in text for k in kws):
            action = act; break
    else:
        action = "execute"

    return PreludeV6(raw=request, domain=top_d, secondary=secondary,
                     action=action, ambiguity=ambiguity, lang=_detected_lang)


# ── Result dataclass ──────────────────────────────────────────────────────────

@dataclass
class V6Result:
    version:                      str
    request:                      str
    domain:                       str
    secondary:                    list[str]
    lang:                         str
    loops_run:                    int
    final_confidence:             float
    avg_quality:                  float
    agents_used:                  list[str]
    orion_final:                  str
    critique_severity:            str
    critique_flaw:                str
    critique_triggered_revision:  bool
    critique_rounds:              int
    final_synthesis:              str
    digital_twin_risks:           list[str]
    tokens_est:                   int
    real_api:                     bool
    elapsed_s:                    float
    # Neural layer annotations
    l9_seed:           str = ""
    l11_risk:          str = ""
    l14_intent:        str = ""
    l15_prediction_err: float = 0.0
    dmn_triggered:     bool  = False


# ── Pipeline ──────────────────────────────────────────────────────────────────

class AILEXv6Pipeline:
    def __init__(
        self,
        cfg:          Optional[V6Config] = None,
        api_key:      Optional[str]      = None,
        model:        str                = "claude-opus-4-7",
        demo:         bool               = False,
        project_root: Optional[str]      = None,
    ):
        self.cfg          = cfg or V6Config()
        self.model        = model
        self.project_root = project_root

        key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        if demo or not key or not _HAS_ANTHROPIC:
            self.client   = None
            self.real_api = False
        else:
            self.client   = _anthro.AsyncAnthropic(api_key=key)  # type: ignore
            self.real_api = True

        self.core    = RecurrentCoreV6(self.cfg, self.client, self.model)
        self.layers  = NeuralLayerBundle()

    def process(
        self,
        request:      str,
        force_loops:  Optional[int] = None,
        project_root: Optional[str] = None,
    ) -> V6Result:
        return asyncio.run(self.process_async(request, force_loops, project_root))

    async def process_async(
        self,
        request:      str,
        force_loops:  Optional[int] = None,
        project_root: Optional[str] = None,
    ) -> V6Result:
        t0      = time.time()
        prelude = _decode(request)
        root    = project_root or self.project_root

        # ── L9: Hippocampal seed ──────────────────────────────────────────────
        l9_seed = self.layers.l9_hippocampal.seed_context(request)
        if not force_loops:
            predicted_loops = self.layers.l9_hippocampal.predict_loops(
                request, prelude.domain
            )
        else:
            predicted_loops = force_loops

        # ── L14: Theory of Mind ───────────────────────────────────────────────
        l14_intent = self.layers.l14_tom.enrich_prompt(request)

        # ── L15: Predictive Coding — calibrate loop budget ────────────────────
        pred_result = self.layers.l15_predictive.calibrate(
            prelude.domain,
            self.cfg.min_loops,
        )
        if not force_loops and predicted_loops == 0:
            predicted_loops = pred_result.recommended_loops

        # ── L16: Insula — dynamic halt threshold ──────────────────────────────
        dynamic_threshold = self.layers.l16_insula.calibrate_threshold(
            prelude.ambiguity, prelude.domain
        )
        original_threshold         = self.cfg.act_threshold
        self.cfg.act_threshold     = dynamic_threshold

        # ── L11: Cerebellar forward simulation ───────────────────────────────
        fwd = self.layers.l11_cerebellar.simulate(request, root)

        # ── L15: Surface options if insula says we're too uncertain ───────────
        if self.layers.l16_insula.should_surface_options(
            prelude.ambiguity, prelude.domain, loops_run=0
        ):
            # Proceed but flag in output
            pass

        # ── Build grounding context ───────────────────────────────────────────
        grounding = build_grounding_context(request, root)

        # Enrich request context with neural layer outputs
        enriched_context_parts = []
        if l9_seed:       enriched_context_parts.append(l9_seed)
        if l14_intent:    enriched_context_parts.append(l14_intent)
        if fwd.prediction: enriched_context_parts.append(fwd.prediction)
        enriched_context = "\n".join(enriched_context_parts)

        # ── Recurrent Core ────────────────────────────────────────────────────
        h = await self.core.run(
            request=request,
            domain=prelude.domain,
            secondary=prelude.secondary,
            ambiguity=prelude.ambiguity,
            force_loops=predicted_loops if predicted_loops > 0 else force_loops,
            grounding=grounding,
            neural_context=enriched_context,
            layers=self.layers,
        )

        # Restore original threshold
        self.cfg.act_threshold = original_threshold

        # ── L13: Dopamine — update routing weights ────────────────────────────
        all_agents: list[str] = []
        for loop in h.loops:
            for a in loop.agents:
                if a not in all_agents:
                    all_agents.append(a)
        self.layers.l13_dopamine.update(prelude.domain, all_agents, h.confidence)

        # ── Multi-round CHAOS (3 rounds) ──────────────────────────────────────
        orion_final = h.loops[-1].orion_output if h.loops else "(no loops)"
        chaos_rounds = 0
        if self.cfg.enable_critic and h.loops:
            final_synthesis, critique = await run_critique_loop(
                synthesis=orion_final,
                request=request,
                domain=prelude.domain,
                client=self.client,
                model=self.model,
                budget=self.cfg.critic_budget,
                timeout_s=self.cfg.loop_timeout_s,
                max_rounds=3,
            )
            h.critique   = critique
            chaos_rounds = 3 if critique.triggered_revision else 1
        else:
            final_synthesis = orion_final
            chaos_rounds    = 0

        if h.critique and h.critique.triggered_revision and h.critique.revised_synthesis:
            final_synthesis = h.critique.revised_synthesis

        risks = self._risks(prelude.domain, h, fwd)
        tokens_est = len(h.loops) * len(all_agents) * 2 * 800

        return V6Result(
            version=VERSION,
            request=request,
            domain=prelude.domain,
            secondary=prelude.secondary,
            lang=prelude.lang,
            loops_run=h.loop_depth,
            final_confidence=round(h.confidence, 4),
            avg_quality=round(h.avg_quality, 4),
            agents_used=all_agents,
            orion_final=orion_final,
            critique_severity=h.critique.severity if h.critique else "N/A",
            critique_flaw=h.critique.flaw if h.critique else "N/A",
            critique_triggered_revision=bool(h.critique and h.critique.triggered_revision),
            critique_rounds=chaos_rounds,
            final_synthesis=final_synthesis,
            digital_twin_risks=risks,
            tokens_est=tokens_est,
            real_api=self.real_api,
            elapsed_s=round(time.time() - t0, 2),
            l9_seed=l9_seed[:100] if l9_seed else "",
            l11_risk=fwd.risk_level,
            l14_intent=l14_intent[:100] if l14_intent else "",
            l15_prediction_err=pred_result.prediction_error,
            dmn_triggered=h.dmn_triggered if hasattr(h, "dmn_triggered") else False,
        )

    def _risks(self, domain: str, h: V6HiddenState, fwd=None) -> list[str]:
        risk_map = {
            "deploy":       ["rollback path undefined", "zero-downtime not guaranteed"],
            "security":     ["unreviewed attack surface", "token exposure possible"],
            "architecture": ["breaking API change", "migration path unclear"],
            "data":         ["irreversible migration", "data loss on rollback"],
            "feature":      ["scope creep likely", "mobile breakpoint untested"],
            "bug":          ["regression in adjacent component"],
            "performance":  ["bundle size delta unmeasured", "cache invalidation needed"],
        }
        risks = list(risk_map.get(domain, []))
        if fwd and fwd.cascade_risk:
            risks.append(f"L11-cascade: {', '.join(fwd.affected_files[:3])} all affected")
        if h.avg_quality < 0.65:
            risks.append(f"low avg quality ({h.avg_quality:.2f})")
        if h.loop_depth >= 8:
            risks.append(f"deep reasoning T={h.loop_depth} — high complexity")
        if h.critique and h.critique.severity in ("CRITICAL", "MAJOR"):
            risks.append(f"CHAOS [{h.critique.severity}]: {h.critique.flaw[:80]}")
        if not risks:
            risks.append("no critical risks detected")
        return risks

    def report(self, r: V6Result, fmt: str = "full") -> str:
        mode = "🔥 REAL API" if r.real_api else "⚙ DEMO"
        sep  = "─" * 74

        if fmt == "json":
            import dataclasses
            return json.dumps(dataclasses.asdict(r), indent=2, default=str)

        if fmt == "concise":
            rev = f" ↩x{r.critique_rounds}" if r.critique_triggered_revision else ""
            dmn = " [DMN]" if r.dmn_triggered else ""
            return (
                f"⚡ AILEX v{r.version} [{mode}] | {r.domain} T={r.loops_run} "
                f"ACT={r.final_confidence:.1%} quality={r.avg_quality:.2f} "
                f"chaos={r.critique_severity}{rev}{dmn} "
                f"l11={r.l11_risk} ~{r.tokens_est}tok {r.elapsed_s}s"
            )

        lines = [
            f"⚡🧠 AILEX-MYTHOS v{r.version}  [{mode}]  {r.elapsed_s}s",
            sep,
            f"PRELUDE  [{r.lang.upper()}]  domain={r.domain}"
            + (f" + {r.secondary}" if r.secondary else ""),
            f"  Request: {r.request!r}",
        ]

        if r.l9_seed:
            lines.append(f"  L9  ◆ {r.l9_seed}")
        if r.l14_intent:
            lines.append(f"  L14 ◆ {r.l14_intent}")
        if r.l15_prediction_err > 0:
            lines.append(f"  L15 ◆ prediction_error={r.l15_prediction_err:.2f} (surprise level)")
        if r.l11_risk != "low":
            lines.append(f"  L11 ◆ forward simulation risk={r.l11_risk.upper()}")
        if r.dmn_triggered:
            lines.append(f"  L12 ◆ DMN incubation triggered — alternative routing used")

        lines += [
            sep,
            f"RECURRENT CORE v6.1  T={r.loops_run} | ACT={r.final_confidence:.1%} "
            f"| quality={r.avg_quality:.2f}",
            f"  Agents:  {', '.join(r.agents_used)}",
            f"  Depth:   each lead + 2 specialists (parallel teams)",
            sep,
        ]

        if r.real_api:
            lines += ["ORION FINAL SYNTHESIS", r.orion_final[:800], sep]

        chaos_rounds_str = f" ({r.critique_rounds} rounds)" if r.critique_rounds > 1 else ""
        chaos_flag = (
            f"⚠ CHAOS [{r.critique_severity}]{chaos_rounds_str}: {r.critique_flaw[:120]}"
            if r.critique_severity not in ("NONE", "N/A")
            else f"✓ CHAOS: no critical flaw"
        )
        lines += ["CONSTITUTIONAL CRITIC", f"  {chaos_flag}"]

        if r.critique_triggered_revision:
            lines += [f"  ↩ REVISED SYNTHESIS ({r.critique_rounds} rounds)", r.final_synthesis[:600]]

        lines += [sep, "DIGITAL TWIN + NEURAL RISKS"]
        for risk in r.digital_twin_risks:
            lines.append(f"  ⚠ {risk}")

        lines += [
            sep,
            f"— AILEX v{r.version} · [{mode}] · T={r.loops_run} · "
            f"{len(r.agents_used)}×3 agents · ACT={r.final_confidence:.3f} · "
            f"chaos×{r.critique_rounds} · ~{r.tokens_est}tok · {r.elapsed_s}s",
        ]
        return "\n".join(lines)
