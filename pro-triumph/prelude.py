"""
AILEX v6.0 — Prelude Intent Decoder
=====================================

Ultra-premium NLP intent decoding with multi-language support
and context-aware interpretation.
"""

import re
from dataclasses import dataclass
from typing import Optional, List, Dict, Tuple
from enum import Enum

from .types import IntentType, Domain

# =============================================================================
# INTENT PATTERNS — Multi-Language (EN + PT + ES + FR)
# =============================================================================

INTENT_PATTERNS: Dict[IntentType, List[str]] = {
    IntentType.IMPLEMENT: [
        r"\b(build|create|make|implement|develop|generate|code|write)\b",
        r"\b(construir|criar|fazer|implementar|desenvolver|gerar|codificar)\b",
        r"\b(construir|crear|hacer|implementar|desarrollar|generar|codificar)\b",
        r"\b(construire|cr[eé]er|faire|impl[eé]menter|d[eé]velopper)\b",
    ],
    IntentType.ANALYZE: [
        r"\b(analyze|analysis|review|examine|inspect|audit)\b",
        r"\b(analisar|an[áa]lise|revisar|examinar|inspecionar|auditar)\b",
        r"\b(analizar|an[áa]lisis|revisar|examinar|inspeccionar|auditar)\b",
        r"\b(analyser|analyse|examiner|inspector|auditer)\b",
    ],
    IntentType.RESEARCH: [
        r"\b(research|search|find|investigate|explore|discover|learn)\b",
        r"\b(pesquisar|procurar|investigar|explorar|descobrir|aprender)\b",
        r"\b(investigar|buscar|explorar|descubrir|aprender)\b",
        r"\b(rechercher|chercher|explorer|d[eé]couvrir|apprendre)\b",
    ],
    IntentType.FIX: [
        r"\b(fix|repair|debug|solve|resolve|correct|patch)\b",
        r"\b(corrigir|consertar|debugar|resolver|arrumar)\b",
        r"\b(corregir|reparar|depurar|resolver|arreglar)\b",
        r"\b(corriger|r[eé]parer|d[eé]bugger|r[eé]soudre)\b",
    ],
    IntentType.DESIGN: [
        r"\b(design|architect|plan|structure|sketch|wireframe)\b",
        r"\b(projetar|desenhar|arquitetar|planejar|estruturar)\b",
        r"\b(dise[ñn]ar|arquitecturar|planificar|estructurar)\b",
        r"\b(concevoir|architecturer|planifier|structurer)\b",
    ],
    IntentType.DEPLOY: [
        r"\b(deploy|ship|release|publish|launch|push)\b",
        r"\b(deploy|lan[çc]ar|publicar|liberar|entregar)\b",
        r"\b(desplegar|lanzar|publicar|liberar|entregar)\b",
        r"\b(d[eé]ployer|lancer|publier|livrer)\b",
    ],
    IntentType.REVIEW: [
        r"\b(review|critique|evaluate|assess|grade)\b",
        r"\b(revisar|criticar|avaliar|avaliar)\b",
        r"\b(revisar|criticar|evaluar|valorar)\b",
        r"\b(r[eé]viser|critiquer|[eé]valuer)\b",
    ],
    IntentType.REFACTOR: [
        r"\b(refactor|restructure|reorganize|clean|optimize)\b",
        r"\b(refatorar|reestruturar|reorganizar|limpar|otimizar)\b",
        r"\b(refactorizar|reestructurar|reorganizar|limpiar|optimizar)\b",
        r"\b(refactoriser|restructurer|réorganiser|nettoyer|optimiser)\b",
    ],
    IntentType.TEST: [
        r"\b(test|spec|coverage|validate|verify)\b",
        r"\b(testar|especificar|cobertura|validar|verificar)\b",
        r"\b(probar|especificar|cobertura|validar|verificar)\b",
        r"\b(tester|sp[eé]cifier|couverture|valider|v[eé]rifier)\b",
    ],
    IntentType.OPTIMIZE: [
        r"\b(optimize|improve|enhance|boost|accelerate)\b",
        r"\b(otimizar|melhorar|aprimorar|acelerar)\b",
        r"\b(optimizar|mejorar|perfeccionar|acelerar)\b",
        r"\b(optimiser|am[eé]liorer|acc[eé]l[eé]rer)\b",
    ],
    IntentType.COPY: [
        r"\b(copy|clone|replicate|duplicate|recreate)\b",
        r"\b(copiar|clonar|replicar|duplicar|recriar)\b",
        r"\b(copiar|clonar|replicar|duplicar|recrear)\b",
        r"\b(copier|cloner|replicquer|dupliquer|recr[eé]er)\b",
    ],
}

