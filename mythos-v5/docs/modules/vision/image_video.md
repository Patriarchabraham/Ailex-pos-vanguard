# ImageCraft & VideoCraft

## ImageCraft — `image_craft.py`

Multi-backend image generation, editing, and enhancement.

### Backends

| Backend | Key env var | Models |
|---------|-------------|--------|
| Replicate | `REPLICATE_API_TOKEN` | Flux Schnell, Flux Dev, SDXL, img2img, Real-ESRGAN |
| Together AI | `TOGETHER_API_KEY` | Flux Schnell, Flux Dev |
| Stability AI | `STABILITY_API_KEY` | SDXL, SD3 |
| Demo | none | Returns prompt without generating |

### CLI

```bash
# Generate image
python -m ailex_vision.cli generate "minimalist logo, dark background"
python -m ailex_vision.cli generate "product photo" --width 1024 --height 1024
python -m ailex_vision.cli generate "hero image" --quality    # Flux Dev

# Edit existing image
python -m ailex_vision.cli alter  photo.jpg "remove background, add glow"
python -m ailex_vision.cli alter  logo.png "make it more modern and minimal"

# Upscale 4x
python -m ailex_vision.cli improve photo_low_res.jpg

# Analyze + improve
python -m ailex_vision.cli analyze https://site.com  # downloads images
```

### Python API

```python
from ailex_vision import ImageCraft

craft = ImageCraft(backend="replicate")

# Generate
result = craft.generate(
    prompt="professional headshot, studio lighting, neutral background",
    negative="blurry, low quality, distorted",
    width=1024,
    height=1024,
    steps=4,       # Flux Schnell: 4 steps
)
print(f"Saved: {result.output_path}")
print(f"URL:   {result.output_url}")

# Edit with instructions
result = craft.alter(
    image_path="product.jpg",
    instructions="place product on white marble surface, add subtle shadows"
)

# 4x upscale
result = craft.improve("photo.jpg")

# Generate from visual analysis
from ailex_vision import VisualAnalyzer
analysis = VisualAnalyzer().analyze_image_url("https://example.com/hero.jpg")
result   = craft.recreate_from_analysis(analysis, improved=True)

print(craft.format_result(result))
```

### Aspect Ratios

| Ratio | Resolution | Best for |
|-------|-----------|---------|
| `16:9` | 1344×768 | Website banners, YouTube |
| `9:16` | 768×1344 | Mobile, Stories |
| `1:1`  | 1024×1024 | Social media |
| `4:3`  | 1152×864  | Presentations |
| `21:9` | 1536×640  | Ultra-wide banners |

---

## VideoCraft — `video_craft.py`

Video generation and processing.

### Models (via Replicate)

| Model key | Description | Duration |
|-----------|-------------|---------|
| `wan_t2v` | Wan 2.1 text-to-video | 5-10s |
| `wan_i2v` | Wan 2.1 image-to-video | 5s |
| `ltx` | LTX Video high quality | 2-10s |
| `svd` | Stable Video Diffusion | 4s |
| `minimax` | MiniMax Video-01 | 6s |

### CLI

```bash
# Text to video
python -m ailex_vision.cli video "ocean waves at golden hour, drone shot"
python -m ailex_vision.cli video "product rotating on marble" --duration 8

# Animate image
python -m ailex_vision.cli animate product.jpg
python -m ailex_vision.cli animate logo.png --prompt "smooth spin animation"

# Website to video promo
python -m ailex_vision.cli web2vid https://vercel.com
```

### Python API

```python
from ailex_vision import VideoCraft

vc = VideoCraft(replicate_key=os.getenv("REPLICATE_API_TOKEN"))

# Text to video
result = vc.generate(
    prompt="satellite view of city at night, time-lapse, cinematic",
    duration=8,
    model="wan_t2v",
)
print(f"Saved: {result.output_path}")

# Animate still image
result = vc.from_image(
    "product.jpg",
    prompt="product rotating 360 degrees on white background",
    duration=5,
)

# Extract frames from video
frames = vc.extract_frames("output.mp4", fps=2, max_frames=30)
print(f"Extracted {len(frames)} frames")

# Describe video content with Claude
from ailex_vision import VisualAnalyzer
description = vc.describe_video(frames, VisualAnalyzer())

# Reassemble frames to video
result = vc.frames_to_video("./frames/", "output.mp4", fps=24)
```
