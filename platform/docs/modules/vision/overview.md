# AILEX Vision — Module Overview

13 modules covering visual intelligence: website analysis, image/video generation, design generation, and accessibility auditing.

## Module Map

```
URL/Image/Video
      │
      ▼
WebCapture ──────── Fetch HTML, CSS, images, fonts, colors, tech stack
      │
      ├──► VisualAnalyzer ── Claude Vision: style, mood, issues, prompts
      │
      ├──► SiteArchitect ─── Plan + generate complete multi-page sites
      │         │
      │         └── generate_shared_css() + generate_page() per page
      │
      ├──► ClaudeDesign ──── HTML/React/SVG/pitch decks via Claude Design
      │
      ├──► ImageCraft ──────── Flux Schnell/Dev, SDXL, img2img, upscale
      │
      ├──► VideoCraft ──────── Wan 2.1, LTX, SVD, image→video
      │
      ├──► DesignToCode ────── Screenshot/mockup → HTML/React
      │
      ├──► DiagramGenerator ── Architecture/ERD/flowcharts (Mermaid.js)
      │
      ├──► AccessibilityAuditor ── WCAG 2.1 automated audit
      │
      └──► DesignSystemExtractor ── Extract tokens → JSON + CSS vars
```

## Quick Examples

```bash
# Analyse website
python -m ailex_vision.cli analyze https://stripe.com

# Generate complete multi-page site
python -m ailex_vision.cli site "AI startup — clean, modern, premium"

# Recreate existing site as multi-page
python -m ailex_vision.cli site https://example.com

# Claude Design: generate HTML
python -m ailex_vision.cli design "pricing page with 3 tiers"

# Generate image
python -m ailex_vision.cli generate "futuristic city at night, neon lights"

# Generate video
python -m ailex_vision.cli video "ocean waves at golden hour"

# Edit image
python -m ailex_vision.cli alter photo.jpg "make background white"

# Convert screenshot to code
python -m ailex_vision.cli design mockup.png --type react

# Accessibility audit
python -m ailex_vision.cli critique https://example.com
```

## Python API

```python
from ailex_vision import VisualPipeline

pipeline = VisualPipeline(
    replicate_key=os.getenv("REPLICATE_API_TOKEN"),
    anthropic_key=os.getenv("ANTHROPIC_API_KEY"),
)

# Full website recreation
report = pipeline.recreate_website("https://example.com", n_images=3)
print(pipeline.format_report(report))

# Generate image
result = pipeline.generate_image("a professional logo, minimal")
print(f"Saved: {result.output_path}")

# Generate video
result = pipeline.generate_video("product demo animation", duration=8)
print(f"URL: {result.output_url}")
```
