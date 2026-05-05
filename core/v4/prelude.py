"""v4 — Prelude: auto domain detection (from v3, enhanced with causal + world context)"""
from __future__ import annotations
import math
import re
from dataclasses import dataclass
from collections import defaultdict
from typing import Optional

# (multilingual keyword sets — same as v3)
_DOMAIN_SIGNALS: dict[str, list[str]] = {
    "bug": ["fix","bug","error","broken","crash","fail","wrong","issue","not working",
            "exception","traceback","TypeError","undefined",
            "corrigir","erro","quebrado","falha","problema","não funciona",
            "correggere","errore","rotto","guasto","non funziona",
            "arreglar","fallo","roto","no funciona","corriger","erreur","cassé"],
    "feature": ["add","implement","create","build","new feature","support","enable",
                "adicionar","implementar","criar","construir","aggiungere","implementare",
                "creare","añadir","ajouter","implémenter"],
    "architecture": ["redesign","refactor architecture","system","HIPAA","compliance","scalab",
                     "microservice","migrate","overhaul","restructure",
                     "redesenhar","arquitectura","migrar","ridisegnare","architettura","migrare",
                     "rediseñar","restructurer","architecture","migrer"],
    "design": ["design","UI","UX","layout","style","look","visual","theme","color","font",
               "icon","animation","responsive","aparência","visual","tema","cor",
               "aspetto","visivo","colore","aspecto","conception","visuel"],
    "deploy": ["deploy","vercel","CI","CD","pipeline","docker","kubernetes","production",
               "release","build","publish","publicar","lançar","produção","costruire",
               "lanzar","producción","publier","lancer"],
    "data": ["database","schema","migration","query","SQL","model","table","index",
             "ORM","prisma","postgres","banco de dados","esquema","migração",
             "database","migrazione","base de datos","base de données","schéma"],
    "strategy": ["roadmap","priorit","backlog","sprint","plan","strategy","decide","trade-off",
                 "roteiro","prioridade","planejamento","estratégia","tabella di marcia",
                 "pianificazione","hoja de ruta","feuille de route"],
    "performance": ["slow","performance","optim","bundle","lazy","cache","lighthouse",
                    "LCP","CLS","FID","memory leak","lento","desempenho","otimizar",
                    "prestazioni","ottimizzare","rendimiento","optimizar","optimiser"],
    "security": ["security","auth","XSS","CSRF","injection","CVE","vulnerability",
                 "penetrat","token","secret","encrypt","segurança","autenticação",
                 "sicurezza","autenticazione","seguridad","sécurité","authentification"],
    "testing": ["test","spec","coverage","vitest","jest","e2e","unit test","integration test",
                "mock","teste","cobertura","test unitário","copertura","prueba","couverture"],
    "refactor": ["refactor","clean up","extract","simplif","consolidate","rename",
                 "reorganize","dead code","refatorar","limpar","refactoring","pulire",
                 "refactorizar","refactoriser","nettoyer"],
    "documentation": ["document","readme","comment","JSDoc","API doc","changelog","wiki",
                      "guide","tutorial","documentar","commentaire","documenter"],
    "mobile": ["mobile","responsive","breakpoint","touch","swipe","iOS","Android",
               "375px","viewport","móvel","responsivo","touchscreen","tactile"],
    "code": ["implement","write","function","class","component","hook","util","helper",
             "module","escrever","função","classe","scrivere","funzione","écrire","fonction"],
}

_IMPLICIT_PATTERNS: list[tuple[str, str]] = [
    (r"\bbetter\b",            "user wants improvement but hasn't specified what"),
    (r"\bfaster\b",            "performance optimization likely needed"),
    (r"\bcleaner\b",           "refactoring or design improvement needed"),
    (r"\bsafer\b",             "security or error-handling improvement needed"),
    (r"\bsimpler\b",           "complexity reduction / UX improvement needed"),
    (r"\bprofessional\b",      "design quality and polish needed"),
    (r"\b(it|this)\b$",        "target is ambiguous — needs clarification"),
    (r"\ball\b",               "user wants comprehensive coverage, not partial fix"),
    (r"\bproperly\b",          "previous implementation was incorrect or incomplete"),
    (r"\bactually\b",          "correction of prior understanding implied"),
    (r"\bfinally\b",           "frustration — repeated attempts have failed"),
    (r"\bplease\b",            "emotional signal — user is struggling"),
    (r"\bsomehow\b",           "user doesn't know how to proceed"),
    (r"\bmaybe\b|\bperhaps\b", "uncertain user — needs options"),
    (r"\bcada\b",              "exaustive analysis requested"),
    (r"\baplique\b|\baplica\b","immediate implementation after analysis expected"),
    (r"\btudo\b|\btutto\b|\btodo\b|\btout\b", "comprehensive coverage expected"),
    (r"\bmelhor\b|\bbetter\b|\bmeglio\b|\bmejor\b|\bmieux\b", "quality improvement wanted"),
    (r"\bpor favor\b|\bper favore\b|\bs'il vous plaît\b", "emotional signal"),
    (r"\bfinalmente\b|\benfin\b", "frustration — repeated attempts failed"),
]