DOMAIN_PATTERNS: Dict[Domain, List[str]] = {
    Domain.FRONTEND: [
        r"\b(front[- ]?end|frontend|ui|ux|interface|client[- ]?side)\b",
        r"\b(react|vue|angular|svelte|next|nuxt)\b",
        r"\b(css|scss|tailwind|styled[- ]?components)\b",
    ],
    Domain.BACKEND: [
        r"\b(back[- ]?end|backend|server[- ]?side|api)\b",
        r"\b(fastapi|express|django|flask|nest)\b",
        r"\b(database|db|sql|nosql|postgres|mongo)\b",
    ],
    Domain.FULLSTACK: [
        r"\b(full[- ]?stack|fullstack|mean|mern|lamp)\b",
        r"\b(both|all|complete|entire)\s+(front|back)\b",
    ],
    Domain.MOBILE: [
        r"\b(mobile|app|ios|android|react[- ]?native|flutter)\b",
        r"\b(iphone|ipad|smartphone|tablet)\b",
    ],
    Domain.BUG: [
        r"\b(bug|error|issue|problem|broken|crash|fail)\b",
        r"\b(wrong|incorrect|not working|doesn't work)\b",
    ],
    Domain.CODE: [
        r"\b(code|coding|programming|development)\b",
        r"\b(function|class|method|script)\b",
    ],
    Domain.ARCHITECTURE: [
        r"\b(architecture|architect|design|structure|system)\b",
        r"\b(pattern|scalability|microservice|monolith)\b",
    ],
    Domain.SECURITY: [
        r"\b(security|secure|auth|login|permission|vulnerability)\b",
        r"\b(owasp|sql[- ]?inject|xss|csrf|encryption)\b",
    ],
    Domain.PERFORMANCE: [
        r"\b(performance|slow|fast|optimize|speed|latency)\b",
        r"\b(caching|load|benchmark|profiling)\b",
    ],
    Domain.FEATURE: [
        r"\b(feature|functionality|capability|add new)\b",
        r"\b(user story|requirement)\b",
    ],
    Domain.DEPLOY: [
        r"\b(deploy|deployment|ci|cd|pipeline|production)\b",
        r"\b(vercel|netlify|heroku|aws|docker|kubernetes)\b",
    ],
    Domain.ANALYSIS: [
        r"\b(analyze|analysis|report|metrics|data)\b",
        r"\b(insight|trend|pattern)\b",
    ],
    Domain.CREATIVE: [
        r"\b(design|creative|art|visual|animation|motion)\b",
        r"\b(aesthetic|style|theme|look and feel)\b",
    ],
    Domain.RESEARCH: [
        r"\b(research|study|investigation|literature)\b",
        r"\b(paper|academic|citation)\b",
    ],
    Domain.COPY: [
        r"\b(copy|content|text|writing|copywriting)\b",
        r"\b(headline|cta|description|marketing)\b",
    ],
    Domain.DEVOPS: [
        r"\b(devops|infrastructure|ops|monitoring|logging)\b",
        r"\b(alerting|observability|deployment)\b",
    ],
    Domain.UNIVERSAL: [
        r"\b(all|everything|general|universal)\b",
    ],
}

# =============================================================================
# SIGNAL WORDS — Context Clues
# =============================================================================

# Portuguese literal signals
PT_LITERAL_SIGNALS = [
    r"literalmente",
    r"exatamente igual",
    r"cópia fiel",
    r"idêntico",
]

# Portuguese structural signals
PT_STRUCTURAL_SIGNALS = [
    r"estruturalmente",
    r"estrutura",
    r"arquitetura",
]

# Portuguese incorporate signals
PT_INCORPORATE_SIGNALS = [
    r"incorporar",
    r"integrar",
    r"adicionar",
    r"incluir",
]

# Luxury/premium signals
LUXURY_SIGNALS = [
    r"\b(luxury|luxo|premium|high[- ]?end|elite)\b",
    r"\b(sophisticated|elegant|refined|premium)\b",
]

# Anti-pattern signals (what to avoid)
ANTI_PATTERNS = [
    r"circo",
    r"berrante",
    r"exagerado",
    r"infantil",
]

# =============================================================================
# PRELUDE DECODER
# =============================================================================

@dataclass
class PreludeResult:
    """Ultra-premium prelude decoding result."""
    intent: IntentType
    domain: Domain
    confidence: float
    signals: List[str]
    luxury_mode: bool = False
    anti_pattern_detected: bool = False
    language: str = "en"  # en, pt, es, fr

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "intent": self.intent.value,
            "domain": self.domain.value,
            "confidence": self.confidence,
            "signals": self.signals,
            "luxury_mode": self.luxury_mode,
            "anti_pattern_detected": self.anti_pattern_detected,
            "language": self.language,
        }


