"""
AILEX Site Cloner PremiumMax — Site Analyzer
Analyzes structure, design patterns, content organization.
"""
from __future__ import annotations

import json
import re
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum

from .extractor import SiteContent


class SiteType(Enum):
    """Detected site type."""
    LANDING = "landing"
    BLOG = "blog"
    ECOMMERCE = "ecommerce"
    PORTFOLIO = "portfolio"
    CORPORATE = "corporate"
    SAAS = "saas"
    RESTAURANT = "restaurant"
    REAL_ESTATE = "real_estate"
    BUSINESS = "business"
    UNKNOWN = "unknown"


class DesignStyle(Enum):
    """Detected design style."""
    MINIMAL = "minimal"
    MODERN = "modern"
    LUXURY = "luxury"
    PLAYFUL = "playful"
    CORPORATE = "corporate"
    TECH = "tech"
    CREATIVE = "creative"
    DARK = "dark"
    LIGHT = "light"


@dataclass
class SiteAnalysis:
    """Complete site analysis."""
    url: str
    site_type: SiteType
    design_style: DesignStyle
    color_palette: Dict[str, str]
    typography: Dict[str, str]
    layout_structure: List[Dict[str, Any]]
    content_sections: List[Dict[str, Any]]
    features: List[str]
    tech_stack: List[str]
    navigation: List[Dict[str, str]]
    forms: List[Dict[str, Any]]
    interactive_elements: List[str]
    seo_score: float
    mobile_responsive: bool
    recommendations: List[str]

    def to_dict(self) -> Dict:
        return {
            "url": self.url,
            "site_type": self.site_type.value,
            "design_style": self.design_style.value,
            "color_palette": self.color_palette,
            "typography": self.typography,
            "layout_structure": self.layout_structure,
            "content_sections": self.content_sections,
            "features": self.features,
            "tech_stack": self.tech_stack,
            "navigation": self.navigation,
            "forms": self.forms,
            "interactive_elements": self.interactive_elements,
            "seo_score": self.seo_score,
            "mobile_responsive": self.mobile_responsive,
            "recommendations": self.recommendations
        }


