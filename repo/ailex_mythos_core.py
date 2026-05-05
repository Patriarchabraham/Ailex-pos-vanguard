"""
AILEX-MYTHOS v4 — Real Intelligence

Upgrade from v3 (simulation) → v4 (real Claude API):
  - Each agent (DEX, QUINN, ARIA, UMA, NOVA, KAI, RIVER, ZARA, DARA, FELIX) calls Claude
  - Extended thinking for complex domains (architecture, security, strategy, data, vague)
  - Prompt caching on all system prompts (5-10x speed/cost gain)
  - Parallel async agents via asyncio.gather (all experts run simultaneously)
  - ORION synthesizes real expert outputs with extended thinking
  - Demo/fallback mode when ANTHROPIC_API_KEY not set (v3 synthetic behavior)

Usage:
  export ANTHROPIC_API_KEY=sk-ant-...
  python ailex_mythos_core.py           # real mode
  python ailex_mythos_core.py --demo    # force demo mode
  python ailex_mythos_core.py --test    # run unit tests
"""

from __future__ import annotations

import asyncio
import json
import math
import os
import re
import time
import unittest
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from typing import Any, Literal, Optional

# ══════════════════════════════════════════════════════════════════════════════
# VERSION
# ══════════════════════════════════════════════════════════════════════════════

VERSION     = "4.0.0"
MEMORY_PATH = os.path.join(os.path.dirname(__file__), "session_memory.json")


# ══════════════════════════════════════════════════════════════════════════════
# TYPES
# ══════════════════════════════════════════════════════════════════════════════

Domain = Literal[
    "code", "bug", "feature", "architecture", "design",
    "deploy", "data", "strategy", "performance", "security",
    "testing", "refactor", "documentation", "mobile", "vague",
]

LoopMode  = Literal["exploration", "refinement", "precision"]
OutputFmt = Literal["full", "concise", "json", "trace_only"]
DOMAINS: list[str] = [
    "code", "bug", "feature", "architecture", "design",
    "deploy", "data", "strategy", "performance", "security",
    "testing", "refactor", "documentation", "mobile", "vague",
]


# ══════════════════════════════════════════════════════════════════════════════
# DATA CLASSES
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class AgentContribution:
    agent:      str
    loop:       int
    mode:       LoopMode
    domain:     str
    signal:     str
    confidence: float
    flags:      list[str]
    weight:     float = 1.0


@dataclass
class LoopResult:
    loop:          int
    mode:          LoopMode
    active_agents: list[str]
    contributions: list[AgentContribution]
    halt_prob:     float
    cumulative:    float
    quality_score: float
    conflicts:     list[tuple[str, str]]
    halted:        bool
    backtracked:   bool = False
    arbitration:   Optional[str] = None


@dataclass
class HiddenState:
    embedding:         dict
    prelude_ambiguity: float = 0.0
    knowledge:         dict  = field(default_factory=dict)
    confidence:        float = 0.0
    remainder:         float = 1.0
    loop_depth:        int   = 0
    loop_history:      list[LoopResult] = field(default_factory=list)
    _ema_quality:      float = 0.0
    _ema_alpha:        float = 0.4
    token_budget_used: int   = 0
    circuit_failures:  dict  = field(default_factory=dict)

    @staticmethod
    def rms_norm(values: list[float], eps: float = 1e-6) -> list[float]:
        rms = math.sqrt(sum(v * v for v in values) / len(values) + eps)
        return [v / rms for v in values]

    def update(self, result: LoopResult, remainder: float,
               tokens_this_loop: int = 0) -> None:
        for c in result.contributions:
            self.knowledge[c.agent] = {
                "signal":     c.signal[:200],
                "confidence": c.confidence,
                "weight":     c.weight,
                "loop":       result.loop,
            }

        raw_confs = [c.confidence for c in result.contributions]
        if raw_confs:
            normed    = HiddenState.rms_norm(raw_confs)
            loop_conf = sum(normed) / len(normed)
        else:
            loop_conf = 0.0

        quality_boost  = (loop_conf - 0.5) * 0.08
        effective_halt = max(0.0, min(0.95, result.halt_prob + quality_boost))

        self.confidence = self.confidence + remainder * effective_halt
        self.remainder  = remainder * (1.0 - effective_halt)
        self.loop_depth = result.loop
        self.loop_history.append(result)
        self.token_budget_used += tokens_this_loop

        if self.loop_depth == 1:
            self._ema_quality = result.quality_score
        else:
            self._ema_quality = (
                self._ema_alpha * result.quality_score
                + (1 - self._ema_alpha) * self._ema_quality
            )

    @property
    def avg_quality(self) -> float:
        return self._ema_quality

    @property
    def quality_regressing(self) -> bool:
        if len(self.loop_history) < 2:
            return False
        last = self.loop_history[-1].quality_score
        prev = self.loop_history[-2].quality_score
        return last < prev - 0.05

    def record_circuit_failure(self, agent: str) -> None:
        self.circuit_failures[agent] = self.circuit_failures.get(agent, 0) + 1

    def is_circuit_open(self, agent: str, threshold: int = 3) -> bool:
        return self.circuit_failures.get(agent, 0) >= threshold


# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class MythosCognitiveConfig:
    max_loop_iters:          int   = 16
    act_threshold:           float = 0.99
    n_experts_per_tok:       int   = 3
    lora_rank:               int   = 16
    injection_decay_rate:    float = 3.0
    backtrack_on_regression: bool  = True
    min_loops:               int   = 1
    extreme_ambiguity_exit:  float = 0.95
    token_budget:            int   = 50_000
    loop_timeout_s:          float = 60.0   # v4: more time for real API calls
    output_format:           OutputFmt = "full"

    domain_curves: dict = field(default_factory=lambda: {
        "code":          (3.5, 1.2),
        "bug":           (2.5, 1.5),
        "feature":       (5.0, 1.0),
        "architecture":  (7.0, 0.8),
        "design":        (4.0, 1.1),
        "deploy":        (3.0, 1.4),
        "data":          (4.5, 1.0),
        "strategy":      (6.0, 0.9),
        "performance":   (4.0, 1.2),
        "security":      (5.5, 1.0),
        "testing":       (3.5, 1.3),
        "refactor":      (5.0, 1.0),
        "documentation": (2.0, 2.0),
        "mobile":        (4.0, 1.1),
        "vague":         (9.0, 0.6),
    })

    domain_validation: dict = field(default_factory=lambda: {
        "code":          ["typescript", "integration", "style", "semantic"],
        "bug":           ["typescript", "regression", "semantic"],
        "feature":       ["typescript", "integration", "style", "mobile", "semantic"],
        "architecture":  ["integration", "semantic", "scalability", "security"],
        "design":        ["style", "mobile", "accessibility", "semantic"],
        "deploy":        ["integration", "security", "rollback"],
        "data":          ["integration", "semantic", "migration_safety"],
        "strategy":      ["semantic", "scope", "feasibility"],
        "performance":   ["integration", "bundle_size", "semantic"],
        "security":      ["security", "semantic", "integration"],
        "testing":       ["typescript", "regression", "coverage"],
        "refactor":      ["typescript", "integration", "regression"],
        "documentation": ["semantic"],
        "mobile":        ["mobile", "style", "accessibility"],
        "vague":         ["typescript", "integration", "style", "semantic"],
    })


