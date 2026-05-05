# SiteArchitect — `site_architect.py`

Generates complete multi-page websites. Solves the token cutoff problem by generating one page per Claude call with shared assets.

## The Problem it Solves

Single-file generation cuts off:
- Full 10-page site > 16K tokens → truncated
- CSS ends mid-rule, HTML body missing

## Solution: Plan → Share → Page per Call

```
Step 1: plan()         → JSON sitemap (3K tokens)
Step 2: shared CSS     → 6KB design system (no AI)
Step 3: shared JS      → 1KB interactions (no AI)
Step 4: per page call  → 12K tokens each → COMPLETE
Result: n × complete pages + shared.css + shared.js
```

## CLI

```bash
# New site from description
python -m ailex_vision.cli site "Imperial Foundation intergovernmental"

# Recreate existing site
python -m ailex_vision.cli site https://imperial-israeli-foundation-intergov.eu/
```

## Python API

```python
from ailex_vision import SiteArchitect
import anthropic

architect = SiteArchitect(client=anthropic.Anthropic())

# Generate complete site
site = architect.generate_site(
    description="Premium law firm — sophisticated, trustworthy",
    image_map={
        "logo":    "https://example.com/logo.png",
        "partner1":"https://example.com/john.jpg",
    },
)

print(architect.format_result(site))
# Site: Premium Law Firm
# Pages: 5 | Tokens: 48,230 | Time: 87.3s
# Output: ~/ailex_vision/sites/premium_law_firm/
#   ✓ index     — Home
#   ✓ about     — About Us
#   ✓ practice  — Practice Areas
#   ✓ team      — Our Team
#   ✓ contact   — Contact
#   → shared.css + shared.js
#   → Open: .../index.html

# Access individual pages
for page in site.pages:
    print(f"{page.spec.slug}.html: {len(page.html)} chars")

# Access the site plan
spec = site.spec
print(f"Design: {spec.design['primary_color']} | {spec.design['style']}")
print(f"Nav: {[n['label'] for n in spec.nav]}")
```

## What Each Page Gets

Every generated page includes:
- `<!DOCTYPE html>` through `</html>` — **complete, never truncated**
- `<link rel="stylesheet" href="shared.css">` — shared design system
- `<script src="shared.js"></script>` — shared interactions
- Consistent navigation (built programmatically, not by Claude)
- Consistent footer (built programmatically)
- `data-animate` attributes for scroll animations
- Mobile responsive (CSS Grid + clamp)
- Working contact form (`data-ailex` attribute)
- Internal links to all other pages

## Shared CSS Includes

- CSS custom properties (--primary, --secondary, --accent, --bg, etc.)
- Typography scale (clamp for fluid sizing)
- Layout utilities (.container, .grid-2, .grid-3, .grid-4)
- Components (.btn, .card, .badge)
- Navigation styles (sticky, blur, mobile hamburger, dropdown)
- Footer styles (grid columns, social icons)
- Animation classes (data-animate)
- Responsive breakpoints

## Shared JS Includes

- Mobile hamburger toggle
- Active nav link detection
- Scroll animations (IntersectionObserver)
- Counter animation (`data-count` attribute)
- Form handling (`data-ailex` attribute → success message)

## Demo Mode (no API key)

```python
architect = SiteArchitect()  # no client
site = architect.generate_site("my company")
# Generates 4-page demo site (home/about/services/contact)
# Uses template-based HTML, no Claude calls
```

## Output Directory Structure

```
~/ailex_vision/sites/my_company/
  index.html      # Home page
  about.html      # About page
  services.html   # Services page
  contact.html    # Contact page
  shared.css      # Design system (6KB)
  shared.js       # Interactions (1KB)
```
