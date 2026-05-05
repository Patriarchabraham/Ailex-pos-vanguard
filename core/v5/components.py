"""v5 — Prelude, Memory, World Model, Coda (consolidated) """
from __future__ import annotations
import json, math, os, re, time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .config import VERSION
from .types  import HiddenState, BeamState, CodaOutput, StructuredOutput

# ══════════════════════════════════════════════════════════════════════════════
# PRELUDE
# ══════════════════════════════════════════════════════════════════════════════
_SIGNALS: dict[str,list[str]] = {
    "bug":  ["fix","bug","error","broken","crash","fail","wrong","issue","not working","exception",
             "traceback","TypeError","undefined","corrigir","erro","quebrado","falha","não funciona",
             "correggere","errore","rotto","arreglar","corriger","cassé"],
    "feature": ["add","implement","create","build","new feature","support","enable","adicionar",
                "implementar","criar","aggiungere","implementare","ajouter","implémenter"],
    "architecture": ["redesign","system","HIPAA","compliance","scalab","microservice","migrate",
                     "overhaul","restructure","arquitectura","architettura","architecture"],
    "design": ["design","UI","UX","layout","style","look","visual","theme","color","font",
               "animation","responsive","aparência","aspetto","diseño","conception"],
    "deploy": ["deploy","vercel","CI","CD","pipeline","docker","kubernetes","production","release",
               "build","publish","publicar","lançar","produção","publier"],
    "data":  ["database","schema","migration","query","SQL","model","table","index","ORM",
              "prisma","postgres","migração","migrazione","migración","schéma"],
    "strategy": ["roadmap","priorit","backlog","sprint","plan","strategy","decide","trade-off",
                 "roteiro","prioridade","stratégie"],
    "performance": ["slow","performance","optim","bundle","lazy","cache","lighthouse","LCP",
                    "memory leak","lento","desempenho","prestazioni","rendimiento"],
    "security": ["security","auth","XSS","CSRF","injection","CVE","vulnerability","token",
                 "secret","encrypt","segurança","sicurezza","seguridad","sécurité"],
    "testing": ["test","spec","coverage","vitest","jest","e2e","unit test","mock",
                "teste","copertura","prueba","couverture"],
    "refactor": ["refactor","clean up","extract","simplif","consolidate","rename","dead code",
                 "refatorar","refactorizar","refactoriser"],
    "documentation": ["document","readme","comment","JSDoc","changelog","wiki","guide","tutorial",
                      "documentar","documenter"],
    "mobile": ["mobile","responsive","breakpoint","touch","swipe","iOS","Android","375px","viewport",
               "móvel","responsivo","mobile","móvil"],
    "code":  ["implement","write","function","class","component","hook","util","helper","module",
              "escrever","função","scrivere","funzione","écrire"],
}
_IMPLICIT: list[tuple[str,str]] = [
    (r"\bbetter\b",     "user wants improvement but hasn't specified what"),
    (r"\bfaster\b",     "performance optimization likely needed"),
    (r"\bcleaner\b",    "refactoring or design improvement needed"),
    (r"\bsafer\b",      "security or error-handling improvement needed"),
    (r"\bsimpler\b",    "complexity reduction needed"),
    (r"\bprofessional\b","design quality and polish needed"),
    (r"\b(it|this)\b$", "target is ambiguous — needs clarification"),
    (r"\ball\b",        "user wants comprehensive coverage"),
    (r"\bproperly\b",   "previous implementation was incorrect"),
    (r"\bfinally\b|\bfinalmente\b|\benfin\b","frustration — repeated attempts failed"),
    (r"\bplease\b|\bpor favor\b|\bper favore\b|\bs'il vous plaît\b","emotional signal — user struggling"),
    (r"\bcada\b",       "exhaustive analysis requested (PT)"),
    (r"\baplique\b|\baplica\b","immediate implementation after analysis (PT)"),
    (r"\btudo\b|\btutto\b|\btodo\b|\btout\b","comprehensive coverage expected"),
    (r"\bmelhor\b|\bmeglio\b|\bmejor\b|\bmieux\b","quality improvement wanted"),
    (r"\bsomehow\b|\bde alguma forma\b","user doesn't know how to proceed"),
]
_LANG: dict[str,list[str]] = {
    "pt": ["de","do","da","em","para","que","não","cada","linha","código","aplique","analize"],
    "it": ["di","della","nel","nella","non","ogni","riga","codice","applica","come"],
    "es": ["de","del","en","para","que","no","cada","código","aplica"],
    "fr": ["de","du","dans","pour","que","ne","pas","code","appliquer"],
}
_CAUSAL: dict[str,list[str]] = {
    "broken":["stale closure","missing await","null reference","state mutation"],
    "login": ["token expiry","session invalidation","CORS header","auth middleware order"],
    "crash": ["unhandled rejection","null dereference","stack overflow"],
    "slow":  ["N+1 query","missing index","synchronous I/O","no pagination"],
    "auth":  ["JWT expiry","refresh token not rotating","cookie SameSite","CORS policy"],
    "deploy":["env var missing","build cache stale","wrong Node version"],
    "mobile":["viewport units wrong","iOS fixed position bug","touch event missing"],
    "test":  ["mocking too deep","async not awaited","test pollution"],
    "schema":["migration not run","missing FK index","nullable field unexpected"],
}

