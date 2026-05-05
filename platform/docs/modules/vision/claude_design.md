# ClaudeDesign — `claude_design.py`

Generate UI/UX code using Claude Design (Anthropic Labs, April 2026).

## Output Types

| Type | Output | Use case |
|------|--------|---------|
| `html` | Complete HTML + CSS document | Landing pages, prototypes |
| `react` | TypeScript component + Tailwind | Production components |
| `svg` | SVG with CSS animations | Icons, logos, illustrations |
| `css` | Design system CSS variables | Style guides |
| `design_system` | JSON tokens + CSS vars | Brand systems |
| `wireframe` | Greyscale HTML wireframe | UX planning |
| `slide` | 16:9 HTML presentation | Slides |
| `pitch_deck` | 8-10 slides with JS navigation | Investor decks |

## CLI

```bash
# HTML page
python -m ailex_vision.cli design "dark SaaS pricing page"

# React component
python -m ailex_vision.cli design "animated hero section" --type react

# SVG illustration
python -m ailex_vision.cli design "friendly AI robot mascot" --type svg

# Pitch deck
python -m ailex_vision.cli design "NeuroCode AI startup" --type pitch_deck

# Redesign existing website
python -m ailex_vision.cli design https://example.com --type html

# Critique a design
python -m ailex_vision.cli critique screenshot.png
python -m ailex_vision.cli critique https://example.com
```

## Python API

```python
from ailex_vision import ClaudeDesign
import anthropic

cd = ClaudeDesign(client=anthropic.Anthropic())

# Generate HTML
result = cd.generate_html("dark fintech dashboard with charts")
print(f"Saved: {result.saved_path}")
print(f"Tokens: in={result.tokens_in} out={result.tokens_out}")

# Generate React
result = cd.generate_react("user profile card with avatar")
print(result.code[:200])

# Generate design system
result = cd.generate_design_system("Acme AI — dark, purple, futuristic")
print(result.code)  # CSS variables + JSON tokens

# Generate wireframe
result = cd.generate_wireframe("e-commerce checkout flow")

# Generate pitch deck
result = cd.generate_pitch_deck("AI-powered code review tool for enterprises")

# Critique HTML
result = cd.critique(html=open("landing.html").read())
print(result.critique)
print(result.suggestions)

# Critique from image
result = cd.critique(image_path="screenshot.png")

# Improve existing HTML
result = cd.improve(html=my_html, focus="typography and spacing")

# Generate from website snapshot
from ailex_vision import WebCapture
snap   = WebCapture().capture("https://example.com")
result = cd.from_website(snap)

# Generate from visual analysis
from ailex_vision import VisualAnalyzer
analysis = VisualAnalyzer().analyze_image_file("mockup.png")
result   = cd.from_analysis(analysis, output_type="react")
```

## Mandatory Generation Rules

Every HTML generation includes:
1. Context-first: reads purpose/audience before choosing style
2. Canvas particles (density/speed matches site tone)
3. IntersectionObserver scroll animations
4. Glassmorphism cards (backdrop-filter: blur)
5. Parallax + smooth scroll + sticky header
6. Gradient text on main headings
7. Original color palette preservation
8. Real images in correct sections
9. Minimal text (2-3 sentences per card max)
10. Mobile responsive

## Output Files

All designs saved to `~/ailex_vision/designs/`:
```
dark_saas_pricing_1777099923.html
animated_hero_1777099924.tsx
ai_robot_mascot_1777099925.svg
neurocode_pitch_deck_1777099926.html
```
