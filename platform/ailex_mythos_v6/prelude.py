"""
AILEX-MYTHOS v5 — prelude.py
Multilingual NLP intent decoding.
"""
from __future__ import annotations

import math
import re
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from .types import PreludeOutput

_DOMAIN_SIGNALS: Dict[str, List[str]] = {
    "bug": [
        "fix", "bug", "error", "broken", "crash", "fail", "wrong", "issue",
        "not working", "exception", "traceback", "TypeError", "undefined",
        "corrigir", "erro", "quebrado", "falha", "problema", "não funciona",
        "correggere", "errore", "rotto", "guasto", "non funziona",
        "arreglar", "fallo", "roto", "no funciona",
        "corriger", "erreur", "cassé", "ne fonctionne pas",
    ],
    "feature": [
        "add", "implement", "create", "build", "new feature", "support", "enable",
        "adicionar", "implementar", "criar", "construir", "nova funcionalidade",
        "aggiungere", "implementare", "creare", "costruire",
        "añadir", "implementar", "crear", "construir",
        "ajouter", "implémenter", "créer", "construire",
    ],
    "architecture": [
        "redesign", "refactor architecture", "system", "HIPAA", "compliance",
        "scalab", "microservice", "migrate", "overhaul", "restructure",
        "redesenhar", "arquitectura", "sistema", "migrar",
        "ridisegnare", "architettura", "sistema", "migrare",
        "rediseñar", "arquitectura", "sistema", "migrar",
        "restructurer", "architecture", "système", "migrer",
    ],
    "design": [
        "design", "UI", "UX", "layout", "style", "look", "visual",
        "theme", "color", "font", "icon", "animation", "responsive",
        "design", "aparência", "visual", "tema", "cor", "fonte",
        "design", "aspetto", "visivo", "tema", "colore", "carattere",
        "diseño", "aspecto", "visual", "tema", "color",
        "conception", "aspect", "visuel", "thème", "couleur",
    ],
    "deploy": [
        "deploy", "vercel", "CI", "CD", "pipeline", "docker", "kubernetes",
        "production", "release", "build", "publish",
        "publicar", "lançar", "produção", "construir",
        "pubblicare", "rilasciare", "produzione", "costruire",
        "publicar", "lanzar", "producción", "construir",
        "publier", "lancer", "production", "construire",
    ],
    "data": [
        "database", "schema", "migration", "query", "SQL", "model",
        "table", "index", "ORM", "prisma", "postgres",
        "banco de dados", "esquema", "migração", "consulta", "modelo",
        "database", "schema", "migrazione", "query", "modello",
        "base de datos", "esquema", "migración", "consulta", "modelo",
        "base de données", "schéma", "migration", "requête", "modèle",
    ],
    "strategy": [
        "roadmap", "priorit", "backlog", "sprint", "plan", "strategy",
        "decide", "trade-off", "should we",
        "roteiro", "prioridade", "planejamento", "estratégia", "decidir",
        "tabella di marcia", "priorità", "pianificazione", "strategia",
        "hoja de ruta", "prioridad", "planificación", "estrategia",
        "feuille de route", "priorité", "planification", "stratégie",
    ],
    "performance": [
        "slow", "performance", "optim", "bundle", "lazy", "cache",
        "lighthouse", "LCP", "CLS", "FID", "memory leak",
        "lento", "desempenho", "otimizar", "cache", "vazamento de memória",
        "lento", "prestazioni", "ottimizzare", "cache", "perdita di memoria",
        "lento", "rendimiento", "optimizar", "caché", "fuga de memoria",
        "lent", "performance", "optimiser", "cache", "fuite mémoire",
    ],
    "security": [
        "security", "auth", "XSS", "CSRF", "injection", "CVE",
        "vulnerability", "penetrat", "token", "secret", "encrypt",
        "segurança", "autenticação", "vulnerabilidade", "token", "encriptar",
        "sicurezza", "autenticazione", "vulnerabilità", "token", "cifrare",
        "seguridad", "autenticación", "vulnerabilidad", "token", "cifrar",
        "sécurité", "authentification", "vulnérabilité", "jeton", "chiffrer",
    ],
    "testing": [
        "test", "spec", "coverage", "vitest", "jest", "e2e",
        "unit test", "integration test", "mock",
        "teste", "cobertura", "teste unitário", "teste de integração",
        "test", "copertura", "test unitario", "test di integrazione",
        "prueba", "cobertura", "prueba unitaria", "prueba de integración",
        "test", "couverture", "test unitaire", "test d'intégration",
    ],
    "refactor": [
        "refactor", "clean up", "extract", "simplif", "consolidate",
        "rename", "reorganize", "dead code",
        "refatorar", "limpar", "simplificar", "código morto",
        "refactoring", "pulire", "semplificare", "codice morto",
        "refactorizar", "limpiar", "simplificar", "código muerto",
        "refactoriser", "nettoyer", "simplifier", "code mort",
    ],
    "documentation": [
        "document", "readme", "comment", "JSDoc", "API doc",
        "changelog", "wiki", "guide", "tutorial",
        "documentar", "comentário", "guia", "tutorial",
        "documentare", "commento", "guida", "tutorial",
        "documentar", "comentario", "guía", "tutorial",
        "documenter", "commentaire", "guide", "tutoriel",
    ],
    "mobile": [
        "mobile", "responsive", "breakpoint", "touch", "swipe",
        "iOS", "Android", "375px", "viewport",
        "móvel", "responsivo", "ponto de ruptura", "toque",
        "mobile", "responsivo", "punto di interruzione", "tocco",
        "móvil", "responsivo", "punto de quiebre", "toque",
        "mobile", "réactif", "point d'arrêt", "toucher",
    ],
    "code": [
        "implement", "write", "function", "class", "component",
        "hook", "util", "helper", "module",
        "escrever", "função", "classe", "componente", "módulo",
        "scrivere", "funzione", "classe", "componente", "modulo",
        "escribir", "función", "clase", "componente", "módulo",
        "écrire", "fonction", "classe", "composant", "module",
    ],
}