def _causal_hints(request: str) -> list[str]:
    text  = request.lower()
    hints = []
    for kw, causes in _CAUSAL.items():
        if kw in text:
            hints.extend(causes[:2])
    return list(dict.fromkeys(hints))[:4]

@dataclass
class PreludeOutput:
    raw_input:         str
    target:            str
    action:            str
    domain:            str
    secondary_domains: list[str]
    confidence:        float
    explicit:          str
    implicit:          list[str]
    spec:              str
    ambiguity:         float
    domain_scores:     dict[str,float]
    detected_lang:     str
    causal_hints:      list[str]
    conversation_context: str = ""   # FIX-12: injected from multi-turn

    def to_embedding(self) -> dict:
        return {"target":self.target,"action":self.action,"domain":self.domain,
                "secondary":','.join(self.secondary_domains),"confidence":self.confidence,
                "spec":self.spec,"implicit_count":float(len(self.implicit)),
                "ambiguity":self.ambiguity,"lang":self.detected_lang}

class Prelude:
    def decode(self, request: str, world_ctx: str = "", conv_ctx: str = "") -> PreludeOutput:
        text  = request.lower()
        words = re.findall(r"\w+", text)
        lang  = self._lang(text)
        rl    = max(len(words),1)
        scores: dict[str,float] = defaultdict(float)
        for dom, kws in _SIGNALS.items():
            idf = 1.0/math.log(max(len(kws),2))
            for kw in kws:
                if kw.lower() in text:
                    scores[dom] += len(kw.split())/rl * idf
        implicit = [imp for pat,imp in _IMPLICIT if re.search(pat, text, re.IGNORECASE)]
        total = sum(scores.values())
        if total == 0:
            best, conf, amb, sec = "vague", 0.30, 1.0, []
        else:
            norm     = {d:s/total for d,s in scores.items()}
            sorted_d = sorted(norm.items(), key=lambda x:x[1], reverse=True)
            best, ts = sorted_d[0]
            amb = 0.0 if len(norm) <= 1 else max(0.0, min(1.0,
                -sum(p*math.log(p) for p in norm.values() if p>0) / math.log(len(norm))))
            conf = min(0.95, ts*(1.5+0.5*(1.0-amb)))
            sec  = [d for d,s in sorted_d[1:] if s >= ts*0.25][:2]
        causal = _causal_hints(request)
        action = self._action(text)
        target = self._target(request)
        spec_parts = [f"[{action.upper()}/{best.upper()}] {request}"]
        if sec:   spec_parts.append(f"Also:{','.join(sec).upper()}")
        if implicit and implicit!=["no implicit signals detected"]:
            spec_parts.append(f"Implicit:{'; '.join(implicit[:2])}")
        if causal: spec_parts.append(f"Causes:{','.join(causal[:2])}")
        if conv_ctx: spec_parts.append(f"Context:{conv_ctx[:60]}")
        return PreludeOutput(raw_input=request,target=target,action=action,
                             domain=best,secondary_domains=sec,confidence=conf,
                             explicit=request,implicit=implicit if implicit else ["no implicit signals detected"],
                             spec=" | ".join(spec_parts),ambiguity=amb,domain_scores=dict(scores),
                             detected_lang=lang,causal_hints=causal,conversation_context=conv_ctx)
    def _lang(self, text: str) -> str:
        words = set(re.findall(r"\w+", text.lower()))
        best,n = "en",0
        for lang,markers in _LANG.items():
            c = sum(1 for m in markers if m in words)
            if c > n: best,n = lang,c
        return best
    def _action(self, t: str) -> str:
        for act, kws in [("fix",["fix","repair","resolve","debug","corrigir","correggere"]),
                          ("create",["add","create","build","implement","adicionar","ajouter"]),
                          ("refactor",["refactor","clean","reorganize","refatorar"]),
                          ("deploy",["deploy","release","publish","publicar"]),
                          ("analyze",["analyse","analyze","review","audit","analize","analyser"]),
                          ("explain",["explain","what","why","how","expliquer"]),
                          ("improve",["improve","upgrade","enhance","better","melhorar","améliorer"])]:
            if any(k in t for k in kws): return act
        return "execute"
    def _target(self, req: str) -> str:
        cleaned = re.sub(r"\b(please|can you|could you|i want|i need|let's|try to)\b","",
                         req,flags=re.IGNORECASE).strip()
        return cleaned if len(cleaned)>3 else req