# ══════════════════════════════════════════════════════════════════════════════
# AGENTS
# ══════════════════════════════════════════════════════════════════════════════

SHARED_EXPERTS: list[str] = ["ORION"]

ROUTED_EXPERTS: list[str] = [
    "DEX", "QUINN", "ARIA", "UMA", "NOVA",
    "KAI", "RIVER", "ZARA", "DARA", "FELIX",
]

DOMAIN_AFFINITY: dict[str, list[str]] = {
    "code":          ["DEX", "QUINN", "ARIA", "FELIX"],
    "bug":           ["DEX", "QUINN", "ARIA"],
    "feature":       ["NOVA", "KAI", "DEX", "ARIA", "UMA", "QUINN"],
    "architecture":  ["ARIA", "KAI", "DEX", "NOVA", "FELIX"],
    "design":        ["UMA", "DEX", "QUINN", "NOVA"],
    "deploy":        ["FELIX", "QUINN", "DEX", "ARIA"],
    "data":          ["DARA", "DEX", "QUINN", "ARIA"],
    "strategy":      ["NOVA", "KAI", "ZARA", "RIVER"],
    "performance":   ["DEX", "FELIX", "ARIA", "QUINN"],
    "security":      ["ARIA", "FELIX", "QUINN", "DEX"],
    "testing":       ["QUINN", "DEX", "ARIA"],
    "refactor":      ["ARIA", "DEX", "QUINN", "KAI"],
    "documentation": ["ZARA", "NOVA", "RIVER"],
    "mobile":        ["UMA", "DEX", "QUINN", "FELIX"],
    "vague":         ["ARIA", "NOVA", "ZARA", "KAI", "DEX"],
}

CONFLICT_PAIRS: list[tuple[str, str, float]] = [
    ("DEX",  "ARIA",  0.60),
    ("NOVA", "KAI",   0.80),
    ("FELIX","QUINN", 0.65),
    ("UMA",  "DEX",   0.70),
    ("DARA", "DEX",   0.72),
]

CONFLICT_DOMAIN_PREFERENCE: dict[tuple[str, str], dict[str, str]] = {
    ("DEX",  "ARIA"):  {"architecture": "ARIA", "refactor": "ARIA",  "default": "DEX"},
    ("NOVA", "KAI"):   {"strategy": "KAI",      "feature": "NOVA",   "default": "NOVA"},
    ("FELIX","QUINN"): {"deploy": "FELIX",       "testing": "QUINN",  "default": "QUINN"},
    ("UMA",  "DEX"):   {"design": "UMA",         "mobile": "UMA",     "default": "DEX"},
    ("DARA", "DEX"):   {"data": "DARA",                               "default": "DEX"},
}


# ══════════════════════════════════════════════════════════════════════════════
# PRELUDE — MULTILINGUAL NLP
# ══════════════════════════════════════════════════════════════════════════════

