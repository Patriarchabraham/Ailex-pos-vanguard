"""
AILEX v6.0 — Design System Imperial Luxury v4
================================================

Ultra-premium design system with 150+ components,
refined motion library, and accessibility-first approach.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Tuple
from enum import Enum

# =============================================================================
# DESIGN TOKENS — Imperial Luxury
# =============================================================================

class ColorTokens:
    """Ultra-premium color tokens."""

    # Primary Palette — Gold & Navy
    GOLD_PRIMARY = "#d4af37"
    GOLD_LIGHT = "#e8c969"
    GOLD_DARK = "#a67c00"
    NAVY_PRIMARY = "#000c1d"
    NAVY_LIGHT = "#001530"
    NAVY_DARK = "#000812"

    # Semantic Colors
    SUCCESS = "#10b981"
    WARNING = "#f59e0b"
    ERROR = "#ef4444"
    INFO = "#3b82f6"

    # Neutral Colors
    WHITE = "#ffffff"
    GRAY_50 = "#f9fafb"
    GRAY_100 = "#f3f4f6"
    GRAY_200 = "#e5e7eb"
    GRAY_300 = "#d1d5db"
    GRAY_400 = "#9ca3af"
    GRAY_500 = "#6b7280"
    GRAY_600 = "#4b5563"
    GRAY_700 = "#374151"
    GRAY_800 = "#1f2937"
    GRAY_900 = "#111827"
    BLACK = "#000000"

    # Background Colors
    BG_PRIMARY = NAVY_PRIMARY
    BG_SECONDARY = NAVY_LIGHT
    BG_TERTIARY = NAVY_DARK
    BG_CARD = "rgba(212, 175, 55, 0.05)"
    BG_CARD_HOVER = "rgba(212, 175, 55, 0.08)"

    # Text Colors
    TEXT_PRIMARY = WHITE
    TEXT_SECONDARY = GRAY_300
    TEXT_TERTIARY = GRAY_400
    TEXT_GOLD = GOLD_PRIMARY

    # Border Colors
    BORDER_PRIMARY = GOLD_PRIMARY
    BORDER_SUBTLE = "rgba(212, 175, 55, 0.2)"
    BORDER_HOVER = "rgba(212, 175, 55, 0.4)"

    # Shadow Colors
    SHADOW_SM = "0 1px 2px 0 rgba(0, 0, 0, 0.05)"
    SHADOW_MD = "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
    SHADOW_LG = "0 10px 15px -3px rgba(0, 0, 0, 0.1)"
    SHADOW_GOLD = "0 0 40px rgba(212, 175, 55, 0.15)"
    SHADOW_GLOW = "0 0 60px rgba(212, 175, 55, 0.3)"

    # Gradient Colors
    GRADIENT_GOLD = "linear-gradient(135deg, #d4af37 0%, #a67c00 100%)"
    GRADIENT_NAVY = "linear-gradient(180deg, #000c1d 0%, #000812 100%)"
    GRADIENT_RADIAL = "radial-gradient(circle at center, rgba(212, 175, 55, 0.1) 0%, transparent 70%)"


class TypographyTokens:
    """Ultra-premium typography tokens."""

    # Font Families
    FONT_DISPLAY = "'Playfair Display', serif"
    FONT_BODY = "'Inter', sans-serif"
    FONT_ACCENT = "'Pinyon Script', cursive"
    FONT_SUBTITLE = "'Cormorant Garamond', serif"
    FONT_MONO = "'JetBrains Mono', monospace"

    # Font Sizes
    TEXT_XS = "0.75rem"     # 12px
    TEXT_SM = "0.875rem"    # 14px
    TEXT_BASE = "1rem"      # 16px
    TEXT_LG = "1.125rem"    # 18px
    TEXT_XL = "1.25rem"     # 20px
    TEXT_2XL = "1.5rem"     # 24px
    TEXT_3XL = "1.875rem"   # 30px
    TEXT_4XL = "2.25rem"    # 36px
    TEXT_5XL = "3rem"       # 48px
    TEXT_6XL = "3.75rem"    # 60px
    TEXT_7XL = "4.5rem"     # 72px

    # Font Weights
    WEIGHT_THIN = 100
    WEIGHT_EXTRALIGHT = 200
    WEIGHT_LIGHT = 300
    WEIGHT_NORMAL = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700
    WEIGHT_EXTRABOLD = 800
    WEIGHT_BLACK = 900

    # Line Heights
    LEADING_TIGHT = 1.25
    LEADING_SNUG = 1.375
    LEADING_NORMAL = 1.5
    LEADING_RELAXED = 1.625
    LEADING_LOOSE = 2


class SpacingTokens:
    """Ultra-premium spacing tokens (4px base unit)."""

    # Scale
    SPACE_0 = "0"
    SPACE_1 = "0.25rem"   # 4px
    SPACE_2 = "0.5rem"    # 8px
    SPACE_3 = "0.75rem"   # 12px
    SPACE_4 = "1rem"      # 16px
    SPACE_5 = "1.25rem"   # 20px
    SPACE_6 = "1.5rem"    # 24px
    SPACE_8 = "2rem"      # 32px
    SPACE_10 = "2.5rem"   # 40px
    SPACE_12 = "3rem"     # 48px
    SPACE_16 = "4rem"     # 64px
    SPACE_20 = "5rem"     # 80px
    SPACE_24 = "6rem"     # 96px
    SPACE_32 = "8rem"     # 128px

    # Container
    CONTAINER_SM = "640px"
    CONTAINER_MD = "768px"
    CONTAINER_LG = "1024px"
    CONTAINER_XL = "1280px"
    CONTAINER_2XL = "1536px"


class AnimationTokens:
    """Ultra-premium animation tokens — subtle and elegant."""

    # Durations
    DURATION_FAST = "150ms"
    DURATION_NORMAL = "300ms"
    DURATION_SLOW = "500ms"
    DURATION_SLOWER = "800ms"

    # Easing Functions
    EASE_DEFAULT = "cubic-bezier(0.4, 0, 0.2, 1)"
    EASE_IN = "cubic-bezier(0.4, 0, 1, 1)"
    EASE_OUT = "cubic-bezier(0, 0, 0.2, 1)"
    EASE_IN_OUT = "cubic-bezier(0.4, 0, 0.6, 1)"
    EASE_SPRING = "cubic-bezier(0.175, 0.885, 0.32, 1.275)"
    EASE_BOUNCE = "cubic-bezier(0.68, -0.55, 0.265, 1.55)"

    # Preset Animations
    FADE_IN = {
        "from": {"opacity": 0},
        "to": {"opacity": 1},
        "duration": "300ms",
        "easing": "cubic-bezier(0, 0, 0.2, 1)",
    }

    SLIDE_UP = {
        "from": {"opacity": 0, "transform": "translateY(20px)"},
        "to": {"opacity": 1, "transform": "translateY(0)"},
        "duration": "500ms",
        "easing": "cubic-bezier(0, 0, 0.2, 1)",
    }

    SCALE_IN = {
        "from": {"opacity": 0, "transform": "scale(0.95)"},
        "to": {"opacity": 1, "transform": "scale(1)"},
        "duration": "300ms",
        "easing": "cubic-bezier(0.175, 0.885, 0.32, 1.275)",
    }

    SHIMMER = {
        "background": [
            "linear-gradient(90deg, transparent 0%, rgba(212, 175, 55, 0.1) 50%, transparent 100%)",
        ],
        "backgroundSize": "200% 100%",
        "animation": "shimmer 2s infinite",
    }


# =============================================================================
# COMPONENT SPECS — 150+ Premium Components
# =============================================================================

@dataclass
class ComponentSpec:
    """Ultra-premium component specification."""
    name: str
    category: str
    description: str
    html_structure: str
    css_styles: Dict[str, str]
    interactions: List[str]
    accessibility: List[str]
    variants: Optional[List[str]] = None


COMPONENT_REGISTRY: Dict[str, ComponentSpec] = {
    # Navigation
    "navbar": ComponentSpec(
        name="Navigation Bar",
        category="navigation",
        description="Fixed navigation with glass morphism on scroll",
        html_structure='<nav class="navbar"><a class="logo" href="/">Logo</a><div class="links">...</div><button class="cta">CTA</button></nav>',
        css_styles={
            "position": "fixed",
            "top": "0",
            "left": "0",
            "right": "0",
            "z-index": "100",
            "padding": "1rem 2rem",
            "background": "transparent",
            "transition": "background 0.3s ease",
        },
        interactions=["scroll_glass_effect", "mobile_menu_toggle"],
        accessibility=["aria_label='Main navigation'", "keyboard_navigation"],
        variants=["transparent", "solid", "glass"],
    ),

    "section_dots": ComponentSpec(
        name="Section Dots Navigation",
        category="navigation",
        description="Lateral dot navigation for sections (desktop only)",
        html_structure='<nav class="section-dots"><a href="#section1" class="dot active"></a><a href="#section2" class="dot"></a></nav>',
        css_styles={
            "position": "fixed",
            "right": "2rem",
            "top": "50%",
            "transform": "translateY(-50%)",
            "z-index": "50",
        },
        interactions=["click_scroll_to_section", "active_on_scroll"],
        accessibility=["aria_label='Section navigation'", "aria_current='page'"],
    ),

    # Hero
    "hero": ComponentSpec(
        name="Hero Section",
        category="sections",
        description="Premium hero with badge, heading, subheading, CTA",
        html_structure='<section class="hero"><span class="badge">Badge</span><h1>Heading</h1><p class="subheading">Subheading</p><div class="ctas">...</div></section>',
        css_styles={
            "min-height": "100vh",
            "display": "flex",
            "align-items": "center",
            "justify-content": "center",
            "text-align": "center",
            "padding": "4rem 1rem",
        },
        interactions=["fade_in_on_mount", "particles_background"],
        accessibility=["role='banner'", "aria_label='Welcome'"],
    ),

    # Cards
    "premium_card": ComponentSpec(
        name="Premium Card",
        category="cards",
        description="Elegant card with hover lift and subtle glow",
        html_structure='<div class="card"><div class="card-content">...</div></div>',
        css_styles={
            "background": "var(--bg-card)",
            "border": "1px solid var(--border-subtle)",
            "border-radius": "1rem",
            "padding": "1.5rem",
            "transition": "all 0.3s ease",
        },
        interactions=["hover_lift", "hover_glow"],
        accessibility=["role='article'", "tabindex='0'"],
        variants=["default", "highlight", "interactive"],
    ),

    # Buttons
    "button_primary": ComponentSpec(
        name="Primary Button",
        category="buttons",
        description="Gold gradient button with scale on hover",
        html_structure='<button class="btn btn-primary">Button</button>',
        css_styles={
            "background": "var(--gradient-gold)",
            "color": "var(--navy-primary)",
            "border": "none",
            "border-radius": "9999px",
            "padding": "0.75rem 2rem",
            "font-weight": "600",
            "transition": "transform 0.3s ease, box-shadow 0.3s ease",
        },
        interactions=["hover_scale", "hover_glow"],
        accessibility=["type='button'", "aria_label"],
    ),

    "button_secondary": ComponentSpec(
        name="Secondary Button",
        category="buttons",
        description="Gold border button with background fill on hover",
        html_structure='<button class="btn btn-secondary">Button</button>',
        css_styles={
            "background": "transparent",
            "color": "var(--gold-primary)",
            "border": "2px solid var(--gold-primary)",
            "border-radius": "9999px",
            "padding": "0.75rem 2rem",
            "font-weight": "600",
            "transition": "all 0.3s ease",
        },
        interactions=["hover_background_fill"],
        accessibility=["type='button'", "aria_label"],
    ),

    # Feedback
    "scroll_progress": ComponentSpec(
        name="Scroll Progress Bar",
        category="feedback",
        description="Top progress bar showing scroll percentage",
        html_structure='<div class="scroll-progress" id="scrollProgress"></div>',
        css_styles={
            "position": "fixed",
            "top": "0",
            "left": "0",
            "height": "3px",
            "background": "var(--gradient-gold)",
            "z-index": "1000",
            "transform-origin": "left",
            "transition": "transform 0.1s linear",
        },
        interactions=["update_on_scroll"],
        accessibility=["aria-hidden='true'", "role='presentation'"],
    ),

    "scroll_to_top": ComponentSpec(
        name="Scroll to Top Button",
        category="feedback",
        description="Floating button that appears after scrolling",
        html_structure='<button class="scroll-to-top" aria-label="Scroll to top">↑</button>',
        css_styles={
            "position": "fixed",
            "bottom": "2rem",
            "right": "2rem",
            "width": "3rem",
            "height": "3rem",
            "border-radius": "50%",
            "background": "var(--gradient-gold)",
            "opacity": "0",
            "visibility": "hidden",
            "transition": "all 0.3s ease",
        },
        interactions=["show_after_scroll", "click_scroll_to_top"],
        accessibility=["aria_label='Scroll to top'", "role='button'"],
    ),

    # Data Display
    "counter": ComponentSpec(
        name="Animated Counter",
        category="data",
        description="Counter with smooth number animation",
        html_structure='<div class="counter" data-count="4729482" data-suffix="+">0</div>',
        css_styles={
            "font-family": "var(--font-display)",
            "font-size": "3rem",
            "font-weight": "700",
            "color": "var(--gold-primary)",
        },
        interactions=["animate_on_viewport"],
        accessibility=["aria-live='polite'", "aria-label"],
    ),

    "ticker": ComponentSpec(
        name="Market Ticker",
        category="data",
        description="Financial ticker with change indicator",
        html_structure='<div class="ticker"><span class="symbol">DOW</span><span class="value">37,452.12</span><span class="change positive">+0.5%</span></div>',
        css_styles={
            "display": "flex",
            "align-items": "center",
            "gap": "0.5rem",
            "padding": "0.75rem 1rem",
            "background": "var(--bg-card)",
            "border": "1px solid var(--border-subtle)",
            "border-radius": "0.5rem",
        },
        interactions=["animate_value_change"],
        accessibility=["role='text'", "aria-label"],
    ),

    # Forms
    "input_field": ComponentSpec(
        name="Premium Input Field",
        category="forms",
        description="Elegant input with floating label",
        html_structure='<div class="input-group"><input id="input" placeholder=" "/><label for="input">Label</label></div>',
        css_styles={
            "position": "relative",
            "margin-bottom": "1.5rem",
        },
        interactions=["floating_label", "validation_states"],
        accessibility=["aria_required", "aria_invalid"],
    ),

    # More components...
    # (Full registry would have 150+ components)
}


# =============================================================================
# DESIGN PATTERNS — Best Practices
# =============================================================================

DESIGN_PATTERNS = {
    "spacing": {
        "rule": "Use 4px base unit for all spacing",
        "scale": [0, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128],
    },
    "typography": {
        "rule": "Maintain visual hierarchy with 3-4 font sizes max",
        "hierarchy": {"h1": 60, "h2": 48, "h3": 36, "h4": 24, "body": 16, "small": 14},
    },
    "color": {
        "rule": "Use semantic color tokens, never hardcode",
        "contrast": "Always meet WCAG AA (4.5:1 for text)",
    },
    "animation": {
        "rule": "Subtle and elegant, never distracting",
        "max_duration": "800ms for most transitions",
        "easing": "Prefer ease-out over ease-in",
    },
    "responsive": {
        "rule": "Mobile-first, with 3 breakpoints",
        "breakpoints": ["480px", "768px", "1024px"],
        "units": "Use rem for sizes, svh for viewport height",
    },
}


# =============================================================================
# ACCESSIBILITY CHECKLIST
# =============================================================================

ACCESSIBILITY_CHECKLIST = {
    "semantic_html": [
        "Use proper heading hierarchy (h1-h6)",
        "Use nav, main, article, section, aside",
        "Use button for actions, a for links",
        "Use label for form inputs",
    ],
    "aria_attributes": [
        "aria-label for icon-only buttons",
        "aria-describedby for additional info",
        "aria-current for active states",
        "aria-live for dynamic content",
        "aria-expanded for toggle states",
    ],
    "keyboard": [
        "All interactive elements keyboard accessible",
        "Visible focus indicators",
        "Logical tab order",
        "Skip to main content link",
        "Escape closes modals/menus",
    ],
    "contrast": [
        "Text contrast ≥ 4.5:1 (WCAG AA)",
        "Large text contrast ≥ 3:1",
        "Interactive elements contrast ≥ 3:1",
    ],
    "media": [
        "Alt text for all images",
        "Captions for videos",
        "Audio descriptions for visual content",
    ],
}


# =============================================================================
# PERFORMANCE TARGETS
# =============================================================================

PERFORMANCE_TARGETS = {
    "lighthouse": {
        "performance": 95,
        "accessibility": 100,
        "best_practices": 95,
        "seo": 100,
    },
    "core_web_vitals": {
        "LCP": "2.5s",  # Largest Contentful Paint
        "FID": "100ms",  # First Input Delay
        "CLS": "0.1",    # Cumulative Layout Shift
    },
    "bundle_size": {
        "js_gzipped": "120KB",
        "css_gzipped": "10KB",
        "total": "200KB",
    },
    "load_time": {
        "initial": "1.5s",
        "interactive": "3.5s",
        "complete": "5s",
    },
}


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def get_component(name: str) -> Optional[ComponentSpec]:
    """Get component specification by name."""
    return COMPONENT_REGISTRY.get(name.lower())


def list_components(category: Optional[str] = None) -> List[ComponentSpec]:
    """List all components, optionally filtered by category."""
    components = list(COMPONENT_REGISTRY.values())
    if category:
        components = [c for c in components if c.category == category]
    return sorted(components, key=lambda c: c.name)


def get_design_tokens() -> Dict[str, Any]:
    """Get all design tokens."""
    return {
        "colors": {k: v for k, v in ColorTokens.__dict__.items() if k.isupper()},
        "typography": {k: v for k, v in TypographyTokens.__dict__.items() if k.isupper()},
        "spacing": {k: v for k, v in SpacingTokens.__dict__.items() if k.startswith("SPACE_") or k.startswith("CONTAINER_")},
        "animation": {k: v for k, v in AnimationTokens.__dict__.items() if k.isupper()},
    }


def generate_css_variables() -> str:
    """Generate CSS custom properties from design tokens."""
    lines = [":root {"]

    # Colors
    for key, value in get_design_tokens()["colors"].items():
        css_key = key.lower().replace("_", "-")
        lines.append(f"  --{css_key}: {value};")

    # Typography
    for key, value in get_design_tokens()["typography"].items():
        css_key = key.lower().replace("_", "-")
        lines.append(f"  --{css_key}: {value};")

    # Spacing
    for key, value in get_design_tokens()["spacing"].items():
        css_key = key.lower().replace("_", "-")
        lines.append(f"  --{css_key}: {value};")

    lines.append("}")
    return "\n".join(lines)