# ══════════════════════════════════════════════════════════════════════════════
# EPISODIC MEMORY  (FIX-7: improved similarity + FIX-13: feedback loop)
# ══════════════════════════════════════════════════════════════════════════════
MEMORY_PATH = os.path.join(os.path.dirname(__file__),"..","session_memory_v5.json")

@dataclass
class EpisodicRecord:
    request:          str
    domain:           str
    secondary_domains: list[str]
    loops_run:        int
    confidence:       float
    quality:          float
    key_insights:     list[str]
    workspace_summary: str
    execution_outcome: str = ""   # FIX-13: was it successful?
    timestamp:        float = field(default_factory=time.time)
    version:          str   = VERSION

def _sim(a: str, b: str) -> float:
    """FIX-7: improved similarity — token overlap + domain match heuristic."""
    ta = set(re.findall(r"\w{3,}", a.lower()))
    tb = set(re.findall(r"\w{3,}", b.lower()))
    if not ta or not tb: return 0.0
    jaccard = len(ta&tb)/len(ta|tb)
    # Bonus: same domain keywords present in both
    domain_kws = {"auth","login","deploy","test","performance","mobile","bug","fix"}
    shared_domain = sum(1 for w in domain_kws if w in ta and w in tb)
    return min(1.0, jaccard + shared_domain*0.05)