_IMPLICIT_PATTERNS: List[Tuple[str, str]] = [
    (r"\bbetter\b",             "user wants improvement but hasn't specified what"),
    (r"\bfaster\b",             "performance optimization likely needed"),
    (r"\bcleaner\b",            "refactoring or design improvement needed"),
    (r"\bsafer\b",              "security or error-handling improvement needed"),
    (r"\bsimpler\b",            "complexity reduction / UX improvement needed"),
    (r"\bprofessional\b",       "design quality and polish needed"),
    (r"\b(it|this)\b$",         "target is ambiguous — needs clarification"),
    (r"\ball\b",                "user wants comprehensive coverage, not partial fix"),
    (r"\bproperly\b",           "previous implementation was incorrect or incomplete"),
    (r"\bactually\b",           "correction of prior understanding implied"),
    (r"\bfinally\b",            "frustration signal — repeated attempts have failed"),
    (r"\bplease\b",             "user is struggling, emotional signal"),
    (r"\bsomehow\b",            "user doesn't know how to proceed — needs guidance"),
    (r"\bmaybe\b|\bperhaps\b",  "uncertain user — needs options, not single solution"),
    (r"\bmelhor\b",             "utilizador quer melhoria sem especificar o quê"),
    (r"\bmais rápido\b",        "otimização de performance provavelmente necessária"),
    (r"\btudo\b",               "utilizador quer cobertura completa, não solução parcial"),
    (r"\bfinalmente\b",         "sinal de frustração — tentativas anteriores falharam"),
    (r"\bpor favor\b|\bpfv\b",  "utilizador com dificuldade, sinal emocional"),
    (r"\bde alguma forma\b",    "utilizador não sabe como avançar — precisa de orientação"),
    (r"\btalvez\b",             "utilizador incerto — precisa de opções"),
    (r"\bcada\b",               "utilizador quer análise exaustiva linha a linha"),
    (r"\baplique\b|\baplica\b", "utilizador quer implementação imediata após análise"),
    (r"\bmeglio\b",             "utente vuole miglioramento senza specificare cosa"),
    (r"\bper favore\b",         "utente in difficoltà, segnale emotivo"),
    (r"\btutto\b",              "utente vuole copertura completa"),
    (r"\bmejor\b",              "usuario quiere mejora sin especificar qué"),
    (r"\btodo\b",               "usuario quiere cobertura completa"),
    (r"\bmieux\b",              "utilisateur veut une amélioration sans préciser laquelle"),
    (r"\benfin\b",              "signal de frustration — tentatives précédentes échouées"),
    (r"\bs'il vous plaît\b",    "utilisateur en difficulté, signal émotionnel"),
    (r"\btout\b",               "utilisateur veut une couverture complète"),
    (r"\bliteralmente\b",       "utilizador enfatiza completude ou literalidade"),
    (r"\bestrutural\b",         "melhoria de arquitectura ou estrutura solicitada"),
    (r"\bincorpor",             "integração de nova tecnologia ou sistema solicitada"),
]


