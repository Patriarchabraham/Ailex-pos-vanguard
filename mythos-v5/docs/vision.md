# AILEX Vision — Visual Intelligence Module

Analyze any website, generate images, create and edit videos — all from the command line or Python API.

---

## Overview

```
Website/Image/Video
        │
        ▼
  WebCapture ──── fetch HTML, CSS, images, colors, fonts, tech stack
        │
        ▼
  VisualAnalyzer ─ Claude Vision: style, mood, issues, improvement prompt
        │
        ├──► ImageCraft ── generate / alter / improve / upscale (Flux, SDXL)
        └──► VideoCraft ── generate / animate / extract frames (Wan 2.1, LTX, SVD)
```

---

## Quick Start

### Install vision dependencies

```bash
pip install requests beautifulsoup4 replicate

# Termux (Android) — Pillow needs pkg:
pkg install python-pillow

# Linux/macOS
pip install Pillow
```

### Set API keys

```bash
export ANTHROPIC_API_KEY=sk-ant-...      # for Claude Vision analysis
export REPLICATE_API_TOKEN=r8_...        # for image + video generation
```

Get a Replicate key at [replicate.com](https://replicate.com) — first 500 predictions free.

---

## CLI Commands

```bash
# Analyze any website
python -m ailex_vision.cli analyze  https://stripe.com

# Analyze + generate improved images
python -m ailex_vision.cli recreate https://apple.com --n 3

# Generate image from text
python -m ailex_vision.cli generate "a cyberpunk city at night, neon lights, rain"
python -m ailex_vision.cli generate "minimalist product photo" --width 1024 --height 1024

# Generate video from text
python -m ailex_vision.cli video "ocean waves crashing on rocks, golden hour, drone shot"
python -m ailex_vision.cli video "time-lapse of city traffic" --duration 8

# Edit an existing image
python -m ailex_vision.cli alter  photo.jpg "make the background white and add dramatic lighting"

# Upscale and enhance an image (4x)
python -m ailex_vision.cli improve photo.jpg

# Animate a still image to video
python -m ailex_vision.cli animate design.png --prompt "smooth parallax effect"
python -m ailex_vision.cli animate product.jpg --duration 5

# Website → promotional video
python -m ailex_vision.cli web2vid https://vercel.com
```

---

## Supported Models

### Image Generation (via Replicate)

| Model | Speed | Quality | Best for |
|-------|-------|---------|---------|
| `black-forest-labs/flux-schnell` | Fast (2-4s) | Good | Iteration, prototyping |
| `black-forest-labs/flux-dev` | Slow (20-40s) | Excellent | Final output |
| `stability-ai/sdxl` | Medium | Good | Specific styles |
| `timothybrooks/instruct-pix2pix` | Medium | Good | Image editing |
| `nightmareai/real-esrgan` | Fast | Excellent | 4× upscaling |

### Video Generation (via Replicate)

| Model | Type | Duration | Quality |
|-------|------|---------|---------|
| `wan-video/wan2.1-t2v-480p` | Text→Video | 5-10s | High |
| `wan-video/wan2.1-i2v-480p` | Image→Video | 5s | High |
| `lightricks/ltx-video` | Text→Video | 2-10s | Very high |
| `stability-ai/stable-video-diffusion` | Image→Video | 4s | Good |
| `minimax/video-01` | Text→Video | 6s | Very high |

---

## Python API

```python
from ailex_vision import VisualPipeline

pipeline = VisualPipeline(
    replicate_key="r8_...",
    anthropic_key="sk-ant-...",
)

# Analyze a website
report = pipeline.analyze_website("https://apple.com")
print(report.analysis.description)
print(report.analysis.improvement_prompt)
print(report.snapshot.colors)

# Recreate with AI
report = pipeline.recreate_website("https://stripe.com", n_images=3)
for gen in report.generations:
    print(f"Generated: {gen.output_path}")

# Generate image
result = pipeline.generate_image(
    prompt="a futuristic neural network visualization, dark background, glowing nodes",
    width=1344, height=768,    # 16:9
)
print(result.output_path)

# Generate video
result = pipeline.generate_video(
    prompt="satellite view of Earth rotating, clouds moving, cinematic",
    duration=8,
    model="wan_t2v",
)
print(result.output_path)

# Edit image
result = pipeline.alter_image(
    "logo.png",
    "make the background transparent and add a subtle glow effect"
)
print(result.output_path)

# Improve/upscale
result = pipeline.improve_image("photo_low_res.jpg")
print(result.output_path)   # 4x upscaled version

# Animate still image
result = pipeline.animate_image(
    "product.jpg",
    prompt="product rotating slowly on a white background",
    duration=5
)
print(result.output_path)

# Website → video
report = pipeline.website_to_video("https://vercel.com")
print(report.videos[0].output_url)

# Analyze + improve an image
analysis, result = pipeline.analyze_and_improve("design.jpg")
print(f"Style: {analysis.style}")
print(f"Issues: {analysis.issues}")
print(f"Improved: {result.output_path}")
```

---

## Individual Components

### WebCapture

```python
from ailex_vision import WebCapture

capture = WebCapture(
    timeout=15,
    max_images=20,
    download_images=True,
)

snap = capture.capture("https://figma.com")
print(snap.title)          # "Figma: The Collaborative Interface Design Tool"
print(snap.tech_stack)     # ["React", "Tailwind"]
print(snap.colors)         # ["#1e1e1e", "#f24e1e", ...]
print(snap.fonts)          # ["Inter", "system-ui"]
print(snap.layout_hints)   # ["flexbox layout", "responsive design"]
print(len(snap.images))    # 12
```

### VisualAnalyzer

```python
from ailex_vision import VisualAnalyzer

analyzer = VisualAnalyzer()

# Analyze local file
analysis = analyzer.analyze_image_file("screenshot.png")
print(analysis.style)             # "minimalist, dark"
print(analysis.dominant_mood)     # "professional"
print(analysis.issues)            # ["low contrast in footer", ...]
print(analysis.improvement_prompt)  # Ready-to-use Flux prompt
print(analysis.recreation_prompt)   # Prompt to recreate from scratch

# Analyze from URL
analysis = analyzer.analyze_image_url("https://example.com/hero.jpg")
```

### ImageCraft

```python
from ailex_vision import ImageCraft

craft = ImageCraft(backend="replicate")  # or "together", "demo"

# Generate
result = craft.generate(
    "product mockup on marble surface, natural light, 4k",
    width=1024, height=1024
)

# Upscale 4x
result = craft.improve("photo.jpg")

# Edit with instructions
result = craft.alter("photo.jpg", "convert to black and white with high contrast")

# Generate from analysis
from ailex_vision import VisualAnalyzer
analysis = VisualAnalyzer().analyze_image_file("original.jpg")
result   = craft.recreate_from_analysis(analysis, improved=True)
```

### VideoCraft

```python
from ailex_vision import VideoCraft

vc = VideoCraft()

# Text to video
result = vc.generate("tropical beach at sunset, waves, palm trees", duration=5)

# Image to video
result = vc.from_image("product.jpg", prompt="rotate 360 degrees", duration=5)

# Extract frames from video
frames = vc.extract_frames("output.mp4", fps=2, max_frames=30)
print(f"Extracted {len(frames)} frames to {frames[0]}")

# Get video info
info = vc.get_video_info("output.mp4")
```

---

## Output Files

All generated files are saved to `~/ailex_vision/`:

```
~/ailex_vision/
├── captures/     ← downloaded images from websites
├── generated/    ← AI-generated images
└── videos/
    ├── *.mp4     ← generated videos
    └── frames/   ← extracted video frames
```

---

## Without API Keys (Demo Mode)

All operations work in demo mode without API keys — no files are generated but the full pipeline runs:

```bash
# No keys needed for demo
python -m ailex_vision.cli generate "a futuristic city"
# → AILEX VISION [DEMO] | Backend: demo | NOTE: Demo mode — set REPLICATE_API_TOKEN

python -m ailex_vision.cli analyze https://example.com
# → Full analysis still runs (web capture + HTML parsing work without keys)
```

---

## Testing

```bash
python -m ailex_vision.tests -v   # 21 tests
```

---

## Claude Design Integration

AILEX Vision integrates with **Claude Design** (Anthropic Labs, launched April 17 2026) via the Claude Opus 4.7 API to generate production-ready UI/UX code.

### What Claude Design generates

| Type | Output | Use case |
|------|--------|---------|
| `html` | Complete HTML + CSS document | Landing pages, components, prototypes |
| `react` | TypeScript React component + Tailwind | Production components |
| `svg` | SVG illustration with CSS animations | Icons, logos, illustrations |
| `css` | Design system CSS variables | Style guides |
| `design_system` | JSON tokens + CSS custom properties | Brand systems |
| `wireframe` | Grey-scale HTML wireframe with annotations | UX planning |
| `slide` | 16:9 HTML presentation slide | Presentations |
| `pitch_deck` | Complete 8-10 slide HTML deck with navigation | Investor decks |

### CLI

```bash
# Generate HTML design from description
python -m ailex_vision.cli design "a modern SaaS pricing page with freemium tiers" --type html

# Generate React component
python -m ailex_vision.cli design "a card component with avatar and hover state" --type react

# Generate SVG illustration
python -m ailex_vision.cli design "a friendly robot mascot icon" --type svg

# Generate design system
python -m ailex_vision.cli design "AI startup brand" --type design_system

# Generate wireframe
python -m ailex_vision.cli design "checkout flow for e-commerce" --type wireframe

# Generate pitch deck
python -m ailex_vision.cli design "AI coding assistant startup" --type pitch_deck

# Redesign an existing website
python -m ailex_vision.cli design https://stripe.com --type html

# Critique a design
python -m ailex_vision.cli critique https://example.com
python -m ailex_vision.cli critique design.png
```

### Python API

```python
from ailex_vision import ClaudeDesign

cd = ClaudeDesign()  # uses ANTHROPIC_API_KEY

# Generate landing page
result = cd.generate_html("a dark SaaS landing page with purple accents")
print(result.saved_path)   # ~/ailex_vision/designs/dark_saas_landing_page_xxx.html

# Generate React component
result = cd.generate_react("an animated pricing card with toggle")
print(result.code)          # TypeScript JSX

# Generate SVG
result = cd.generate_svg("an abstract neural network visualization")
print(result.code)          # SVG with animations

# Generate design system
result = cd.generate_design_system("Acme AI — futuristic, dark, purple")
print(result.code)          # CSS custom properties + JSON tokens

# Generate pitch deck
result = cd.generate_pitch_deck("NeuroCode: AI pair programmer for enterprise")
# → 10-slide HTML deck with navigation, saved to designs/

# Critique a design
result = cd.critique(image_path="screenshot.png")
print(result.critique)      # Detailed critique with code fixes
print(result.suggestions)   # Specific improvements

# Full pipeline: analyze website + generate improved Claude Design version
from ailex_vision import VisualPipeline
pl = VisualPipeline()
report = pl.design_website("https://linear.app")
print(report.designs[0].saved_path)    # improved HTML saved
print(report.designs[0].code[:500])    # the generated code

# Direct prompt → design
result = pl.design_from_prompt(
    "modern dark dashboard with sidebar and charts",
    output_type="html"
)
```

### Generated files

All Claude Design outputs are saved to `~/ailex_vision/designs/`:
```
~/ailex_vision/designs/
  dark_saas_landing_page_1777095613.html
  animated_pricing_card_1777095614.tsx
  neural_network_1777095615.svg
  acme_ai_design_system_1777095616.css
  neurocode_pitch_deck_1777095617.html
```

### Note on Claude Design API

The official Claude Design API (for direct integration with the Claude Design product) was announced as "coming in weeks" as of April 2026. When available, this module will be updated to use the native endpoints. Currently uses Claude Opus 4.7 via the standard Messages API.

### Without ANTHROPIC_API_KEY

Demo mode generates a beautiful dark HTML template without API calls:
```bash
python -m ailex_vision.cli design "my startup landing page" --type html
# → Generates demo HTML saved to ~/ailex_vision/designs/
```