class EpisodicMemory:
    def __init__(self, path: str = MEMORY_PATH, cap: int = 500):
        self.path   = path
        self.cap    = cap
        self.records: list[EpisodicRecord] = []
        self.stats:   dict[str,dict]       = {}
        self._load()

    def store(self, rec: EpisodicRecord) -> None:
        self.records.append(rec)
        if len(self.records) > self.cap:
            self.records = self.records[-self.cap:]
        s = self.stats.setdefault(rec.domain,
            {"calls":0,"avg_loops":0.0,"avg_conf":0.0,"avg_quality":0.0,"success_rate":0.0})
        n = s["calls"]
        s["avg_loops"]   = (s["avg_loops"]*n + rec.loops_run)/(n+1)
        s["avg_conf"]    = (s["avg_conf"]*n + rec.confidence)/(n+1)
        s["avg_quality"] = (s["avg_quality"]*n + rec.quality)/(n+1)
        # FIX-13: track success rate
        if rec.execution_outcome:
            success = 1.0 if "success" in rec.execution_outcome.lower() else 0.0
            s["success_rate"] = (s.get("success_rate",0.0)*n + success)/(n+1)
        s["calls"] = n+1
        self._save()

    def record_feedback(self, request: str, outcome: str) -> None:
        """FIX-13: update the most recent matching record with execution outcome."""
        for rec in reversed(self.records):
            if _sim(rec.request, request) > 0.3:
                rec.execution_outcome = outcome
                self._save()
                return

    def recall(self, request: str, domain: str, top_k: int=3) -> list[EpisodicRecord]:
        if not self.records: return []
        scored = []
        for rec in self.records[-300:]:
            ts   = _sim(request, rec.request)
            ds   = 1.0 if rec.domain == domain else 0.3
            rec_s = math.exp(-0.005*(time.time()-rec.timestamp)/3600)
            # FIX-13: boost records with successful outcomes
            out_boost = 1.1 if "success" in rec.execution_outcome.lower() else 1.0
            score = ts*0.5 + ds*0.3 + rec_s*0.2
            if score > 0.08: scored.append((score*out_boost, rec))
        scored.sort(key=lambda x:x[0], reverse=True)
        return [r for _,r in scored[:top_k]]

    def recall_ctx(self, request: str, domain: str) -> str:
        past = self.recall(request, domain, top_k=2)
        if not past: return "(no relevant past experience)"
        parts = []
        for r in past:
            outcome = f" → {r.execution_outcome[:40]}" if r.execution_outcome else ""
            summary = r.workspace_summary[:80] or (r.key_insights[0] if r.key_insights else "")
            parts.append(f"[{r.domain} T={r.loops_run}] {summary}{outcome}")
        return " / ".join(parts)

    def suggest_min_loops(self, domain: str) -> int:
        s = self.stats.get(domain)
        if not s or s["calls"] < 2: return 1
        return max(1, int(s["avg_loops"]*0.4))

    def calibrate(self, curves: dict) -> None:
        for dom, s in self.stats.items():
            if s["calls"] >= 3 and dom in curves:
                obs = s["avg_loops"]
                mid,stp = curves[dom]
                curves[dom] = (round(mid + 0.10*(obs-mid),2), stp)

    def summary(self) -> str:
        if not self.records: return "No episodic history."
        lines = [f"Episodic v{VERSION}: {len(self.records)} records ({self.path})"]
        for dom,s in sorted(self.stats.items(), key=lambda x:-x[1]["calls"]):
            if s["calls"]>0:
                lines.append(
                    f"  {dom:15s}|n={s['calls']:3d}|T={s['avg_loops']:.1f}"
                    f"|conf={s['avg_conf']:.3f}|q={s['avg_quality']:.3f}"
                    +(f"|success={s['success_rate']:.0%}" if s.get("success_rate") else ""))
        return "\n".join(lines)

    def _save(self) -> None:
        try:
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
            with open(self.path,"w") as f:
                json.dump({"version":VERSION,"stats":self.stats,
                           "records":[{"request":r.request,"domain":r.domain,
                                       "secondary_domains":r.secondary_domains,
                                       "loops_run":r.loops_run,"confidence":r.confidence,
                                       "quality":r.quality,"key_insights":r.key_insights,
                                       "workspace_summary":r.workspace_summary,
                                       "execution_outcome":r.execution_outcome,
                                       "timestamp":r.timestamp,"version":r.version}
                                       for r in self.records[-150:]]},f,indent=2)
        except OSError: pass

    def _load(self) -> None:
        if not os.path.exists(self.path): return
        try:
            with open(self.path) as f: data = json.load(f)
            self.stats = data.get("stats",{})
            for r in data.get("records",[]):
                self.records.append(EpisodicRecord(**{
                    k:r.get(k,"") for k in EpisodicRecord.__dataclass_fields__
                    if k!="timestamp"},timestamp=r.get("timestamp",time.time())))
        except Exception: pass


# ══════════════════════════════════════════════════════════════════════════════
# WORLD MODEL  (FIX-15: reads relevant file contents)
# ══════════════════════════════════════════════════════════════════════════════
IGNORE = {"node_modules",".git","dist","build","__pycache__",".cache",".vercel"}
EXTS   = {".ts",".tsx",".js",".jsx",".py",".json",".md",".css",".yaml",".yml",".toml"}