class SiteAnalyzer:
    """
    Analyzes website structure and design.

    Detects:
    - Site type (landing, blog, ecommerce, etc.)
    - Design style (minimal, luxury, tech, etc.)
    - Color palette
    - Typography
    - Layout structure
    - Features needed
    - Tech stack used
    - SEO quality
    - Mobile responsiveness
    """

    def __init__(self):
        self.type_keywords = {
            SiteType.LANDING: ["pricing", "sign up", "get started", "free trial"],
            SiteType.BLOG: ["blog", "article", "author", "category", "comments"],
            SiteType.ECOMMERCE: ["cart", "shop", "product", "add to", "checkout", "buy"],
            SiteType.PORTFOLIO: ["portfolio", "projects", "work", "case study"],
            SiteType.CORPORATE: ["about", "team", "careers", "investors"],
            SiteType.SAAS: ["login", "dashboard", "pricing", "features", "api"],
            SiteType.RESTAURANT: ["menu", "reservation", "book a table", "delivery"],
            SiteType.REAL_ESTATE: ["property", "listing", "for sale", "rent", "agent"],
            SiteType.BUSINESS: ["services", "contact", "about", "testimonials"]
        }

        self.style_indicators = {
            DesignStyle.MINIMAL: ["minimal", "clean", "simple", "white space"],
            DesignStyle.MODERN: ["modern", "sleek", "gradient", "bold"],
            DesignStyle.LUXURY: ["luxury", "premium", "gold", "elegant", "exclusive", "royal", "imperial"],
            DesignStyle.PLAYFUL: ["fun", "colorful", "playful", "vibrant"],
            DesignStyle.CORPORATE: ["professional", "business", "enterprise", "blue"],
            DesignStyle.TECH: ["tech", "innovation", "futuristic", "dark mode", "neon"],
            DesignStyle.CREATIVE: ["creative", "artistic", "unique", "bold colors"],
            DesignStyle.DARK: ["dark", "black", "night mode"],
            DesignStyle.LIGHT: ["light", "white", "bright"]
        }

    def analyze(self, content: SiteContent) -> SiteAnalysis:
        """
        Perform complete site analysis.

        Args:
            content: SiteContent from extractor

        Returns:
            SiteAnalysis with full analysis
        """
        text_lower = content.text.lower()
        html_lower = content.html.lower()

        # Detect site type
        site_type = self._detect_site_type(text_lower, html_lower)

        # Detect design style
        design_style = self._detect_design_style(text_lower, html_lower)

        # Extract color palette
        color_palette = self._extract_colors(content.html)

        # Detect typography
        typography = self._detect_typography(content.html)

        # Analyze layout
        layout_structure = self._analyze_layout(content.sections)

        # Content sections
        content_sections = self._organize_sections(content)

        # Detect features
        features = self._detect_features(text_lower, html_lower)

        # Detect tech stack
        tech_stack = self._detect_tech_stack(html_lower)

        # Navigation
        navigation = self._extract_navigation(content.links)

        # Forms
        forms = self._detect_forms(html_lower)

        # Interactive elements
        interactive_elements = self._detect_interactive(html_lower)

        # SEO score
        seo_score = self._calculate_seo_score(content)

        # Mobile responsive
        mobile_responsive = self._check_mobile_responsive(content.html)

        # Recommendations
        recommendations = self._generate_recommendations(
            site_type, design_style, features, seo_score
        )

        return SiteAnalysis(
            url=content.url,
            site_type=site_type,
            design_style=design_style,
            color_palette=color_palette,
            typography=typography,
            layout_structure=layout_structure,
            content_sections=content_sections,
            sections=content_sections,
            features=features,
            tech_stack=tech_stack,
            navigation=navigation,
            forms=forms,
            interactive_elements=interactive_elements,
            seo_score=seo_score,
            mobile_responsive=mobile_responsive,
            recommendations=recommendations
        )

    def _detect_site_type(self, text: str, html: str) -> SiteType:
        """Detect site type from content."""
        scores = {}

        for site_type, keywords in self.type_keywords.items():
            score = sum(1 for kw in keywords if kw in text)
            scores[site_type] = score

        # Check URL patterns too
        url_indicators = {
            SiteType.BLOG: ["/blog/", "/post/", "/article/"],
            SiteType.ECOMMERCE: ["/shop/", "/product/", "/cart/"],
            SiteType.PORTFOLIO: ["/portfolio/", "/work/", "/project/"]
        }

        best_type = max(scores.items(), key=lambda x: x[1])[0]
        return best_type if scores[best_type] > 0 else SiteType.UNKNOWN

    def _detect_design_style(self, text: str, html: str) -> DesignStyle:
        """Detect design style."""
        scores = {}

        for style, indicators in self.style_indicators.items():
            score = sum(1 for ind in indicators if ind in text or ind in html)
            scores[style] = score

        # Check for dark mode
        if "dark" in html or "background-color:#0" in html or "background-color:#1" in html:
            scores[DesignStyle.DARK] += 2

        best_style = max(scores.items(), key=lambda x: x[1])[0]
        return best_style if scores[best_style] > 0 else DesignStyle.MODERN

    def _extract_colors(self, html: str) -> Dict[str, str]:
        """Extract color palette from HTML/CSS."""
        colors = {
            "primary": "",
            "secondary": "",
            "accent": "",
            "background": "",
            "text": ""
        }

        # Look for common CSS patterns
        color_patterns = [
            r'--primary-color:\s*(#[a-fA-F0-9]{6}|#[a-fA-F0-9]{3})',
            r'--accent-color:\s*(#[a-fA-F0-9]{6}|#[a-fA-F0-9]{3})',
            r'background-color:\s*(#[a-fA-F0-9]{6}|#[a-fA-F0-9]{3})',
            r'color:\s*(#[a-fA-F0-9]{6}|#[a-fA-F0-9]{3})'
        ]

        all_colors = re.findall(r'#[a-fA-F0-9]{6}|#[a-fA-F0-9]{3}', html, re.IGNORECASE)

        if all_colors:
            # Most common color is primary
            from collections import Counter
            color_counts = Counter(all_colors)
            top_colors = color_counts.most_common(10)

            if len(top_colors) > 0:
                colors["primary"] = top_colors[0][0]
            if len(top_colors) > 1:
                colors["secondary"] = top_colors[1][0]
            if len(top_colors) > 2:
                colors["accent"] = top_colors[2][0]

        # Default luxury colors if none found
        if not colors["primary"]:
            colors["primary"] = "#D4AF37"  # Gold
            colors["secondary"] = "#1a1a2e"  # Dark blue
            colors["accent"] = "#C9A227"  # Gold accent

        return colors

    def _detect_typography(self, html: str) -> Dict[str, str]:
        """Detect typography from CSS."""
        typography = {
            "heading_font": "",
            "body_font": "",
            "accent_font": ""
        }

        # Look for Google Fonts
        font_matches = re.findall(r'fonts\.googleapis\.com[^"]*', html)
        if font_matches:
            fonts = []
            for match in font_matches:
                if "family=" in match:
                    font_part = match.split("family=")[1].split("&")[0]
                    fonts.append(font_part.replace("+", " "))

            if fonts:
                typography["heading_font"] = fonts[0]
                if len(fonts) > 1:
                    typography["body_font"] = fonts[1]

        # Look for common fonts in CSS
        common_fonts = ["Roboto", "Open Sans", "Lato", "Montserrat", "Playfair Display",
                       "Inter", "Poppins", "Raleway", "Merriweather"]

        for font in common_fonts:
            if font.lower() in html.lower():
                if not typography["heading_font"]:
                    typography["heading_font"] = font
                elif not typography["body_font"]:
                    typography["body_font"] = font
                    break

        return typography

    def _analyze_layout(self, sections: List[Dict]) -> List[Dict[str, Any]]:
        """Analyze layout structure."""
        layout = []

        for section in sections:
            layout.append({
                "type": section["tag"],
                "level": section["level"],
                "text": section["text"][:50],  # Preview
                "suggested_component": self._suggest_component(section)
            })

        return layout

    def _suggest_component(self, section: Dict) -> str:
        """Suggest React component for section."""
        text = section["text"].lower()

        if any(kw in text for kw in ["about", "who we are"]):
            return "AboutSection"
        elif any(kw in text for kw in ["service", "what we do"]):
            return "ServicesSection"
        elif any(kw in text for kw in ["contact", "reach us"]):
            return "ContactSection"
        elif any(kw in text for kw in ["portfolio", "work", "project"]):
            return "PortfolioSection"
        elif any(kw in text for kw in ["team", "our people"]):
            return "TeamSection"
        elif any(kw in text for kw in ["testimonial", "review"]):
            return "TestimonialsSection"
        elif any(kw in text for kw in ["price", "plan"]):
            return "PricingSection"
        elif any(kw in text for kw in ["faq", "question"]):
            return "FAQSection"
        else:
            return "ContentSection"

    def _organize_sections(self, content: SiteContent) -> List[Dict[str, Any]]:
        """Organize content into logical sections."""
        organized = []

        # Group by headings
        current_section = {"title": "Hero", "content": [], "level": 0}

        for section in content.sections:
            if section["level"] == 1:
                if current_section["content"]:
                    organized.append(current_section)
                current_section = {"title": section["text"], "content": [], "level": 1}
            elif section["level"] > current_section["level"]:
                current_section["content"].append(section["text"])

        if current_section["content"]:
            organized.append(current_section)

        return organized

    def _detect_features(self, text: str, html: str) -> List[str]:
        """Detect required features."""
        features = []

        feature_map = {
            "dark_mode": ["dark mode", "theme toggle", "night mode"],
            "multi_language": ["lang=", "language", "translate"],
            "search": ["search", "find"],
            "blog": ["blog", "article", "post"],
            "ecommerce": ["cart", "shop", "product", "checkout"],
            "booking": ["book", "reservation", "appointment", "schedule"],
            "contact_form": ["contact", "message", "email"],
            "social_media": ["facebook", "twitter", "instagram", "linkedin"],
            "video": ["video", "youtube", "vimeo"],
            "gallery": ["gallery", "portfolio", "images"],
            "testimonials": ["testimonial", "review", "rating"],
            "faq": ["faq", "question", "answer"],
            "pricing": ["price", "plan", "subscription"],
            "authentication": ["login", "signup", "register"],
            "dashboard": ["dashboard", "account", "profile"]
        }

        for feature, keywords in feature_map.items():
            if any(kw in text or kw in html for kw in keywords):
                features.append(feature)

        return features

    def _detect_tech_stack(self, html: str) -> List[str]:
        """Detect technologies used."""
        stack = []

        tech_indicators = {
            "react": ["react", "reactdom", "_react"],
            "vue": ["vue", "vuerouter"],
            "angular": ["angular", "ng-app"],
            "next": ["next"],
            "nuxt": ["nuxt"],
            "jquery": ["jquery", "$("],
            "bootstrap": ["bootstrap"],
            "tailwind": ["tailwind"],
            "gsap": ["gsap", "scrolltrigger"],
            "three": ["three.js", "threejs"],
            "wordpress": ["wp-content", "wordpress"],
            "shopify": ["shopify"],
            "squarespace": ["squarespace"],
            "wix": ["wix"]
        }

        html_lower = html.lower()
        for tech, indicators in tech_indicators.items():
            if any(ind in html_lower for ind in indicators):
                stack.append(tech)

        return stack

    def _extract_navigation(self, links: List[Dict]) -> List[Dict[str, str]]:
        """Extract navigation structure."""
        nav = []

        for link in links[:10]:  # Top 10 links
            if link["href"] and not link["href"].startswith("#"):
                nav.append({
                    "label": link["text"] or link.get("title", "Link"),
                    "url": link["href"]
                })

        return nav

    def _detect_forms(self, html: str) -> List[Dict[str, Any]]:
        """Detect forms."""
        forms = []

        form_patterns = [
            r'<form[^>]*action="([^"]*)"',
            r'<input[^>]*name="([^"]*)"',
            r'<textarea',
            r'<button'
        ]

        has_form = any(re.search(pattern, html, re.IGNORECASE) for pattern in form_patterns)

        if has_form:
            forms.append({
                "type": "contact",
                "fields": ["name", "email", "message"],
                "suggested_component": "ContactForm"
            })

        return forms

    def _detect_interactive(self, html: str) -> List[str]:
        """Detect interactive elements."""
        interactive = []

        if re.search(r'onclick|addEventListener', html, re.IGNORECASE):
            interactive.append("javascript_events")

        if re.search(r'animation|transition', html, re.IGNORECASE):
            interactive.append("css_animations")

        if re.search(r'carousel|slider|swiper', html, re.IGNORECASE):
            interactive.append("carousel")

        if re.search(r'modal|popup|dialog', html, re.IGNORECASE):
            interactive.append("modal")

        if re.search(r'tab|accordion', html, re.IGNORECASE):
            interactive.append("tabs")

        return interactive

    def _calculate_seo_score(self, content: SiteContent) -> float:
        """Calculate SEO score (0-1)."""
        score = 0.0

        # Title (20 points)
        if content.title:
            score += 0.2
            if len(content.title) >= 30 and len(content.title) <= 60:
                score += 0.1

        # Meta description (15 points)
        if content.description:
            score += 0.15
            if len(content.description) >= 120 and len(content.description) <= 160:
                score += 0.1

        # Headings (20 points)
        if content.sections:
            score += 0.2
            if any(s["level"] == 1 for s in content.sections):
                score += 0.1

        # Images with alt (15 points)
        if content.images:
            alt_count = sum(1 for img in content.images if img.get("alt"))
            alt_ratio = alt_count / len(content.images)
            score += 0.15 * alt_ratio

        # Content length (10 points)
        if len(content.text) > 500:
            score += 0.1

        # Meta tags (10 points)
        if content.metadata.get("keywords") or content.metadata.get("og:title"):
            score += 0.1

        return min(score, 1.0)

    def _check_mobile_responsive(self, html: str) -> bool:
        """Check if site is mobile responsive."""
        indicators = [
            'viewport',
            'media',
            '@media',
            'responsive',
            'flex',
            'grid'
        ]

        html_lower = html.lower()
        return sum(ind in html_lower for ind in indicators) >= 3

    def _generate_recommendations(
        self,
        site_type: SiteType,
        design_style: DesignStyle,
        features: List[str],
        seo_score: float
    ) -> List[str]:
        """Generate improvement recommendations."""
        recommendations = []

        # Tech stack recommendations
        recommendations.append("Use React 19 + TypeScript for type safety")
        recommendations.append("Use Next.js 15 for SEO and performance")
        recommendations.append("Use Tailwind CSS for rapid styling")
        recommendations.append("Use Framer Motion for smooth animations")
        recommendations.append("Use GSAP for complex animations")

        # Feature recommendations
        if "dark_mode" not in features:
            recommendations.append("Add dark mode toggle")

        if "multi_language" not in features:
            recommendations.append("Add multi-language support (i18n)")

        if seo_score < 0.7:
            recommendations.append("Improve SEO: add meta tags, structured data")

        # Design recommendations
        if design_style == DesignStyle.LUXURY:
            recommendations.append("Use gold accents (#D4AF37) and dark backgrounds")
            recommendations.append("Use serif fonts for headings (Playfair Display)")
        elif design_style == DesignStyle.TECH:
            recommendations.append("Use gradients and glassmorphism")
            recommendations.append("Add subtle glow effects")

        # Platform recommendations
        recommendations.append("Create React Native app for Android")
        recommendations.append("Integrate Firebase for backend")
        recommendations.append("Add PWA support for offline mode")

        return recommendations


# Singleton
_analyzer: Optional[SiteAnalyzer] = None

def get_analyzer() -> SiteAnalyzer:
    """Get singleton analyzer."""
    global _analyzer
    if _analyzer is None:
        _analyzer = SiteAnalyzer()
    return _analyzer


def analyze_site(content: SiteContent) -> SiteAnalysis:
    """Convenience function to analyze site."""
    analyzer = get_analyzer()
    return analyzer.analyze(content)