_LANG_MARKERS: dict[str, list[str]] = {
    "pt": ["de","do","da","em","para","que","não","cada","linha","código","aplique","analize","como","está"],
    "it": ["di","della","delle","degli","nel","nella","non","ogni","riga","codice","applica","come"],
    "es": ["de","del","en","para","que","no","cada","línea","código","aplica","cómo","está"],
    "fr": ["de","du","des","dans","pour","que","ne","pas","chaque","ligne","code","appliquer","comment"],
}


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
    domain_scores:     dict[str, float]
    detected_lang:     str
    causal_hints:      list[str]   # injected root-cause patterns

    def to_embedding(self) -> dict:
        return {
            "target":           self.target,
            "action":           self.action,
            "domain":           self.domain,
            "secondary_domains": ",".join(self.secondary_domains),
            "confidence":       self.confidence,
            "spec":             self.spec,
            "implicit_count":   float(len(self.implicit)),
            "ambiguity":        self.ambiguity,
            "lang":             self.detected_lang,
        }


class Prelude:
    def decode(self, request: str, world_context: str = "") -> PreludeOutput:
        from .memory import causal_hints as get_causal
        text  = request.lower()
        lang  = self._detect_lang(text)
        words = re.findall(r"\w+", text)
        req_len = max(len(words), 1)

        # TF-IDF domain scoring
        scores: dict[str, float] = defaultdict(float)
        for domain, keywords in _DOMAIN_SIGNALS.items():
            idf = 1.0 / math.log(max(len(keywords), 2))
            for kw in keywords:
                if kw.lower() in text:
                    tf = len(kw.split()) / req_len
                    scores[domain] += tf * idf

        # Implicit signals
        implicit = [imp for pat, imp in _IMPLICIT_PATTERNS
                    if re.search(pat, text, re.IGNORECASE)]

        # Domain resolution + entropy ambiguity
        total = sum(scores.values())
        if total == 0:
            best_domain, detection_conf, ambiguity = "vague", 0.30, 1.0
            secondary: list[str] = []
        else:
            norm       = {d: s/total for d, s in scores.items()}
            sorted_dom = sorted(norm.items(), key=lambda x: x[1], reverse=True)
            best_domain, top_score = sorted_dom[0]

            if len(norm) <= 1:
                ambiguity = 0.0
            else:
                entropy = -sum(p * math.log(p) for p in norm.values() if p > 0)
                max_ent = math.log(len(norm))
                ambiguity = max(0.0, min(1.0, entropy / (max_ent + 1e-9)))

            detection_conf = min(0.95, top_score * (1.5 + 0.5 * (1.0 - ambiguity)))
            secondary = [d for d, s in sorted_dom[1:] if s >= top_score * 0.25][:2]

        action = self._detect_action(text)
        target = self._extract_target(request)
        causal = get_causal(request)
        spec   = self._complete_spec(request, best_domain, action, implicit, secondary, causal)

        return PreludeOutput(
            raw_input=request, target=target, action=action,
            domain=best_domain, secondary_domains=secondary,
            confidence=detection_conf, explicit=request,
            implicit=implicit if implicit else ["no implicit signals detected"],
            spec=spec, ambiguity=ambiguity,
            domain_scores=dict(scores), detected_lang=lang,
            causal_hints=causal,
        )

    def _detect_lang(self, text: str) -> str:
        words = set(re.findall(r"\w+", text.lower()))
        best, best_n = "en", 0
        for lang, markers in _LANG_MARKERS.items():
            n = sum(1 for m in markers if m in words)
            if n > best_n:
                best, best_n = lang, n
        return best

    def _detect_action(self, text: str) -> str:
        for action, kws in [
            ("fix",      ["fix","repair","resolve","debug","corrigir","correggere","arreglar","corriger"]),
            ("create",   ["add","create","build","implement","adicionar","aggiungere","añadir","ajouter"]),
            ("refactor", ["refactor","clean","reorganize","refatorar","rifattorizzare"]),
            ("deploy",   ["deploy","release","publish","publicar","pubblicare"]),
            ("analyze",  ["analyse","analyze","review","audit","analize","analyser"]),
            ("explain",  ["explain","what","why","how","explicar","spiegare","expliquer"]),
            ("improve",  ["improve","upgrade","enhance","better","melhorar","migliorare","améliorer"]),
        ]:
            if any(k in text for k in kws):
                return action
        return "execute"

    def _extract_target(self, request: str) -> str:
        filler = r"\b(please|can you|could you|i want|i need|let's|let me|try to)\b"
        result = re.sub(filler, "", request, flags=re.IGNORECASE).strip()
        return result if len(result) > 3 else request

    def _complete_spec(self, req: str, domain: str, action: str,
                       implicit: list[str], secondary: list[str],
                       causal: list[str]) -> str:
        parts = [f"[{action.upper()} / {domain.upper()}] {req}"]
        if secondary:
            parts.append(f"Also: {', '.join(secondary).upper()}")
        if implicit and implicit != ["no implicit signals detected"]:
            parts.append(f"Implicit: {'; '.join(implicit[:2])}")
        if causal:
            parts.append(f"Possible causes: {', '.join(causal[:3])}")
        return " | ".join(parts)