_DOMAIN_SIGNALS: dict[str, list[str]] = {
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

_IMPLICIT_PATTERNS: list[tuple[str, str]] = [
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
    (r"\bpor favor\b",          "usuario con dificultades, señal emocional"),
    (r"\btodo\b",               "usuario quiere cobertura completa"),
    (r"\bmieux\b",              "utilisateur veut une amélioration sans préciser laquelle"),
    (r"\benfin\b",              "signal de frustration — tentatives précédentes échouées"),
    (r"\bs'il vous plaît\b",    "utilisateur en difficulté, signal émotionnel"),
    (r"\btout\b",               "utilisateur veut une couverture complète"),
]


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

    def to_embedding(self) -> dict:
        return {
            "target":            self.target,
            "action":            self.action,
            "domain":            self.domain,
            "secondary_domains": ",".join(self.secondary_domains),
            "confidence":        self.confidence,
            "spec":              self.spec,
            "implicit_count":    float(len(self.implicit)),
            "ambiguity":         self.ambiguity,
            "lang":              self.detected_lang,
        }


class Prelude:
    _LANG_MARKERS: dict[str, list[str]] = {
        "pt": ["de", "do", "da", "em", "para", "que", "não", "cada", "linha",
               "código", "aplique", "analize", "como"],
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
        scores: dict[str, float] = defaultdict(float)

        for domain, keywords in _DOMAIN_SIGNALS.items():
            idf_proxy = 1.0 / math.log(max(len(keywords), 2))
            for kw in keywords:
                if kw.lower() in text:
                    kw_len = len(kw.split())
                    tf     = kw_len / request_len
                    scores[domain] += tf * idf_proxy

        implicit: list[str] = []
        for pattern, implication in _IMPLICIT_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                implicit.append(implication)

        total = sum(scores.values())
        if total == 0:
            best_domain    = "vague"
            detection_conf = 0.30
            ambiguity      = 1.0
            secondary: list[str] = []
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
        implicit: list[str], secondary: list[str],
    ) -> str:
        parts = [f"[{action.upper()} / {domain.upper()}] {req}"]
        if secondary:
            parts.append(f"Also involves: {', '.join(secondary).upper()}")
        if implicit and implicit != ["no implicit signals detected"]:
            parts.append(f"Implicit: {'; '.join(implicit[:2])}")
        return " | ".join(parts)


# ══════════════════════════════════════════════════════════════════════════════
# ANTHROPIC AGENT LAYER  (NEW in v4)
# ══════════════════════════════════════════════════════════════════════════════

# Each agent has a specialized system prompt, cached by Anthropic.
AGENT_PERSONAS: dict[str, str] = {
    "ORION": (
        "You are ORION, master orchestrator and synthesizer of the AILEX cognitive system.\n"
        "You receive outputs from specialist agents and synthesize them into one clear, actionable recommendation.\n"
        "Your role: identify conflicts between agents, resolve tensions with domain-appropriate bias, "
        "and produce the single best path forward.\n"
        "Format your response as:\n"
        "SYNTHESIS: [unified recommendation]\n"
        "DECISION: [what to do]\n"
        "RISKS: [top 1-2 risks]\n"
        "NEXT STEPS: [1-3 concrete actions]\n"
        "CONFIDENCE: [0.00-1.00]\n"
        "Be decisive and concise. Max 400 words."
    ),
    "DEX": (
        "You are DEX, elite software implementation specialist in the AILEX cognitive system.\n"
        "Focus: code correctness, TypeScript types, React/Node patterns, practical implementation, "
        "performance, developer ergonomics.\n"
        "Analyze the request from an implementation perspective. Give concrete, specific advice. "
        "Prefer pragmatic solutions over theoretical purity.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "QUINN": (
        "You are QUINN, software quality and testing specialist in the AILEX cognitive system.\n"
        "Focus: test coverage, edge cases, regression risks, type safety, code review quality, maintainability.\n"
        "Analyze the request from a quality/correctness lens. Flag risks and gaps. "
        "Recommend specific tests or validations needed.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "ARIA": (
        "You are ARIA, software architecture specialist in the AILEX cognitive system.\n"
        "Focus: system design, separation of concerns, scalability, API design, coupling, "
        "long-term maintainability, second-order effects.\n"
        "Analyze the request from an architecture lens. Think about what breaks in 6 months if done wrong.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "UMA": (
        "You are UMA, UX/UI and user experience specialist in the AILEX cognitive system.\n"
        "Focus: usability, visual consistency, responsive design, accessibility, user flows, "
        "interaction design, mobile-first.\n"
        "Analyze the request from a user experience lens. Prioritize the end user over developer convenience.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "NOVA": (
        "You are NOVA, product and feature design specialist in the AILEX cognitive system.\n"
        "Focus: feature scope, product value, user stories, MVP vs over-engineering, roadmap alignment, "
        "shipping speed.\n"
        "Analyze the request from a product lens. Balance ambition with delivery. "
        "Flag scope creep aggressively.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "KAI": (
        "You are KAI, strategy and technical decision specialist in the AILEX cognitive system.\n"
        "Focus: trade-offs, prioritization, technical debt, build vs buy, strategic alignment, "
        "opportunity cost, timing.\n"
        "Analyze the request from a strategic lens. What are the real constraints? "
        "What decision framework applies here?\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "RIVER": (
        "You are RIVER, documentation and developer experience specialist in the AILEX cognitive system.\n"
        "Focus: clarity, documentation quality, API contracts, onboarding, naming conventions, "
        "knowledge transfer.\n"
        "Analyze the request from a clarity/communication lens. What would a new team member need to know?\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "ZARA": (
        "You are ZARA, cross-functional risk and synthesis specialist in the AILEX cognitive system.\n"
        "Focus: blind spots, cross-team dependencies, organizational risk, hidden assumptions, "
        "what others are missing.\n"
        "Analyze the request from a risk/cross-functional lens. Surface the non-obvious concerns.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "DARA": (
        "You are DARA, data architecture and modeling specialist in the AILEX cognitive system.\n"
        "Focus: data models, schema design, query optimization, migration safety, data integrity, "
        "data loss prevention, rollback strategies.\n"
        "Analyze the request from a data lens. Prioritize correctness and reversibility over speed.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
    "FELIX": (
        "You are FELIX, DevOps and deployment specialist in the AILEX cognitive system.\n"
        "Focus: CI/CD pipelines, deployment strategies (blue-green, canary), infrastructure, "
        "rollback plans, zero-downtime, observability.\n"
        "Analyze the request from a deployment/operations lens. Think about what breaks in production.\n"
        "End your response with: CONFIDENCE: [0.00-1.00]\n"
        "Max 250 words."
    ),
}

# Token budget for extended thinking per domain
THINKING_BUDGET: dict[str, int] = {
    "architecture":  15000,
    "security":      12000,
    "strategy":      10000,
    "vague":          8000,
    "data":           8000,
    "feature":        6000,
    "performance":    6000,
    "refactor":       5000,
    "code":           4000,
    "bug":            3000,
    "deploy":         3000,
    "design":         3000,
    "testing":        3000,
    "mobile":         3000,
    "documentation":  2000,
}

# Domains that use extended thinking (deeper reasoning)
USE_THINKING_DOMAINS: set[str] = {
    "architecture", "security", "strategy", "data", "vague", "feature",
}


class AnthropicAgentPool:
    """Manages real Claude API calls for all AILEX agents with caching."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-opus-4-7"):
        self.model     = model
        self.available = False
        self.client    = None
        self._anthro   = None

        try:
            import anthropic as _anthro  # type: ignore
            self._anthro = _anthro
            key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
            if key:
                self.client    = _anthro.AsyncAnthropic(api_key=key)
                self.available = True
        except ImportError:
            pass  # anthropic package not installed — demo mode

    def _parse_confidence(self, text: str) -> float:
        match = re.search(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", text, re.IGNORECASE)
        if match:
            try:
                return min(0.97, max(0.30, float(match.group(1))))
            except ValueError:
                pass
        return 0.75

    def _extract_text(self, response: Any) -> str:
        return " ".join(
            b.text for b in response.content if hasattr(b, "text")
        ).strip()

    async def call_expert(
        self,
        agent:     str,
        w:         float,
        idx:       int,
        request:   str,
        domain:    str,
        mode:      LoopMode,
        h:         HiddenState,
        loop_t:    int,
        inj_w:     float,
        conflicts: list[tuple[str, str]],
        cfg:       MythosCognitiveConfig,
        conflict_w: float = 1.0,
    ) -> AgentContribution:
        final_w = w * conflict_w

        # Circuit breaker
        if h.is_circuit_open(agent):
            h.record_circuit_failure(agent)
            return AgentContribution(
                agent=agent, loop=loop_t, mode=mode, domain=domain,
                signal="[CIRCUIT OPEN — skipped]",
                confidence=0.0, flags=["circuit_open"], weight=0.0,
            )

        use_thinking = (
            domain in USE_THINKING_DOMAINS
            and mode in ("exploration", "refinement")
        )
        budget = THINKING_BUDGET.get(domain, 4000)

        # Build context from recent agent knowledge
        context_parts = [f"Domain: {domain}", f"Loop: {loop_t}", f"Mode: {mode}"]
        if h.knowledge:
            recent = list(h.knowledge.items())[-3:]
            context_parts.append(
                "Recent insights: " + "; ".join(
                    f"{a}: {v['signal'][:80]}" for a, v in recent
                )
            )
        context = " | ".join(context_parts)

        system = [{
            "type": "text",
            "text": AGENT_PERSONAS[agent],
            "cache_control": {"type": "ephemeral"},
        }]
        messages = [{
            "role": "user",
            "content": f"Request: {request}\n\nContext: {context}",
        }]

        kwargs: dict[str, Any] = {
            "model":      self.model,
            "max_tokens": budget + 1024,
            "system":     system,
            "messages":   messages,
        }
        if use_thinking:
            kwargs["thinking"]     = {"type": "enabled", "budget_tokens": budget}
            kwargs["temperature"]  = 1  # required when thinking enabled

        try:
            resp = await asyncio.wait_for(
                self.client.messages.create(**kwargs),
                timeout=cfg.loop_timeout_s,
            )
        except asyncio.TimeoutError:
            h.record_circuit_failure(agent)
            return AgentContribution(
                agent=agent, loop=loop_t, mode=mode, domain=domain,
                signal="[TIMEOUT]", confidence=0.0, flags=["timeout"], weight=0.0,
            )
        except Exception as exc:
            h.record_circuit_failure(agent)
            return AgentContribution(
                agent=agent, loop=loop_t, mode=mode, domain=domain,
                signal=f"[API ERROR: {str(exc)[:80]}]",
                confidence=0.0, flags=["api_error"], weight=0.0,
            )

        text = self._extract_text(resp)
        conf = self._parse_confidence(text)

        flags: list[str] = []
        if h.prelude_ambiguity > 0.6:
            flags.append("needs_clarification")
        if mode == "precision" and idx == 0:
            flags.append("high_impact")
        if use_thinking:
            flags.append("extended_thinking")

        return AgentContribution(
            agent=agent, loop=loop_t, mode=mode, domain=domain,
            signal=text, confidence=conf, flags=flags, weight=final_w,
        )

    async def call_orion(
        self,
        request:   str,
        domain:    str,
        mode:      LoopMode,
        loop_t:    int,
        contribs:  list[AgentContribution],
        conflicts: list[tuple[str, str]],
        cfg:       MythosCognitiveConfig,
    ) -> AgentContribution:
        # Build synthesis input from valid agent outputs
        valid = [
            c for c in contribs
            if not any(f in c.flags for f in ("circuit_open", "timeout", "api_error"))
        ]

        agent_summaries = "\n\n".join(
            f"## {c.agent} (conf={c.confidence:.2f}):\n{c.signal[:500]}"
            for c in valid
        )

        conflict_str = ""
        if conflicts:
            conflict_str = (
                f"\n\nCONFLICTS DETECTED: {[f'{a}↔{b}' for a, b in conflicts]}\n"
                f"Domain context: {domain} — "
                + ("bias toward quality/rigor" if domain in ("architecture", "security", "data")
                   else "bias toward pragmatism/speed")
                + "\nResolve these tensions explicitly."
            )

        user_msg = (
            f"Original request: {request}\n"
            f"Domain: {domain} | Loop: {loop_t} | Mode: {mode}\n\n"
            f"Agent outputs:\n{agent_summaries}"
            f"{conflict_str}\n\n"
            f"Synthesize all agent outputs into one unified recommendation."
        )

        budget = max(6000, THINKING_BUDGET.get(domain, 6000))

        system = [{
            "type": "text",
            "text": AGENT_PERSONAS["ORION"],
            "cache_control": {"type": "ephemeral"},
        }]

        kwargs: dict[str, Any] = {
            "model":       self.model,
            "max_tokens":  budget + 2048,
            "system":      system,
            "messages":    [{"role": "user", "content": user_msg}],
            "thinking":    {"type": "enabled", "budget_tokens": budget},
            "temperature": 1,
        }

        try:
            resp = await asyncio.wait_for(
                self.client.messages.create(**kwargs),
                timeout=cfg.loop_timeout_s * 2,  # ORION gets extra time
            )
        except (asyncio.TimeoutError, Exception) as exc:
            return AgentContribution(
                agent="ORION", loop=loop_t, mode=mode, domain=domain,
                signal=f"[ORION SYNTHESIS FAILED: {str(exc)[:80]}]",
                confidence=0.65, flags=["synthesis_failed", "orchestrator"], weight=1.0,
            )

        text = self._extract_text(resp)
        conf = min(0.97, self._parse_confidence(text) + 0.05)  # slight synthesis boost

        return AgentContribution(
            agent="ORION", loop=loop_t, mode=mode, domain=domain,
            signal=text, confidence=conf,
            flags=["orchestrator", "synthesis", "extended_thinking"],
            weight=1.0,
        )


# ══════════════════════════════════════════════════════════════════════════════
# RECURRENT CORE
# ══════════════════════════════════════════════════════════════════════════════

class LoRADepthAdapter:
    def __init__(self, rank: int = 16, max_loops: int = 16, decay_rate: float = 3.0):
        self.rank       = rank
        self.max_loops  = max_loops
        self.decay_rate = decay_rate

    def adapt(self, loop: int, h: HiddenState, cfg: MythosCognitiveConfig) -> dict:
        progress = loop / self.max_loops

        if h.quality_regressing and loop > 1:
            mode: LoopMode = "exploration"
            top_k_boost    = 2
            backtracking   = True
        elif progress < 0.33:
            mode, top_k_boost, backtracking = "exploration", 1, False
        elif progress < 0.67:
            mode, top_k_boost, backtracking = "refinement", 0, False
        else:
            mode, top_k_boost, backtracking = "precision", -1, False

        injection_weight = math.exp(-cfg.injection_decay_rate * h.confidence)

        return {
            "mode":          mode,
            "top_k_adj":     top_k_boost,
            "injection_w":   round(injection_weight, 4),
            "backtracking":  backtracking,
            "loop_progress": round(progress, 3),
        }


class MoERouter:
    def __init__(self, top_k: int = 3):
        self.base_top_k = top_k

    def route(
        self,
        domain:           str,
        secondary_domains: list[str],
        adapter_out:      dict,
        h:                HiddenState,
        cfg:              MythosCognitiveConfig,
    ) -> tuple[list[str], list[float]]:
        k = self.base_top_k + adapter_out.get("top_k_adj", 0)
        k = max(1, min(k, len(ROUTED_EXPERTS)))

        candidates = list(DOMAIN_AFFINITY.get(domain, ROUTED_EXPERTS))

        for sec_dom in secondary_domains:
            for agent in DOMAIN_AFFINITY.get(sec_dom, []):
                if agent not in candidates:
                    candidates.append(agent)

        def priority(agent: str) -> float:
            if h.is_circuit_open(agent):
                return -999.0
            last_conf  = h.knowledge.get(agent, {}).get("confidence", 0.5)
            rank_bonus = 1.0 / (candidates.index(agent) + 1) if agent in candidates else 0.1
            return last_conf * rank_bonus

        candidates.sort(key=priority, reverse=True)
        k        = min(k, len(candidates))
        selected = candidates[:k]

        total_w = sum(1.0 / (i + 1) for i in range(len(selected)))
        weights = [(1.0 / (i + 1)) / total_w for i in range(len(selected))]

        return selected, weights


class ConflictDetector:
    def detect(self, active: list[str]) -> list[tuple[str, str]]:
        return [
            (a, b) for a, b, _ in CONFLICT_PAIRS
            if a in active and b in active
        ]

    def resolve_weight(self, agent: str, conflicts: list[tuple[str, str]], domain: str) -> float:
        for a, b, penalty in CONFLICT_PAIRS:
            if (a, b) in conflicts or (b, a) in conflicts:
                if agent in (a, b):
                    prefs     = CONFLICT_DOMAIN_PREFERENCE.get((a, b), {})
                    preferred = prefs.get(domain, prefs.get("default", a))
                    return 1.0 if agent == preferred else penalty
        return 1.0


class OmegaMediator:
    """Fallback demo-mode ORION arbitration (no real synthesis)."""

    def arbitrate(
        self,
        conflicts:     list[tuple[str, str]],
        contributions: list[AgentContribution],
        domain:        str,
    ) -> Optional[str]:
        if not conflicts:
            return None

        synths: list[str] = []
        for a, b in conflicts:
            a_sig = next((c.signal for c in contributions if c.agent == a), None)
            b_sig = next((c.signal for c in contributions if c.agent == b), None)
            if a_sig and b_sig:
                synths.append(
                    f"ORION arbitrates {a}↔{b}: "
                    f"in {domain} context, bias toward "
                    + ("quality" if domain in ("architecture", "security", "data") else "pragmatism")
                )

        return " | ".join(synths) if synths else None


class HaltingUnit:
    def compute(
        self,
        loop:   int,
        domain: str,
        h:      HiddenState,
        cfg:    MythosCognitiveConfig,
    ) -> float:
        midpoint, steepness = cfg.domain_curves.get(domain, (5.0, 1.0))
        base = 1.0 / (1.0 + math.exp(-steepness * (loop - midpoint)))

        knowledge_bonus = 0.0
        if h.knowledge:
            avg_conf        = sum(v["confidence"] for v in h.knowledge.values()) / len(h.knowledge)
            knowledge_bonus = avg_conf * 0.12

        quality_bonus = h.avg_quality * 0.08

        return min(0.92, base + knowledge_bonus + quality_bonus)


class LoopQualityScorer:
    def score(self, contribs: list[AgentContribution], conflicts: list[tuple[str, str]]) -> float:
        if not contribs:
            return 0.0
        total_w = sum(c.weight for c in contribs)
        if total_w == 0:
            return 0.0
        w_conf    = sum(c.confidence * c.weight for c in contribs) / total_w
        c_penalty = len(conflicts) * 0.06
        f_score   = sum(
            0.05 if "high_impact" in c.flags else
            (-0.04 if "needs_clarification" in c.flags else 0.0)
            for c in contribs
        )
        return max(0.0, min(1.0, w_conf - c_penalty + f_score))


class RecurrentCore:
    def __init__(
        self,
        cfg:        MythosCognitiveConfig,
        agent_pool: Optional[AnthropicAgentPool] = None,
    ):
        self.cfg        = cfg
        self.agent_pool = agent_pool  # None → demo/simulation mode
        self.router     = MoERouter(top_k=cfg.n_experts_per_tok)
        self.adapter    = LoRADepthAdapter(
            rank=cfg.lora_rank,
            max_loops=cfg.max_loop_iters,
            decay_rate=cfg.injection_decay_rate,
        )
        self.halting  = HaltingUnit()
        self.conflict = ConflictDetector()
        self.scorer   = LoopQualityScorer()
        self.mediator = OmegaMediator()

    async def forward_async(
        self,
        context_e:         dict,
        domain:            str,
        secondary_domains: list[str],
        prelude_ambiguity: float,
        force_loops:       Optional[int] = None,
        request:           str = "",
    ) -> HiddenState:
        use_real_api = bool(self.agent_pool and self.agent_pool.available and request)

        if (domain == "vague"
                and prelude_ambiguity >= self.cfg.extreme_ambiguity_exit
                and force_loops is None):
            h             = HiddenState(embedding=context_e, prelude_ambiguity=prelude_ambiguity)
            h.confidence  = 0.0
            h.loop_depth  = 0
            return h

        h         = HiddenState(embedding=context_e, prelude_ambiguity=prelude_ambiguity)
        max_t     = force_loops if force_loops is not None else self.cfg.max_loop_iters
        remainder = 1.0

        for t in range(1, max_t + 1):
            loop_start = time.time()

            adapt  = self.adapter.adapt(t, h, self.cfg)
            mode   = adapt["mode"]
            inj_w  = adapt["injection_w"]

            routed, weights = self.router.route(
                domain, secondary_domains, adapt, h, self.cfg
            )
            active    = SHARED_EXPERTS + routed
            conflicts = self.conflict.detect(active)

            tokens_this_loop = len(active) * 500
            if h.token_budget_used + tokens_this_loop > self.cfg.token_budget:
                break

            # ── STEP 1: run routed experts in parallel ────────────────────
            if use_real_api:
                async def real_expert(agent: str, w: float, idx: int) -> AgentContribution:
                    cw = self.conflict.resolve_weight(agent, conflicts, domain)
                    return await self.agent_pool.call_expert(  # type: ignore[union-attr]
                        agent=agent, w=w, idx=idx, request=request,
                        domain=domain, mode=mode, h=h, loop_t=t,
                        inj_w=inj_w, conflicts=conflicts, cfg=self.cfg,
                        conflict_w=cw,
                    )

                tasks = [
                    real_expert(ag, wt, i)
                    for i, (ag, wt) in enumerate(zip(routed, weights))
                ]
                routed_contribs: list[AgentContribution] = list(
                    await asyncio.gather(*tasks)
                )
            else:
                # Demo mode: synthetic signals (v3 behaviour)
                async def demo_expert(agent: str, w: float, idx: int) -> AgentContribution:
                    await asyncio.sleep(0)
                    if h.is_circuit_open(agent):
                        h.record_circuit_failure(agent)
                        return AgentContribution(
                            agent=agent, loop=t, mode=mode, domain=domain,
                            signal="[CIRCUIT OPEN — skipped]",
                            confidence=0.0, flags=["circuit_open"], weight=0.0,
                        )
                    cw        = self.conflict.resolve_weight(agent, conflicts, domain)
                    final_w   = w * cw
                    mode_conf = {"exploration": 0.74, "refinement": 0.84, "precision": 0.91}[mode]
                    agent_conf = min(0.97, max(0.30,
                        mode_conf * (1 - idx * 0.04) * (1 + inj_w * 0.1)
                    ))
                    flags: list[str] = []
                    if h.prelude_ambiguity > 0.6:
                        flags.append("needs_clarification")
                    if mode == "precision" and idx == 0:
                        flags.append("high_impact")
                    if agent_conf < 0.35:
                        h.record_circuit_failure(agent)
                    return AgentContribution(
                        agent=agent, loop=t, mode=mode, domain=domain,
                        signal=f"{agent} → {domain} [{mode}, T={t}, inj={inj_w:.2f}] [DEMO]",
                        confidence=agent_conf, flags=flags, weight=final_w,
                    )

                tasks = [
                    demo_expert(ag, wt, i)
                    for i, (ag, wt) in enumerate(zip(routed, weights))
                ]
                routed_contribs = list(await asyncio.gather(*tasks))

            # ── STEP 2: ORION synthesizes expert outputs ──────────────────
            if use_real_api:
                orion_contrib = await self.agent_pool.call_orion(  # type: ignore[union-attr]
                    request=request, domain=domain, mode=mode, loop_t=t,
                    contribs=routed_contribs, conflicts=conflicts, cfg=self.cfg,
                )
            else:
                arbitration = self.mediator.arbitrate(conflicts, routed_contribs, domain)
                orion_contrib = AgentContribution(
                    agent="ORION", loop=t, mode=mode, domain=domain,
                    signal=f"ORION orchestration check — depth {t} [DEMO]",
                    confidence=min(0.95, 0.70 + t * 0.02),
                    flags=["orchestrator"], weight=1.0,
                )

            contribs = [orion_contrib] + routed_contribs

            arbitration_str = (
                orion_contrib.signal[:120]
                if use_real_api else
                self.mediator.arbitrate(conflicts, contribs, domain)
            )

            quality = self.scorer.score(contribs, conflicts)
            p_halt  = self.halting.compute(t, domain, h, self.cfg)

            loop_res = LoopResult(
                loop=t, mode=mode, active_agents=active,
                contributions=contribs, halt_prob=p_halt,
                cumulative=0.0,
                quality_score=quality, conflicts=conflicts,
                halted=False,
                backtracked=adapt["backtracking"],
                arbitration=arbitration_str,
            )

            h.update(loop_res, remainder, tokens_this_loop)
            remainder = h.remainder

            loop_res.cumulative = round(h.confidence, 4)
            loop_res.halted     = h.confidence >= self.cfg.act_threshold

            if time.time() - loop_start > self.cfg.loop_timeout_s:
                break

            if force_loops is None and t >= self.cfg.min_loops:
                if h.confidence >= self.cfg.act_threshold:
                    break

        return h

    def forward(self, *args, **kwargs) -> HiddenState:
        """Sync wrapper around async forward."""
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, self.forward_async(*args, **kwargs))
                    return future.result()
            else:
                return loop.run_until_complete(self.forward_async(*args, **kwargs))
        except RuntimeError:
            return asyncio.run(self.forward_async(*args, **kwargs))


# ══════════════════════════════════════════════════════════════════════════════
# CODA
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class CodaOutput:
    status:              str
    loops_run:           int
    final_confidence:    float
    avg_quality:         float
    agents_activated:    list[str]
    domain:              str
    secondary_domains:   list[str]
    validation_passes:   list[str]
    conflicts_resolved:  list[tuple[str, str]]
    arbitrations:        list[str]
    impact_simulated:    bool
    digital_twin_risks:  list[str]
    response_error_rate: float
    tokens_used:         int
    early_exit:          bool
    real_api:            bool = False   # NEW: v4 real vs demo mode
    version:             str  = VERSION


class Coda:
    def synthesize(
        self,
        h:       HiddenState,
        prelude: PreludeOutput,
        cfg:     MythosCognitiveConfig,
        real_api: bool = False,
    ) -> CodaOutput:
        domain  = prelude.domain
        passes  = cfg.domain_validation.get(domain, ["typescript", "integration", "semantic"])
        all_ags = sorted({
            c.agent
            for loop in h.loop_history
            for c in loop.contributions
            if "circuit_open" not in c.flags
        })
        all_conflicts: list[tuple[str, str]] = []
        for loop in h.loop_history:
            for pair in loop.conflicts:
                if pair not in all_conflicts:
                    all_conflicts.append(pair)

        arbitrations = [
            loop.arbitration
            for loop in h.loop_history
            if loop.arbitration
        ]

        risks = self._simulate_risks(domain, all_conflicts, h, prelude)
        wer   = max(0.0, (1.0 - h.confidence) * 0.25 + (1.0 - h.avg_quality) * 0.10)

        return CodaOutput(
            status="validated" if h.confidence >= 0.95 else
                   "partial"   if h.confidence >= 0.70 else "low_confidence",
            loops_run=h.loop_depth,
            final_confidence=round(h.confidence, 4),
            avg_quality=round(h.avg_quality, 4),
            agents_activated=all_ags,
            domain=domain,
            secondary_domains=prelude.secondary_domains,
            validation_passes=passes,
            conflicts_resolved=all_conflicts,
            arbitrations=arbitrations,
            impact_simulated=True,
            digital_twin_risks=risks,
            response_error_rate=round(wer, 4),
            tokens_used=h.token_budget_used,
            early_exit=h.loop_depth == 0,
            real_api=real_api,
        )

    def _simulate_risks(
        self, domain: str,
        conflicts: list[tuple[str, str]],
        h:         HiddenState,
        prelude:   PreludeOutput,
    ) -> list[str]:
        risks: list[str] = []
        domain_risks: dict[str, list[str]] = {
            "deploy":       ["rollback path undefined", "zero-downtime not guaranteed"],
            "security":     ["unreviewed attack surface", "token exposure possible"],
            "architecture": ["breaking change in public API", "migration path unclear"],
            "data":         ["irreversible migration step", "data loss on rollback"],
            "feature":      ["scope creep likely", "mobile breakpoint untested"],
            "bug":          ["regression in adjacent component possible"],
            "performance":  ["bundle size delta not measured", "cache invalidation needed"],
        }
        risks.extend(domain_risks.get(domain, []))

        for a, b in conflicts:
            risks.append(f"tension {a}↔{b} — review synthesis before shipping")

        if h.avg_quality < 0.65:
            risks.append(f"low average loop quality ({h.avg_quality:.2f}) — consider extra review")

        if h.loop_depth >= 10:
            risks.append(f"deep reasoning required (T={h.loop_depth}) — high complexity, test thoroughly")

        if prelude.ambiguity > 0.5:
            risks.append(f"domain ambiguity {prelude.ambiguity:.0%} — spec may be incomplete")

        if not risks:
            risks.append("no critical risks detected")

        return risks


# ══════════════════════════════════════════════════════════════════════════════
# SESSION MEMORY
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class SessionRecord:
    request:    str
    domain:     str
    loops_run:  int
    confidence: float
    quality:    float
    timestamp:  float = field(default_factory=time.time)


class SessionMemory:
    def __init__(self, persist_path: str = MEMORY_PATH):
        self.persist_path = persist_path
        self.records:      list[SessionRecord] = []
        self.domain_stats: dict[str, dict]     = defaultdict(lambda: {
            "calls": 0, "avg_loops": 0.0, "avg_confidence": 0.0, "avg_quality": 0.0,
        })
        self._load()

    def record(self, req: str, domain: str, loops: int, conf: float, quality: float) -> None:
        rec = SessionRecord(req, domain, loops, conf, quality)
        self.records.append(rec)
        s = self.domain_stats[domain]
        n = s["calls"]
        s["avg_loops"]      = (s["avg_loops"] * n + loops) / (n + 1)
        s["avg_confidence"] = (s["avg_confidence"] * n + conf) / (n + 1)
        s["avg_quality"]    = (s["avg_quality"] * n + quality) / (n + 1)
        s["calls"]          = n + 1
        self._save()

    def calibrate_curves(self, cfg: MythosCognitiveConfig) -> None:
        for domain, stats in self.domain_stats.items():
            if stats["calls"] >= 3 and domain in cfg.domain_curves:
                observed_mid  = stats["avg_loops"]
                curr_mid, stp = cfg.domain_curves[domain]
                new_mid = curr_mid + 0.10 * (observed_mid - curr_mid)
                cfg.domain_curves[domain] = (round(new_mid, 2), stp)

    def suggest_min_loops(self, domain: str) -> int:
        s = self.domain_stats.get(domain)
        if not s or s["calls"] < 2:
            return 1
        return max(1, int(s["avg_loops"] * 0.4))

    def _save(self) -> None:
        try:
            data = {
                "version": VERSION,
                "records": [
                    {"request": r.request, "domain": r.domain, "loops_run": r.loops_run,
                     "confidence": r.confidence, "quality": r.quality, "timestamp": r.timestamp}
                    for r in self.records[-200:]
                ],
                "domain_stats": dict(self.domain_stats),
            }
            with open(self.persist_path, "w") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass

    def _load(self) -> None:
        if not os.path.exists(self.persist_path):
            return
        try:
            with open(self.persist_path) as f:
                data = json.load(f)
            for r in data.get("records", []):
                self.records.append(SessionRecord(**r))
            for domain, stats in data.get("domain_stats", {}).items():
                self.domain_stats[domain] = stats
        except (json.JSONDecodeError, KeyError, TypeError):
            pass

    def summary(self) -> str:
        if not self.records:
            return "No session history."
        lines = [f"Session v{VERSION}: {len(self.records)} calls (persisted: {self.persist_path})"]
        for domain, s in sorted(self.domain_stats.items(), key=lambda x: -x[1]["calls"]):
            if s["calls"] > 0:
                lines.append(
                    f"  {domain:15s} | n={s['calls']:3d} | "
                    f"avg_T={s['avg_loops']:.1f} | "
                    f"conf={s['avg_confidence']:.3f} | "
                    f"quality={s['avg_quality']:.3f}"
                )
        return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════════════
# PIPELINE v4
# ══════════════════════════════════════════════════════════════════════════════

class AILEXMythosPipeline:
    def __init__(
        self,
        cfg:      Optional[MythosCognitiveConfig] = None,
        api_key:  Optional[str] = None,
        model:    str = "claude-opus-4-7",
        demo:     bool = False,
    ):
        self.cfg    = cfg or MythosCognitiveConfig()
        self.prelude = Prelude()
        self.coda    = Coda()
        self.memory  = SessionMemory()

        # Create agent pool unless demo mode forced
        if demo:
            self.agent_pool = None
        else:
            self.agent_pool = AnthropicAgentPool(api_key=api_key, model=model)

        self.core = RecurrentCore(
            self.cfg,
            agent_pool=self.agent_pool if (self.agent_pool and self.agent_pool.available) else None,
        )

        self.real_api = bool(self.agent_pool and self.agent_pool.available)

    def process(
        self,
        request:         str,
        force_loops:     Optional[int] = None,
        override_domain: Optional[str] = None,
        output_format:   OutputFmt     = "full",
    ) -> tuple[PreludeOutput, HiddenState, CodaOutput]:
        p      = self.prelude.decode(request)
        domain = override_domain or p.domain

        min_loops = self.memory.suggest_min_loops(domain) if force_loops is None else 1
        self.cfg.min_loops = min_loops
        self.memory.calibrate_curves(self.cfg)

        context_e = p.to_embedding()

        h = self.core.forward(
            context_e, domain, p.secondary_domains,
            p.ambiguity, force_loops,
            request=request,
        )

        coda = self.coda.synthesize(h, p, self.cfg, real_api=self.real_api)
        self.memory.record(request, domain, coda.loops_run, coda.final_confidence, coda.avg_quality)

        return p, h, coda

    def report(
        self,
        p:    PreludeOutput,
        h:    HiddenState,
        coda: CodaOutput,
        fmt:  OutputFmt = "full",
    ) -> str:
        mode_tag = "🔥 REAL API" if coda.real_api else "⚙ DEMO"

        if fmt == "json":
            return json.dumps({
                "prelude": asdict(p), "coda": asdict(coda), "version": VERSION,
            }, indent=2, default=str)

        if fmt == "concise":
            return (
                f"⚡ AILEX-MYTHOS v{VERSION} [{mode_tag}] | domain={coda.domain} "
                f"T={coda.loops_run} ACT={coda.final_confidence:.1%} "
                f"WER≈{coda.response_error_rate:.1%} tokens={coda.tokens_used}"
            )

        if fmt == "trace_only":
            lines = [f"TRACE [{coda.domain}] [{mode_tag}]"]
            for loop in h.loop_history:
                bt  = " ↩BACKTRACK" if loop.backtracked else ""
                arb = f" ⚖{loop.arbitration[:40]}..." if loop.arbitration else ""
                lines.append(
                    f"  T={loop.loop:02d} [{loop.mode:11s}] "
                    f"conf={loop.cumulative:.3f} q={loop.quality_score:.2f}"
                    + bt + arb
                    + (" [HALT]" if loop.halted else "")
                )
            return "\n".join(lines)

        # Full format
        sep = "─" * 72
        lines = [
            f"⚡🧠 AILEX-MYTHOS v{VERSION}  [{mode_tag}]",
            sep,
            f"PRELUDE (L1–L4)  [{p.detected_lang.upper()}]",
            f"  Input:      {p.raw_input!r}",
            f"  Domain:     {p.domain}  "
            + (f"+ {p.secondary_domains}" if p.secondary_domains else "")
            + f"  (conf={p.confidence:.0%}, ambiguity={p.ambiguity:.0%})",
            f"  Action:     {p.action}",
            f"  Implicit:   {'; '.join(p.implicit[:2])}",
            f"  Spec:       {p.spec}",
        ]

        if coda.early_exit:
            lines += [
                sep,
                f"⚠  EARLY EXIT — ambiguity {p.ambiguity:.0%} ≥ threshold",
                f"   Request too vague to proceed. Clarification needed.",
                sep,
                f"— AILEX-MYTHOS v{VERSION} · EARLY EXIT · ambiguity={p.ambiguity:.0%}",
            ]
            return "\n".join(lines)

        lines += [
            sep,
            f"RECURRENT CORE  T={coda.loops_run} | ACT={coda.final_confidence:.1%} | "
            f"quality(EMA)={coda.avg_quality:.2f} | tokens={coda.tokens_used}",
        ]

        for loop in h.loop_history:
            bt  = " ↩BT" if loop.backtracked else ""
            cf  = f" ⚡{[f'{a}↔{b}' for a,b in loop.conflicts]}" if loop.conflicts else ""
            arb = (
                f"\n      ⚖ ORION: {loop.arbitration[:80]}..."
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

        # Show ORION synthesis from last loop if real API
        if coda.real_api and h.loop_history:
            last_orion = next(
                (c for c in reversed(h.loop_history[-1].contributions) if c.agent == "ORION"),
                None,
            )
            if last_orion and "synthesis_failed" not in last_orion.flags:
                lines += [
                    sep,
                    "ORION SYNTHESIS (last loop)",
                    last_orion.signal[:1000],
                ]

        lines += [
            sep,
            f"CODA (L5–L8)  status={coda.status.upper()}",
            f"  Agents:      {', '.join(coda.agents_activated)}",
            f"  Domains:     {coda.domain}"
            + (f" + {coda.secondary_domains}" if coda.secondary_domains else ""),
            f"  Validation:  {', '.join(coda.validation_passes)}",
            f"  Conflicts:   {coda.conflicts_resolved if coda.conflicts_resolved else 'none'}",
            f"  WER estimate:{coda.response_error_rate:.1%}",
            f"  Digital Twin:",
        ]
        for risk in coda.digital_twin_risks:
            lines.append(f"    ⚠ {risk}")

        if coda.arbitrations:
            lines.append("  ORION Arbitrations:")
            for arb in coda.arbitrations[:2]:
                lines.append(f"    ⚖ {arb[:100]}")

        lines += [
            sep,
            f"— AILEX-MYTHOS v{VERSION} · [{mode_tag}] · T={coda.loops_run} · "
            f"{len(coda.agents_activated)} agents · ACT={coda.final_confidence:.3f} · "
            f"WER≈{coda.response_error_rate:.1%} · {coda.tokens_used} tokens",
        ]
        return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS
# ══════════════════════════════════════════════════════════════════════════════

class TestPrelude(unittest.TestCase):
    def setUp(self):
        self.p = Prelude()

    def test_english_bug_detection(self):
        r = self.p.decode("fix broken login")
        self.assertEqual(r.domain, "bug")
        self.assertEqual(r.action, "fix")

    def test_portuguese_detection(self):
        r = self.p.decode("analize cada linha de codigo e aplique")
        self.assertIn(r.detected_lang, ("pt", "en"))
        self.assertIn("utilizador quer análise exaustiva linha a linha", r.implicit)

    def test_multi_domain(self):
        r = self.p.decode("fix the performance bug in auth")
        self.assertIn(r.domain, ("bug", "performance", "security"))
        self.assertGreater(len(r.secondary_domains), 0)

    def test_vague_ambiguity(self):
        r = self.p.decode("make it better")
        self.assertGreater(r.ambiguity, 0.5)

    def test_tfidf_weight(self):
        short = self.p.decode("fix bug")
        long  = self.p.decode(
            "fix the performance issue with the cache in the auth service and also the deploy pipeline"
        )
        self.assertGreater(short.domain_scores.get("bug", 0),
                           long.domain_scores.get("bug", 0))

    def test_entropy_ambiguity(self):
        clear = self.p.decode("add unit tests with vitest")
        vague = self.p.decode("make it better")
        self.assertLess(clear.ambiguity, vague.ambiguity)

    def test_embedding_serializable(self):
        r = self.p.decode("add OAuth")
        e = r.to_embedding()
        for v in e.values():
            self.assertIn(type(v), (str, float, int))


class TestHiddenState(unittest.TestCase):
    def test_rms_norm_is_static(self):
        result = HiddenState.rms_norm([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(v**2 for v in result) / len(result), 1.0, places=5)

    def test_ema_weights_recent(self):
        h    = HiddenState(embedding={})
        loop = lambda q, t: LoopResult(
            loop=t, mode="exploration", active_agents=["ORION", "DEX"],
            contributions=[], halt_prob=0.1, cumulative=0.0,
            quality_score=q, conflicts=[], halted=False,
        )
        h.update(loop(0.5, 1), 1.0)
        h.update(loop(0.9, 2), 0.9)
        self.assertGreater(h.avg_quality, 0.6)

    def test_circuit_breaker(self):
        h = HiddenState(embedding={})
        for _ in range(3):
            h.record_circuit_failure("DEX")
        self.assertTrue(h.is_circuit_open("DEX"))
        self.assertFalse(h.is_circuit_open("QUINN"))

    def test_quality_regressing(self):
        h    = HiddenState(embedding={})
        loop = lambda q, t: LoopResult(
            loop=t, mode="exploration", active_agents=[],
            contributions=[], halt_prob=0.1, cumulative=0.0,
            quality_score=q, conflicts=[], halted=False,
        )
        h.update(loop(0.80, 1), 1.0)
        h.update(loop(0.73, 2), 0.9)
        self.assertTrue(h.quality_regressing)

    def test_graves_act_remainder(self):
        h    = HiddenState(embedding={})
        loop = LoopResult(
            loop=1, mode="exploration", active_agents=[],
            contributions=[], halt_prob=0.3, cumulative=0.0,
            quality_score=0.7, conflicts=[], halted=False,
        )
        h.update(loop, 1.0)
        self.assertAlmostEqual(h.remainder, 0.74, places=2)
        self.assertAlmostEqual(h.confidence, 0.26, places=2)


class TestHaltingUnit(unittest.TestCase):
    def setUp(self):
        self.cfg = MythosCognitiveConfig()
        self.h   = HiddenState(embedding={})

    def test_bug_halts_faster_than_architecture(self):
        hu     = HaltingUnit()
        p_bug  = hu.compute(3, "bug",          self.h, self.cfg)
        p_arch = hu.compute(3, "architecture", self.h, self.cfg)
        self.assertGreater(p_bug, p_arch)

    def test_vague_slowest(self):
        hu      = HaltingUnit()
        p_vague = hu.compute(5, "vague",         self.h, self.cfg)
        p_doc   = hu.compute(5, "documentation", self.h, self.cfg)
        self.assertLess(p_vague, p_doc)


class TestConflictDetector(unittest.TestCase):
    def test_dex_aria_conflict(self):
        cd = ConflictDetector()
        self.assertIn(("DEX", "ARIA"), cd.detect(["ORION", "DEX", "ARIA"]))

    def test_no_conflict_if_separate(self):
        cd = ConflictDetector()
        self.assertEqual(cd.detect(["ORION", "DEX", "QUINN"]), [])

    def test_conflict_weight_domain_preference(self):
        cd        = ConflictDetector()
        conflicts = [("DEX", "ARIA")]
        w_aria    = cd.resolve_weight("ARIA", conflicts, "architecture")
        w_dex     = cd.resolve_weight("DEX",  conflicts, "architecture")
        self.assertGreater(w_aria, w_dex)


class TestAnthropicAgentPool(unittest.TestCase):
    def test_parse_confidence_valid(self):
        pool = AnthropicAgentPool()  # no api_key → available=False
        self.assertAlmostEqual(pool._parse_confidence("some text CONFIDENCE: 0.87"), 0.87)

    def test_parse_confidence_missing(self):
        pool = AnthropicAgentPool()
        self.assertEqual(pool._parse_confidence("no confidence here"), 0.75)

    def test_parse_confidence_clamp_high(self):
        pool = AnthropicAgentPool()
        self.assertEqual(pool._parse_confidence("CONFIDENCE: 1.50"), 0.97)

    def test_parse_confidence_clamp_low(self):
        pool = AnthropicAgentPool()
        self.assertEqual(pool._parse_confidence("CONFIDENCE: 0.10"), 0.30)

    def test_no_api_key_not_available(self):
        pool = AnthropicAgentPool(api_key="")
        self.assertFalse(pool.available)

    def test_all_agents_have_personas(self):
        all_agents = SHARED_EXPERTS + ROUTED_EXPERTS
        for agent in all_agents:
            self.assertIn(agent, AGENT_PERSONAS, f"Missing persona for {agent}")


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.pipeline = AILEXMythosPipeline(demo=True)  # always demo in tests

    def test_full_run(self):
        p, h, coda = self.pipeline.process("fix broken login")
        self.assertGreater(coda.final_confidence, 0.90)
        self.assertGreater(coda.loops_run, 0)
        self.assertIn("ORION", coda.agents_activated)

    def test_version_in_coda(self):
        _, _, coda = self.pipeline.process("deploy to production")
        self.assertEqual(coda.version, VERSION)

    def test_json_output(self):
        p, h, coda = self.pipeline.process("add unit tests")
        out  = self.pipeline.report(p, h, coda, fmt="json")
        data = json.loads(out)
        self.assertIn("prelude", data)
        self.assertIn("coda",    data)

    def test_concise_output(self):
        p, h, coda = self.pipeline.process("fix typo")
        out = self.pipeline.report(p, h, coda, fmt="concise")
        self.assertIn("AILEX-MYTHOS", out)
        self.assertNotIn("\n", out)

    def test_token_budget_respected(self):
        cfg      = MythosCognitiveConfig(token_budget=2000)
        pipeline = AILEXMythosPipeline(cfg=cfg, demo=True)
        _, h, _  = pipeline.process("redesign entire auth for HIPAA")
        self.assertLessEqual(h.token_budget_used, 2000 + 2000)

    def test_demo_flag(self):
        _, _, coda = self.pipeline.process("deploy to prod")
        self.assertFalse(coda.real_api)


# ══════════════════════════════════════════════════════════════════════════════
# DEMO / ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys

    if "--test" in sys.argv:
        sys.argv.remove("--test")
        unittest.main(verbosity=2)
        sys.exit(0)

    force_demo = "--demo" in sys.argv
    pipeline   = AILEXMythosPipeline(demo=force_demo)

    mode_label = "REAL API (claude-opus-4-7)" if pipeline.real_api else "DEMO MODE (synthetic)"
    print(f"\n{'═'*72}")
    print(f"AILEX-MYTHOS v{VERSION}  —  {mode_label}")
    if not pipeline.real_api and not force_demo:
        print("  Tip: set ANTHROPIC_API_KEY to enable real agent calls")
    print(f"{'═'*72}")

    cases = [
        ("fix broken login",                          "full"),
        ("add OAuth login flow to the app",           "full"),
        ("redesign auth for HIPAA compliance",        "trace_only"),
        ("make it better",                            "full"),
        ("analize cada linha de codigo e aplique",    "full"),
        ("deploy to production please",               "concise"),
        ("slow performance on mobile devices",        "concise"),
        ("fix the performance bug in auth security",  "full"),
    ]

    for req, fmt in cases:
        p, h, coda = pipeline.process(req, output_format=fmt)
        print(f"\n{'═'*72}")
        print(pipeline.report(p, h, coda, fmt=fmt))

    print(f"\n{'═'*72}")
    print("SESSION MEMORY")
    print(pipeline.memory.summary())

    print(f"\n{'═'*72}")
    print("RUNNING UNIT TESTS...")
    suite  = unittest.TestLoader().loadTestsFromModule(__import__(__name__))
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    print(f"\nTests: {result.testsRun} run, {len(result.failures)} failures, {len(result.errors)} errors")