class PreludeDecoder:
    """
    Ultra-premium NLP intent decoder with multi-language support
    and context-aware interpretation.
    """

    def __init__(self):
        self.intent_patterns = INTENT_PATTERNS
        self.domain_patterns = DOMAIN_PATTERNS

    def decode(self, text: str) -> PreludeResult:
        """
        Decode user intent and domain from text input.

        Args:
            text: User input text

        Returns:
            PreludeResult with decoded intent, domain, and signals
        """
        text_lower = text.lower()

        # Detect language
        language = self._detect_language(text)

        # Detect intent
        intent = self._detect_intent(text_lower)

        # Detect domain
        domain = self._detect_domain(text_lower)

        # Detect signals
        signals = self._detect_signals(text_lower)

        # Calculate confidence
        confidence = self._calculate_confidence(text, intent, domain)

        # Check luxury mode
        luxury_mode = self._check_luxury_mode(text_lower)

        # Check anti-patterns
        anti_pattern = self._check_anti_patterns(text_lower)

        return PreludeResult(
            intent=intent,
            domain=domain,
            confidence=confidence,
            signals=signals,
            luxury_mode=luxury_mode,
            anti_pattern_detected=anti_pattern,
            language=language,
        )

    def _detect_language(self, text: str) -> str:
        """Detect text language (simplified)."""
        pt_words = ["que", "o", "de", "a", "é", "em", "para", "por"]
        es_words = ["que", "el", "de", "la", "en", "para", "por"]
        fr_words = ["que", "le", "de", "la", "est", "dans", "pour"]

        text_lower = text.lower()
        words = set(text_lower.split())

        pt_score = sum(1 for w in pt_words if w in words)
        es_score = sum(1 for w in es_words if w in words)
        fr_score = sum(1 for w in fr_words if w in words)

        if pt_score > es_score and pt_score > fr_score:
            return "pt"
        elif es_score > pt_score and es_score > fr_score:
            return "es"
        elif fr_score > 0:
            return "fr"
        return "en"

    def _detect_intent(self, text: str) -> IntentType:
        """Detect primary intent from text."""
        scores = {}

        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, text, re.IGNORECASE))
                score += matches
            if score > 0:
                scores[intent] = score

        if not scores:
            return IntentType.UNIVERSAL

        return max(scores, key=scores.get)

    def _detect_domain(self, text: str) -> Domain:
        """Detect primary domain from text."""
        scores = {}

        for domain, patterns in self.domain_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, text, re.IGNORECASE))
                score += matches
            if score > 0:
                scores[domain] = score

        if not scores:
            return Domain.UNIVERSAL

        return max(scores, key=scores.get)

    def _detect_signals(self, text: str) -> List[str]:
        """Detect special signals in text."""
        signals = []

        # Portuguese literal signals
        for pattern in PT_LITERAL_SIGNALS:
            if re.search(pattern, text, re.IGNORECASE):
                signals.append("PT_LITERAL")

        # Portuguese structural signals
        for pattern in PT_STRUCTURAL_SIGNALS:
            if re.search(pattern, text, re.IGNORECASE):
                signals.append("PT_STRUCTURAL")

        # Portuguese incorporate signals
        for pattern in PT_INCORPORATE_SIGNALS:
            if re.search(pattern, text, re.IGNORECASE):
                signals.append("PT_INCORPORATE")

        return signals

    def _calculate_confidence(
        self,
        text: str,
        intent: IntentType,
        domain: Domain
    ) -> float:
        """Calculate confidence score for decoding."""
        base_confidence = 0.70

        # Boost for explicit intent keywords
        if intent != IntentType.UNIVERSAL:
            base_confidence += 0.15

        # Boost for explicit domain keywords
        if domain != Domain.UNIVERSAL:
            base_confidence += 0.10

        # Boost for longer, more detailed input
        if len(text.split()) > 10:
            base_confidence += 0.05

        return min(base_confidence, 0.98)

    def _check_luxury_mode(self, text: str) -> bool:
        """Check if luxury/premium mode is requested."""
        for pattern in LUXURY_SIGNALS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _check_anti_patterns(self, text: str) -> bool:
        """Check if anti-patterns are present (warnings)."""
        for pattern in ANTI_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def decode_intent(text: str) -> PreludeResult:
    """Quick intent decoding function."""
    decoder = PreludeDecoder()
    return decoder.decode(text)


def enrich_prompt(
    base_prompt: str,
    site_type: str = "generic",
    luxury_mode: bool = True
) -> str:
    """
    Enrich prompt with ultra-premium context and zero-bug rules.

    Args:
        base_prompt: Original user prompt
        site_type: Type of site/project (luxury_dating, court, etc.)
        luxury_mode: Enable luxury aesthetics enforcement

    Returns:
        Enriched prompt with premium context
    """
    enrichment = f"""
# AILEX v6.0 Ultra Premium Context

## Project Type
{site_type}

## Quality Standards
- Zero bugs guaranteed (GenerationGuard++ active)
- All code must be production-ready
- Accessibility: WCAG 2.1 AA minimum
- Performance: 90+ Lighthouse score target
- SEO: Semantic HTML, meta tags complete

## Luxury Aesthetics (if applicable)
- Sophisticated, professional design
- Subtle animations (no "circus")
- Premium typography and color
- Clear visual hierarchy
- Mobile-first responsive

## Zero-Bug Rules
1. Counter defaults: Show real value, not 0
2. Hero visible: No opacity:0 in CSS
3. Images verified: Use ContentGuard only
4. All pages: Create nav + pages together
5. Mobile first: 768px, 480px breakpoints
6. Context images: Match semantic content
7. Strip fences: Remove ```html markers
8. Complete HTML: Verify </html> present
9. Retry on 429: Auto-retry with backoff
10. Valid links: Check all hrefs exist

## Original Request
{base_prompt}
"""
    return enrichment.strip()
