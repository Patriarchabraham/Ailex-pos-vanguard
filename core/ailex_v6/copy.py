"""
AILEX v6.0 — Copy & Content Genius
====================================

Ultra-premium copywriting system with tone adaptation,
SEO optimization, and high-converting CTAs.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Tuple
from enum import Enum
import re

# =============================================================================
# COPY PROFILES — Luxury Tone Adaptation
# =============================================================================

class ToneType(str, Enum):
    """Premium tone types for copy adaptation."""
    LUXURY = "luxury"           # Sophisticated, exclusive, refined
    PROFESSIONAL = "professional"  # Authoritative, trustworthy, clear
    FRIENDLY = "friendly"       # Warm, approachable, conversational
    BOLD = "bold"              # Confident, daring, provocative
    MINIMAL = "minimal"        # Concise, direct, essential


@dataclass
class CopyProfile:
    """Ultra-premium copy profile with tone characteristics."""
    tone: ToneType
    voice_attributes: List[str]
    vocabulary_level: str  # simple, intermediate, advanced
    sentence_length: str  # short, medium, varied
    formality: str  # informal, neutral, formal
    emotional_appeal: List[str]  # trust, excitement, urgency, etc.
    prohibitions: List[str]  # words/phrases to avoid
    ctas: List[str]  # recommended call-to-action phrases
    keywords: List[str]  # SEO keywords


COPY_PROFILES: Dict[ToneType, CopyProfile] = {
    ToneType.LUXURY: CopyProfile(
        tone=ToneType.LUXURY,
        voice_attributes=[
            "sophisticated", "exclusive", "refined", "elegant",
            "timeless", "prestige", "premium", "bespoke"
        ],
        vocabulary_level="advanced",
        sentence_length="varied",
        formality="formal",
        emotional_appeal=["prestige", "exclusivity", "aspiration", "status"],
        prohibitions=[
            "cheap", "bargain", "deal", "discount", "sale",
            "buy now", "limited time", "act fast", "hurry",
            "free", "bonus", "promo", "offer"
        ],
        ctas=[
            "Discover Your Legacy",
            "Experience Excellence",
            "Begin Your Journey",
            "Explore the Collection",
            "Request Private Viewing",
            "Curate Your Experience",
        ],
        keywords=[
            "luxury", "premium", "exclusive", "bespoke", "curated",
            "excellence", "refined", "sophisticated", "prestige"
        ],
    ),

    ToneType.PROFESSIONAL: CopyProfile(
        tone=ToneType.PROFESSIONAL,
        voice_attributes=[
            "authoritative", "trustworthy", "clear", "expert",
            "reliable", "established", "competent", "precise"
        ],
        vocabulary_level="intermediate",
        sentence_length="medium",
        formality="formal",
        emotional_appeal=["trust", "confidence", "security", "expertise"],
        prohibitions=[
            "amazing", "incredible", "awesome", "mind-blowing",
            "revolutionary", "game-changer", "unbelievable"
        ],
        ctas=[
            "Get Started",
            "Learn More",
            "Contact Us",
            "Schedule a Consultation",
            "View Documentation",
            "Start Free Trial",
        ],
        keywords=[
            "professional", "expert", "solution", "platform", "enterprise",
            "reliable", "secure", "scalable", "comprehensive"
        ],
    ),

    ToneType.FRIENDLY: CopyProfile(
        tone=ToneType.FRIENDLY,
        voice_attributes=[
            "warm", "approachable", "conversational", "genuine",
            "helpful", "caring", "personal", "inviting"
        ],
        vocabulary_level="simple",
        sentence_length="varied",
        formality="neutral",
        emotional_appeal=["belonging", "comfort", "happiness", "ease"],
        prohibitions=[
            "complex", "complicated", "difficult", "confusing",
            "enterprise", "corporate", "professional services"
        ],
        ctas=[
            "Let's Get Started",
            "Join the Community",
            "Say Hello",
            "Start Your Free Trial",
            "Meet the Team",
            "Explore Together",
        ],
        keywords=[
            "simple", "easy", "friendly", "community", "together",
            "help", "support", "guide", "welcome"
        ],
    ),

    ToneType.BOLD: CopyProfile(
        tone=ToneType.BOLD,
        voice_attributes=[
            "confident", "daring", "provocative", "ambitious",
            "unapologetic", "powerful", "direct", "impactful"
        ],
        vocabulary_level="intermediate",
        sentence_length="short",
        formality="neutral",
        emotional_appeal=["excitement", "ambition", "power", "urgency"],
        prohibitions=[
            "maybe", "might", "could", "possibly", "try",
            "perhaps", "consider", "think about"
        ],
        ctas=[
            "Make Your Move",
            "Seize the Moment",
            "Join the Revolution",
            "Disrupt the Industry",
            "Lead the Change",
            "Own Your Future",
        ],
        keywords=[
            "bold", "daring", "revolutionary", "disrupt", "power",
            "unleash", "conquer", "dominate", "win"
        ],
    ),

    ToneType.MINIMAL: CopyProfile(
        tone=ToneType.MINIMAL,
        voice_attributes=[
            "concise", "direct", "essential", "clean",
            "focused", "streamlined", "efficient", "clear"
        ],
        vocabulary_level="simple",
        sentence_length="short",
        formality="neutral",
        emotional_appeal=["clarity", "efficiency", "focus", "simplicity"],
        prohibitions=[
            "very", "really", "quite", "rather", "somewhat",
            "just", "actually", "basically", "literally"
        ],
        ctas=[
            "Start",
            "Learn",
            "Join",
            "Build",
            "Create",
            "Get",
        ],
        keywords=[
            "simple", "clean", "fast", "easy", "direct"
        ],
    ),
}


# =============================================================================
# POWER WORDS — High-Converting Vocabulary
# =============================================================================

POWER_WORDS = {
    "trust": [
        "proven", "certified", "guaranteed", "established",
        "trusted", "verified", "authentic", "backed"
    ],
    "value": [
        "premium", "exclusive", "limited", "select",
        "curated", "handpicked", "finest", "rare"
    ],
    "action": [
        "unlock", "discover", "transform", "elevate",
        "accelerate", "maximize", "amplify", "optimize"
    ],
    "emotion": [
        "breathtaking", "extraordinary", "remarkable", "unstoppable",
        "limitless", "timeless", "unparalleled", "supreme"
    ],
    "urgency": [
        "now", "today", "instant", "immediate",
        "quick", "fast", "rapid", "speed"
    ],
}


# =============================================================================
# COPY FRAMEWORKS
# =============================================================================

class CopyFramework:
    """Ultra-premium copywriting frameworks."""

    @staticmethod
    def aida(attention: str, interest: str, desire: str, action: str) -> str:
        """AIDA framework: Attention, Interest, Desire, Action."""
        return f"{attention}\n\n{interest}\n\n{desire}\n\n{action}"

    @staticmethod
    def pas(problem: str, agitate: str, solution: str) -> str:
        """PAS framework: Problem, Agitate, Solution."""
        return f"{problem}\n\nBut here's the thing: {agitate}\n\n{solution}"

    @staticmethod
    def fab(features: List[str], advantages: List[str], benefits: List[str]) -> str:
        """FAB framework: Features, Advantages, Benefits."""
        lines = ["Features:"]
        lines.extend(f"  • {f}" for f in features)
        lines.extend(["", "Advantages:"])
        lines.extend(f"  • {a}" for a in advantages)
        lines.extend(["", "Benefits:"])
        lines.extend(f"  • {b}" for b in benefits)
        return "\n".join(lines)

    @staticmethod
    def before_after_before(before: str, after: str) -> str:
        """Before-After-Bridge framework."""
        return f"Before:\n{before}\n\nAfter:\n{after}\n\nBridge:\nLet us show you how."

    @staticmethod
    def star_situation(situation: str, task: str, action: str, result: str) -> str:
        """STAR framework: Situation, Task, Action, Result."""
        return f"Situation: {situation}\nTask: {task}\nAction: {action}\nResult: {result}"


# =============================================================================
# SEO OPTIMIZATION
# =============================================================================

class SEOOptimizer:
    """Ultra-premium SEO optimization for copy."""

    def __init__(self):
        self.stop_words = {
            "a", "an", "the", "and", "or", "but", "in", "on", "at", "to",
            "for", "of", "with", "by", "from", "as", "is", "was", "are",
            "were", "been", "be", "have", "has", "had", "do", "does", "did"
        }

    def optimize_headline(self, headline: str, keyword: str) -> Tuple[str, float]:
        """Optimize headline for SEO and CTR."""
        # Check keyword presence
        keyword_present = keyword.lower() in headline.lower()

        # Check length (optimal: 50-60 characters)
        length_score = 1.0
        length = len(headline)
        if 50 <= length <= 60:
            length_score = 1.0
        elif 40 <= length < 50 or 60 < length <= 70:
            length_score = 0.8
        else:
            length_score = 0.5

        # Check power words
        power_word_count = sum(
            1 for word in POWER_WORDS["emotion"] + POWER_WORDS["action"]
            if word.lower() in headline.lower()
        )
        power_score = min(power_word_count * 0.2, 1.0)

        # Calculate overall score
        seo_score = (
            (1.0 if keyword_present else 0.5) * 0.4 +
            length_score * 0.3 +
            power_score * 0.3
        )

        return headline, seo_score

    def generate_meta_tags(
        self,
        title: str,
        description: str,
        keywords: List[str]
    ) -> Dict[str, str]:
        """Generate meta tags for SEO."""
        return {
            "title": title[:60],  # Max 60 chars
            "description": description[:160],  # Max 160 chars
            "keywords": ", ".join(keywords[:10]),
            "og_title": title,
            "og_description": description,
            "twitter_card": "summary_large_image",
        }

    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """Extract top keywords from text."""
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        word_freq = {}

        for word in words:
            if word not in self.stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1

        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[:top_n]]


# =============================================================================
# COPY GENERATOR
# =============================================================================

class CopyGenerator:
    """
    Ultra-premium copy generator with tone adaptation
    and SEO optimization.
    """

    def __init__(self, default_tone: ToneType = ToneType.LUXURY):
        self.default_tone = default_tone
        self.seo = SEOOptimizer()
        self.framework = CopyFramework()

    def generate_headline(
        self,
        topic: str,
        tone: Optional[ToneType] = None,
        keyword: Optional[str] = None
    ) -> Tuple[str, float]:
        """Generate optimized headline."""
        tone = tone or self.default_tone
        profile = COPY_PROFILES[tone]

        # Generate headline based on tone
        templates = {
            ToneType.LUXURY: [
                f"Experience {topic} Redefined",
                f"The Art of {topic}",
                f"Unparalleled {topic} Excellence",
                f"{topic}: Timeless Prestige",
            ],
            ToneType.PROFESSIONAL: [
                f"Expert {topic} Solutions",
                f"{topic} Done Right",
                f"Your Trusted {topic} Partner",
                f"Professional {topic} Services",
            ],
            ToneType.FRIENDLY: [
                f"Let's Explore {topic} Together",
                f"Your Guide to {topic}",
                f"{topic} Made Simple",
                f"Discover {topic} with Us",
            ],
            ToneType.BOLD: [
                f"{topic}: Own It",
                f"Dominate {topic}",
                f"Unleash Your {topic} Potential",
                f"{topic} Like Never Before",
            ],
            ToneType.MINIMAL: [
                f"{topic}",
                f"Better {topic}",
                f"Pure {topic}",
                f"{topic}. Simplified.",
            ],
        }

        import random
        headline = random.choice(templates[tone])

        # Optimize for SEO
        if keyword:
            headline, score = self.seo.optimize_headline(headline, keyword)
        else:
            headline, score = self.seo.optimize_headline(headline, topic.lower())

        return headline, score

    def generate_cta(
        self,
        action: str,
        tone: Optional[ToneType] = None
    ) -> str:
        """Generate call-to-action based on tone."""
        tone = tone or self.default_tone
        profile = COPY_PROFILES[tone]

        import random
        return random.choice(profile.ctas)

    def generate_body_copy(
        self,
        topic: str,
        key_points: List[str],
        tone: Optional[ToneType] = None,
        length: str = "medium"  # short, medium, long
    ) -> str:
        """Generate body copy with tone adaptation."""
        tone = tone or self.default_tone
        profile = COPY_PROFILES[tone]

        # Build paragraph structure
        intro = self._build_intro(topic, tone)
        body = self._build_body(key_points, tone)
        conclusion = self._build_conclusion(topic, tone)

        # Adjust length
        if length == "short":
            return f"{intro}\n\n{body[:200]}..."
        elif length == "long":
            return f"{intro}\n\n{body}\n\n{body}\n\n{conclusion}"
        else:  # medium
            return f"{intro}\n\n{body}\n\n{conclusion}"

    def _build_intro(self, topic: str, tone: ToneType) -> str:
        """Build introduction paragraph."""
        intros = {
            ToneType.LUXURY: f"In the realm of {topic}, excellence is not an option—it's our standard.",
            ToneType.PROFESSIONAL: f"When it comes to {topic}, experience matters.",
            ToneType.FRIENDLY: f"Let's talk about {topic} in a way that makes sense.",
            ToneType.BOLD: f"{topic}. No compromises.",
            ToneType.MINIMAL: f"{topic}, simplified.",
        }
        return intros[tone]

    def _build_body(self, key_points: List[str], tone: ToneType) -> str:
        """Build body paragraphs from key points."""
        profile = COPY_PROFILES[tone]

        paragraphs = []
        for i, point in enumerate(key_points):
            # Add tone-appropriate transition
            transitions = {
                ToneType.LUXURY: ["Furthermore,", "Moreover,", "Additionally,"],
                ToneType.PROFESSIONAL: ["Additionally,", "In practice,", "Specifically,"],
                ToneType.FRIENDLY: ["Plus,", "And here's the thing:", "Also,"],
                ToneType.BOLD: ["Here's why:", "The bottom line:", "Simply put:"],
                ToneType.MINIMAL: ["Also:", "Next:", "Then:"],
            }

            import random
            transition = random.choice(transitions[tone])
            paragraphs.append(f"{transition} {point}")

        return "\n\n".join(paragraphs)

    def _build_conclusion(self, topic: str, tone: ToneType) -> str:
        """Build conclusion paragraph."""
        conclusions = {
            ToneType.LUXURY: f"Experience {topic} at its finest. Your journey awaits.",
            ToneType.PROFESSIONAL: f"Contact us to learn more about our {topic} solutions.",
            ToneType.FRIENDLY: f"Ready to dive deeper into {topic}? We're here to help.",
            ToneType.BOLD: f"{topic}. Take action now.",
            ToneType.MINIMAL: f"{topic}. Get started.",
        }
        return conclusions[tone]

    def apply_profile_rules(self, text: str, tone: ToneType) -> Tuple[str, List[str]]:
        """Apply tone profile rules to text."""
        profile = COPY_PROFILES[tone]
        issues = []

        # Check for prohibited words
        for prohibition in profile.prohibitions:
            if prohibition.lower() in text.lower():
                issues.append(f"Found prohibited term: {prohibition}")

        # Ensure keywords are present
        keyword_count = sum(
            1 for keyword in profile.keywords
            if keyword.lower() in text.lower()
        )

        if keyword_count == 0:
            issues.append(f"No tone keywords present for {tone.value}")

        return text, issues


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def generate_headline(
    topic: str,
    tone: ToneType = ToneType.LUXURY,
    keyword: Optional[str] = None
) -> Tuple[str, float]:
    """Quick headline generation."""
    gen = CopyGenerator(default_tone=tone)
    headline, score = gen.generate_headline(topic, tone, keyword)
    return headline, score


def generate_cta(
    action: str,
    tone: ToneType = ToneType.LUXURY
) -> str:
    """Quick CTA generation."""
    gen = CopyGenerator(default_tone=tone)
    return gen.generate_cta(action, tone)


def optimize_seo(title: str, description: str, keywords: List[str]) -> Dict[str, str]:
    """Quick SEO optimization."""
    seo = SEOOptimizer()
    return seo.generate_meta_tags(title, description, keywords)