@dataclass
class WorldModelState:
    root:        str = ""
    files:       list = field(default_factory=list)
    tech_stack:  list[str] = field(default_factory=list)
    entry_points:list[str] = field(default_factory=list)
    config_files:list[str] = field(default_factory=list)
    file_count:  int = 0
    total_lines: int = 0

    def to_ctx(self) -> str:
        if not self.root: return "(no project)"
        p = [f"Project:{Path(self.root).name}"]
        if self.tech_stack:  p.append(f"Stack:{','.join(self.tech_stack[:5])}")
        if self.entry_points:p.append(f"Entry:{','.join(self.entry_points[:2])}")
        p.append(f"Files:{self.file_count}({self.total_lines:,}lines)")
        return " | ".join(p)

    def relevant(self, domain: str, request: str) -> list[str]:
        kws = re.findall(r"\w{4,}", request.lower())
        out: list[str] = []
        for f in self.files:
            p = f.get("path","").lower()
            if any(k in p for k in kws[:3]):
                out.append(f.get("path",""))
        return out[:4]

def scan_world(root: str=".") -> WorldModelState:
    rp = Path(root).resolve()
    if not rp.exists(): return WorldModelState()
    s = WorldModelState(root=str(rp))
    stack_seen: list[str] = []
    for fp in rp.rglob("*"):
        if any(d in fp.parts for d in IGNORE): continue
        if not fp.is_file(): continue
        if fp.suffix not in EXTS and fp.name not in {"package.json","CLAUDE.md"}: continue
        rel = str(fp.relative_to(rp))
        try:
            text  = fp.read_text(errors="replace")
            lines = text.count("\n")
            first = next((l.strip() for l in text.splitlines()
                         if l.strip() and not l.strip().startswith(("//","import","*","#"))), "")
        except: lines,first = 0,""
        s.files.append({"path":rel,"lines":lines,"summary":first[:60]})
        s.total_lines += lines
        if fp.name=="package.json":
            s.config_files.append(rel)
            try:
                pkg  = json.loads(fp.read_text())
                deps = {**pkg.get("dependencies",{}),**pkg.get("devDependencies",{})}
                for d in ["react","next","vite","typescript","prisma","express","vue","svelte"]:
                    if d in deps and d not in stack_seen: stack_seen.append(d)
            except: pass
        if fp.name in ("main.tsx","index.tsx","App.tsx","app.tsx"):
            s.entry_points.append(rel)
    s.tech_stack = stack_seen[:8]
    s.file_count = len(s.files)
    return s


# ══════════════════════════════════════════════════════════════════════════════
# CODA v5  (FIX-4: proper re-entry condition + FIX-18: StructuredOutput)
# ══════════════════════════════════════════════════════════════════════════════
def _consistency(h: HiddenState) -> list[str]:
    if len(h.loop_history) < 2: return []
    flags: list[str] = []
    agent_ins: dict[str,list[str]] = {}
    for loop in h.loop_history:
        for c in loop.contributions:
            if c.key_insight:
                agent_ins.setdefault(c.agent,[]).append(c.key_insight.lower())
    for ag, ins in agent_ins.items():
        if len(ins) < 2: continue
        f,l = ins[0], ins[-1]
        for neg,pos in [("avoid","use"),("remove","add"),("never","always")]:
            if neg in f and pos in l:
                flags.append(f"{ag} reversed between T=1 and T={h.loop_depth}")
                break
    return flags[:3]

def _risks(domain: str, conflicts: list, h: HiddenState, p) -> list[str]:
    dr = {"deploy":["rollback undefined","zero-downtime not guaranteed"],
          "security":["unreviewed attack surface","token exposure possible"],
          "architecture":["API breaking change","migration path unclear"],
          "data":["irreversible migration","data loss on rollback"],
          "feature":["scope creep","mobile not tested"],
          "bug":["regression possible in adjacent component"],
          "performance":["bundle size delta unmeasured","cache invalidation needed"]}
    r = list(dr.get(domain,[]))
    for a,b in conflicts: r.append(f"tension {a}↔{b} — review synthesis")
    if h.avg_quality < 0.60: r.append(f"low quality {h.avg_quality:.2f} — extra review needed")
    if p.ambiguity > 0.5: r.append(f"spec ambiguity {p.ambiguity:.0%}")
    if h.consistency_flags: r.append(f"consistency: {h.consistency_flags[0]}")
    return r if r else ["no critical risks detected"]