class Prelude:
    _LANG_MARKERS: Dict[str, List[str]] = {
        "pt": ["de", "do", "da", "em", "para", "que", "não", "cada", "linha",
               "código", "aplique", "analize", "como", "literalmente", "estrutural"],
        "it": ["di", "della", "delle", "degli", "nel", "nella", "non", "ogni",
               "riga", "codice", "applica"],
        "es": ["de", "del", "en", "para", "que", "no", "cada", "línea",
               "código", "aplica", "cómo"],
        "fr": ["de", "du", "des", "dans", "pour", "que", "ne", "pas",
               "chaque", "ligne", "code", "appliquer"],
    }

    def decode(self, request: str) -> PreludeOutput:
        text = request.lower()
        lang = self._detect_language(text)

        words       = re.findall(r"\w+", text)
        request_len = max(len(words), 1)
        scores: Dict[str, float] = defaultdict(float)

        for domain, keywords in _DOMAIN_SIGNALS.items():
            idf_proxy = 1.0 / math.log(max(len(keywords), 2))
            for kw in keywords:
                if kw.lower() in text:
                    kw_len = len(kw.split())
                    tf     = kw_len / request_len
                    scores[domain] += tf * idf_proxy

        implicit: List[str] = []
        for pattern, implication in _IMPLICIT_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                implicit.append(implication)

        total = sum(scores.values())
        if total == 0:
            best_domain    = "vague"
            detection_conf = 0.30
            ambiguity      = 1.0
            secondary: List[str] = []
        else:
            norm       = {d: s / total for d, s in scores.items()}
            sorted_dom = sorted(norm.items(), key=lambda x: x[1], reverse=True)
            best_domain, top_score = sorted_dom[0]

            if len(norm) <= 1:
                ambiguity = 0.0
            else:
                entropy   = -sum(p * math.log(p) for p in norm.values() if p > 0)
                max_ent   = math.log(len(norm))
                ambiguity = max(0.0, min(1.0, entropy / (max_ent + 1e-9)))

            detection_conf = min(0.95, top_score * (1.5 + 0.5 * (1.0 - ambiguity)))
            secondary = [
                d for d, s in sorted_dom[1:]
                if s >= top_score * 0.25 and d != best_domain
            ][:2]

        action = self._detect_action(text)
        target = self._extract_target(request)
        spec   = self._complete_spec(request, best_domain, action, implicit, secondary)

        return PreludeOutput(
            raw_input=request,
            target=target,
            action=action,
            domain=best_domain,
            secondary_domains=secondary,
            confidence=detection_conf,
            explicit=request,
            implicit=implicit if implicit else ["no implicit signals detected"],
            spec=spec,
            ambiguity=ambiguity,
            domain_scores=dict(scores),
            detected_lang=lang,
        )

    def _detect_language(self, text: str) -> str:
        words = set(re.findall(r"\w+", text.lower()))
        best_lang, best_count = "en", 0
        for lang, markers in self._LANG_MARKERS.items():
            count = sum(1 for m in markers if m in words)
            if count > best_count:
                best_lang, best_count = lang, count
        return best_lang

    def _detect_action(self, text: str) -> str:
        for action, keywords in [
            ("fix",      ["fix", "repair", "resolve", "debug", "corrigir", "correggere", "arreglar", "corriger"]),
            ("create",   ["add", "create", "build", "implement", "adicionar", "aggiungere", "añadir", "ajouter"]),
            ("refactor", ["refactor", "clean", "reorganize", "refatorar", "rifattorizzare", "refactorizar"]),
            ("deploy",   ["deploy", "release", "publish", "publicar", "pubblicare"]),
            ("analyze",  ["analyse", "analyze", "review", "audit", "analize", "analizar", "analyser"]),
            ("explain",  ["explain", "what", "why", "how", "explicar", "spiegare", "explicar", "expliquer"]),
            ("improve",  ["improve", "upgrade", "enhance", "better", "melhorar", "migliorare", "mejorar", "améliorer"]),
        ]:
            if any(kw in text for kw in keywords):
                return action
        return "execute"

    def _extract_target(self, request: str) -> str:
        filler = r"\b(please|can you|could you|i want|i need|let's|let me|try to)\b"
        result = re.sub(filler, "", request, flags=re.IGNORECASE).strip()
        return result if len(result) > 3 else request

    def _complete_spec(
        self, req: str, domain: str, action: str,
        implicit: List[str], secondary: List[str],
    ) -> str:
        parts = [f"[{action.upper()} / {domain.upper()}] {req}"]
        if secondary:
            parts.append(f"Also involves: {', '.join(secondary).upper()}")
        if implicit and implicit != ["no implicit signals detected"]:
            parts.append(f"Implicit: {'; '.join(implicit[:2])}")
        return " | ".join(parts)
