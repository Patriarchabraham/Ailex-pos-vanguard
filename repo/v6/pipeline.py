"""v6 — Pipeline: wires Prelude → RecurrentCoreV6 → Report"""
from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass, field
from typing import Optional, Any

from .config             import V6Config
from .recurrent_core     import RecurrentCoreV6, V6HiddenState

try:
    import anthropic as _anthro
    _HAS_ANTHROPIC = True
except ImportError:
    _anthro = None  # type: ignore
    _HAS_ANTHROPIC = False

VERSION = "6.0.0"

# ── Minimal Prelude (reuse v5 NLP, inline for zero external deps) ─────────────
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


@dataclass
class PreludeV6:
    raw:       str
    domain:    str
    secondary: list[str]
    action:    str
    ambiguity: float
    lang:      str


def _decode(request: str) -> PreludeV6:
    text   = request.lower()
    words  = re.findall(r"\w+", text)
    n      = max(len(words), 1)
    scores: dict[str, float] = defaultdict(float)
    for dom, kws in _SIGNALS.items():
        idf = 1.0 / math.log(max(len(kws), 2))
        for kw in kws:
            if kw.lower() in text:
                scores[dom] += len(kw.split()) / n * idf

    # Detect language first (needed for early vague return too)
    _pt = {"de","do","da","em","para","que","nao","codigo","aplique","como",
           "cada","linha","analize","aplica","corrigir","criar","adicionar",
           "fazer","preciso","quero","precisa","esta","isso","aqui","novo"}
    _detected_lang = "pt" if len(_pt & set(words)) >= 2 else "en"

    if not scores:
        return PreludeV6(raw=request, domain="vague", secondary=[], action="execute",
                         ambiguity=1.0, lang=_detected_lang)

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

    # Simple lang detect (ASCII-safe, no accent dependency)
    lang = _detected_lang

    return PreludeV6(raw=request, domain=top_d, secondary=secondary,
                     action=action, ambiguity=ambiguity, lang=lang)


# ── Pipeline ──────────────────────────────────────────────────────────────────

@dataclass
class V6Result:
    version:       str
    request:       str
    domain:        str
    secondary:     list[str]
    lang:          str
    loops_run:     int
    final_confidence: float
    avg_quality:   float
    agents_used:   list[str]
    orion_final:   str
    critique_severity: str
    critique_flaw: str
    critique_triggered_revision: bool
    final_synthesis: str
    digital_twin_risks: list[str]
    tokens_est:    int
    real_api:      bool
    elapsed_s:     float


class AILEXv6Pipeline:
    def __init__(
        self,
        cfg:     Optional[V6Config] = None,
        api_key: Optional[str]      = None,
        model:   str                = "claude-opus-4-7",
        demo:    bool               = False,
    ):
        self.cfg   = cfg or V6Config()
        self.model = model

        key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        if demo or not key or not _HAS_ANTHROPIC:
            self.client   = None
            self.real_api = False
        else:
            self.client   = _anthro.AsyncAnthropic(api_key=key)  # type: ignore
            self.real_api = True

        self.core = RecurrentCoreV6(self.cfg, self.client, self.model)

    def process(self, request: str, force_loops: Optional[int] = None) -> V6Result:
        return asyncio.run(self.process_async(request, force_loops))

    async def process_async(self, request: str, force_loops: Optional[int] = None) -> V6Result:
        t0      = time.time()
        prelude = _decode(request)

        h = await self.core.run(
            request=request,
            domain=prelude.domain,
            secondary=prelude.secondary,
            ambiguity=prelude.ambiguity,
            force_loops=force_loops,
        )

        # Collect agents
        all_agents: list[str] = []
        for loop in h.loops:
            for a in loop.agents:
                if a not in all_agents:
                    all_agents.append(a)

        orion_final = h.loops[-1].orion_output if h.loops else "(no output)"

        # Final synthesis = revised if critique triggered, else ORION output
        if h.critique and h.critique.triggered_revision and h.critique.revised_synthesis:
            final_synthesis = h.critique.revised_synthesis
        else:
            final_synthesis = orion_final

        risks = self._risks(prelude.domain, h)
        tokens_est = len(h.loops) * len(all_agents) * 2 * 800  # rough estimate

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
            final_synthesis=final_synthesis,
            digital_twin_risks=risks,
            tokens_est=tokens_est,
            real_api=self.real_api,
            elapsed_s=round(time.time() - t0, 2),
        )

    def _risks(self, domain: str, h: V6HiddenState) -> list[str]:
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
        if h.avg_quality < 0.65:
            risks.append(f"low avg loop quality ({h.avg_quality:.2f}) — extra review needed")
        if h.loop_depth >= 8:
            risks.append(f"deep reasoning T={h.loop_depth} — high complexity")
        if h.critique and h.critique.severity in ("CRITICAL", "MAJOR"):
            risks.append(f"CHAOS flagged {h.critique.severity} flaw: {h.critique.flaw[:80]}")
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
            rev = " ↩REVISED" if r.critique_triggered_revision else ""
            return (
                f"⚡ AILEX v{r.version} [{mode}] | {r.domain} T={r.loops_run} "
                f"ACT={r.final_confidence:.1%} quality={r.avg_quality:.2f} "
                f"chaos={r.critique_severity}{rev} ~{r.tokens_est} tok {r.elapsed_s}s"
            )

        lines = [
            f"⚡🧠 AILEX-MYTHOS v{r.version}  [{mode}]  {r.elapsed_s}s",
            sep,
            f"PRELUDE  [{r.lang.upper()}]",
            f"  Request: {r.request!r}",
            f"  Domain:  {r.domain}" + (f" + {r.secondary}" if r.secondary else ""),
            sep,
            f"RECURRENT CORE v6  T={r.loops_run} | ACT={r.final_confidence:.1%} | quality={r.avg_quality:.2f}",
        ]

        for loop in []:  # loop history not stored in result — use V6HiddenState directly
            pass

        lines += [
            f"  Agents:  {', '.join(r.agents_used)}",
            f"  Each agent ran: lead + 2 specialists in parallel",
            sep,
        ]

        if r.real_api:
            lines += [
                "ORION FINAL SYNTHESIS",
                r.orion_final[:800],
                sep,
            ]

        chaos_flag = (
            f"⚠ CHAOS [{r.critique_severity}]: {r.critique_flaw[:120]}"
            if r.critique_severity not in ("NONE", "N/A")
            else f"✓ CHAOS: no critical flaw ({r.critique_severity})"
        )
        lines += [
            f"CONSTITUTIONAL CRITIC",
            f"  {chaos_flag}",
        ]
        if r.critique_triggered_revision:
            lines += [
                f"  ↩ ORION REVISED SYNTHESIS",
                r.final_synthesis[:600],
            ]

        lines += [
            sep,
            "DIGITAL TWIN RISKS",
        ]
        for risk in r.digital_twin_risks:
            lines.append(f"  ⚠ {risk}")

        lines += [
            sep,
            f"— AILEX v{r.version} · [{mode}] · T={r.loops_run} · "
            f"{len(r.agents_used)} leads × 2 specialists · ACT={r.final_confidence:.3f} · "
            f"~{r.tokens_est} tokens · {r.elapsed_s}s",
        ]
        return "\n".join(lines)