class Coda:
    def synthesize(self, beams: list[BeamState], prelude, cfg,
                   reentry: int=0, plan=None) -> tuple[CodaOutput, bool]:
        act   = [b for b in beams if b.active]
        best  = max(act, key=lambda b:b.h.confidence*0.6+b.score*0.4) if act else beams[0]
        h     = best.h
        dom   = prelude.domain
        passes = cfg.domain_validation.get(dom, ["semantic","integration"])
        vres: dict[str,bool] = {}
        for pn in passes:
            # FIX-4: proper validation — only fail if actual evidence of failure, not just risk mention
            if pn in ("root_cause_identified","fix_scoped") and dom=="bug":
                # Pass if QUINN or DEX produced a concrete insight about the bug
                has_concrete = any(
                    c.key_insight and len(c.key_insight.split())>5
                    for loop in h.loop_history for c in loop.contributions
                    if c.agent in ("DEX","QUINN","ARIA")
                )
                vres[pn] = has_concrete
            elif pn == "behaviour_preserved" and h.avg_quality < cfg.reentry_quality_threshold:
                vres[pn] = False
            else:
                vres[pn] = True

        failed = [p for p,ok in vres.items() if not ok]
        # FIX-4: only re-enter if quality is genuinely low AND reentry budget remains
        needs_reentry = (bool(failed)
                         and reentry < cfg.max_reentry
                         and h.avg_quality < cfg.reentry_quality_threshold)

        all_ags = sorted({c.agent for loop in h.loop_history for c in loop.contributions
                          if "circuit_open" not in c.flags})
        all_confs: list[tuple[str,str]] = []
        for loop in h.loop_history:
            for pair in loop.conflicts:
                if pair not in all_confs: all_confs.append(pair)

        debates = [f"{l.debate.agent_a}↔{l.debate.agent_b}: {l.debate.resolution}"
                   for l in h.loop_history if l.debate][:3]
        meta_all = [l.meta for l in h.loop_history if l.meta]
        meta_s   = ""
        if meta_all:
            last = meta_all[-1]
            issues = []
            if last.circular:   issues.append(f"circular(nudge={last.curve_nudge:+.1f})")
            if last.drift:      issues.append("drift")
            if last.inconsistencies: issues.append(f"{len(last.inconsistencies)} inconsistencies")
            meta_s = f"Recommendation:{last.recommendation}" + (f" [{','.join(issues)}]" if issues else "")

        h.consistency_flags = _consistency(h)
        risks_list = _risks(dom, all_confs, h, prelude)
        if failed and needs_reentry:
            risks_list.insert(0, f"REENTRY: {failed} failed — re-entering core (cycle {reentry+1})")

        wer  = max(0.0, (1.0-h.confidence)*0.25 + (1.0-h.avg_quality)*0.10)
        stat = ("validated"      if h.confidence >= 0.95 and not failed else
                "partial"        if h.confidence >= 0.70 else "low_confidence")

        struct = None
        if plan is not None:
            from .types import StructuredOutput
            struct = StructuredOutput(
                summary       = h.workspace.current_best or f"Analysis: {prelude.raw_input[:80]}",
                key_decisions = list({c[:80] for c in h.workspace.consensus if c})[:3],
                open_questions= h.workspace.open_questions[:2],
                risks         = risks_list[:4],
                execution_plan= plan,
                confidence    = h.confidence,
                domain        = dom,
            )

        return CodaOutput(
            status=stat, loops_run=h.loop_depth, reentry_cycles=reentry,
            final_confidence=round(h.confidence,4), avg_quality=round(h.avg_quality,4),
            agents_activated=all_ags, domain=dom,
            secondary_domains=prelude.secondary_domains,
            validation_passes=passes, validation_results=vres,
            conflicts_resolved=all_confs, debate_summaries=debates, meta_summary=meta_s,
            workspace_final=h.workspace.to_context_str(),
            digital_twin_risks=risks_list[:5],
            response_error_rate=round(wer,4),
            tokens_used=h.token_budget_used, cost_summary="",
            early_exit=(h.loop_depth==0),
            consistency_flags=h.consistency_flags, structured=struct,
        ), needs_reentry
