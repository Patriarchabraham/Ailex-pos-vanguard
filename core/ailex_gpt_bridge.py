"""
AILEX GPT Bridge — Integration with chatgpt-bridge
Provides image generation and ChatGPT access via local HTTP proxy.

Requires:
  - chatgpt-bridge installed (npm i -g chatgpt-bridge)
  - Auth: npx @openai/codex login (writes ~/.codex/auth.json)
  - Bridge server running: chatgpt-bridge serve

Usage in AILEX:
  from ailex_gpt_bridge import generate_image, chat, is_bridge_available
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field

# ── Config ──────────────────────────────────────────────────────────────────────

BRIDGE_HOST = os.environ.get("CHATGPT_BRIDGE_HOST", "127.0.0.1")
BRIDGE_PORT = int(os.environ.get("CHATGPT_BRIDGE_PORT", "10531"))
BRIDGE_URL = f"http://{BRIDGE_HOST}:{BRIDGE_PORT}"
DEFAULT_CHAT_MODEL = "gpt-5.2"
DEFAULT_IMAGE_MODEL = "gpt-image-2"


# ── Auth check ──────────────────────────────────────────────────────────────────

def _find_auth_file() -> Optional[str]:
    """Find auth.json in standard locations."""
    home = os.path.expanduser("~")
    candidates = [
        os.environ.get("CHATGPT_BRIDGE_AUTH_FILE", ""),
        os.path.join(home, ".chatgpt-local", "auth.json"),
        os.path.join(home, ".codex", "auth.json"),
        os.path.join(home, ".chatgpt-bridge", "auth.json"),
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


def has_auth() -> bool:
    """Check if auth.json exists."""
    return _find_auth_file() is not None


def is_bridge_installed() -> bool:
    """Check if chatgpt-bridge CLI is available."""
    try:
        result = subprocess.run(
            ["chatgpt-bridge", "--version"],
            capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False


def is_bridge_running() -> bool:
    """Check if the bridge HTTP server is responding."""
    try:
        req = urllib.request.Request(f"{BRIDGE_URL}/health", method="GET")
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode())
            return data.get("status") == "healthy"
    except Exception:
        return False


def is_bridge_available() -> bool:
    """Full availability check: installed + auth + running."""
    if not is_bridge_installed():
        return False
    if not has_auth():
        return False
    return is_bridge_running()


# ── Server management ───────────────────────────────────────────────────────────

_bridge_process = None


def start_bridge(port: int = BRIDGE_PORT, background: bool = True) -> bool:
    """Start the bridge server in background."""
    global _bridge_process

    if is_bridge_running():
        return True

    if not is_bridge_installed():
        print("[bridge] chatgpt-bridge not installed. Run: npm i -g chatgpt-bridge")
        return False

    if not has_auth():
        print("[bridge] No auth.json found. Run: npx @openai/codex login")
        return False

    try:
        _bridge_process = subprocess.Popen(
            ["chatgpt-bridge", "serve", "--port", str(port)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )

        # Wait for server to come up
        for _ in range(30):
            time.sleep(0.5)
            if is_bridge_running():
                print(f"[bridge] Server running on {BRIDGE_URL}")
                return True

        print("[bridge] Server failed to start")
        return False
    except Exception as e:
        print(f"[bridge] Error starting: {e}")
        return False


def stop_bridge() -> None:
    """Stop the bridge server."""
    global _bridge_process
    if _bridge_process:
        _bridge_process.terminate()
        _bridge_process = None


# ── HTTP helpers ────────────────────────────────────────────────────────────────

def _bridge_request(method: str, path: str, body: Optional[dict] = None, timeout: int = 120) -> dict:
    """Make a request to the bridge HTTP API."""
    url = f"{BRIDGE_URL}{path}"
    data = json.dumps(body).encode("utf-8") if body else None

    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method=method,
    )

    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ── Image generation ────────────────────────────────────────────────────────────

@dataclass
class ImageResult:
    """Result from image generation."""
    success: bool
    b64_json: str = ""
    revised_prompt: str = ""
    saved_path: str = ""
    error: str = ""
    latency_ms: float = 0.0
    size_bytes: int = 0


def generate_image(
    prompt: str,
    size: str = "1024x1024",
    quality: str = "high",
    out_path: Optional[str] = None,
    references: Optional[List[str]] = None,
    moderation: str = "low",
) -> ImageResult:
    """
    Generate an image via chatgpt-bridge.

    Args:
        prompt: Image description
        size: 1024x1024, 1024x1536, 1536x1024, or auto
        quality: low, medium, high, or auto
        out_path: Save PNG to this path (optional)
        references: List of reference image paths for style transfer
        moderation: low or auto

    Returns:
        ImageResult with base64 PNG data
    """
    if not is_bridge_running():
        if not start_bridge():
            return ImageResult(success=False, error="Bridge not available. Run: chatgpt-bridge serve")

    body: Dict[str, Any] = {
        "model": DEFAULT_IMAGE_MODEL,
        "prompt": prompt,
        "size": size,
        "quality": quality,
        "response_format": "b64_json",
        "moderation": moderation,
        "n": 1,
    }

    if references:
        body["reference_images"] = references

    start = time.time()
    try:
        result = _bridge_request("POST", "/v1/images/generations", body, timeout=180)
        elapsed = (time.time() - start) * 1000

        data_list = result.get("data", [])
        if not data_list:
            return ImageResult(success=False, error="No image data returned", latency_ms=elapsed)

        img_data = data_list[0]
        b64 = img_data.get("b64_json", "")
        revised = img_data.get("revised_prompt", "")

        img_result = ImageResult(
            success=True,
            b64_json=b64,
            revised_prompt=revised,
            latency_ms=elapsed,
            size_bytes=len(b64) * 3 // 4,  # Approximate decoded size
        )

        # Save to file if path given
        if out_path and b64:
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(b64))
            img_result.saved_path = os.path.abspath(out_path)

        return img_result

    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        return ImageResult(success=False, error=f"HTTP {e.code}: {error_body}")
    except Exception as e:
        return ImageResult(success=False, error=str(e))


def generate_image_cli(
    prompt: str,
    out_path: str = "",
    references: Optional[List[str]] = None,
    quality: str = "high",
    size: str = "1024x1024",
) -> ImageResult:
    """Generate image via CLI (fallback if HTTP server not running)."""
    cmd = ["chatgpt-bridge", "image", prompt]
    if out_path:
        cmd.extend(["--out", out_path])
    if quality:
        cmd.extend(["--quality", quality])
    if size:
        cmd.extend(["--size", size])
    for ref in (references or []):
        cmd.extend(["--ref", ref])

    start = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        elapsed = (time.time() - start) * 1000

        if result.returncode != 0:
            return ImageResult(
                success=False,
                error=result.stderr.strip() or f"Exit code {result.returncode}",
                latency_ms=elapsed,
            )

        # Parse JSON output
        output = json.loads(result.stdout)
        return ImageResult(
            success=output.get("ok", False),
            saved_path=output.get("file", ""),
            revised_prompt=output.get("revised_prompt", ""),
            size_bytes=output.get("bytes", 0),
            latency_ms=elapsed,
        )
    except subprocess.TimeoutExpired:
        return ImageResult(success=False, error="Timeout (300s)")
    except Exception as e:
        return ImageResult(success=False, error=str(e))


# ── Chat (ChatGPT access) ──────────────────────────────────────────────────────

@dataclass
class ChatResult:
    """Result from ChatGPT chat."""
    success: bool
    text: str = ""
    model: str = ""
    latency_ms: float = 0.0
    error: str = ""


def chat(
    prompt: str,
    system: str = "",
    model: str = DEFAULT_CHAT_MODEL,
    attachments: Optional[List[str]] = None,
) -> ChatResult:
    """
    Send a message to ChatGPT via the bridge.

    Args:
        prompt: User message
        system: Optional system prompt
        model: ChatGPT model (default: gpt-5.2)
        attachments: Optional file paths or URLs

    Returns:
        ChatResult with response text
    """
    if not is_bridge_running():
        if not start_bridge():
            return ChatResult(success=False, error="Bridge not available")

    # Build messages
    messages = []
    if system:
        messages.append({"role": "system", "content": system})

    user_content: Any = prompt
    if attachments:
        # Multi-part content with attachments
        parts = []
        for att in attachments:
            parts.append({"type": "text", "text": f"[Attachment: {att}]"})
        parts.append({"type": "text", "text": prompt})
        user_content = parts

    messages.append({"role": "user", "content": user_content})

    body = {
        "model": model,
        "messages": messages,
        "stream": False,
    }

    start = time.time()
    try:
        result = _bridge_request("POST", "/v1/chat/completions", body, timeout=120)
        elapsed = (time.time() - start) * 1000

        choices = result.get("choices", [])
        if not choices:
            return ChatResult(success=False, error="No response", latency_ms=elapsed)

        text = choices[0].get("message", {}).get("content", "")
        return ChatResult(
            success=True,
            text=text,
            model=result.get("model", model),
            latency_ms=elapsed,
        )

    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        return ChatResult(success=False, error=f"HTTP {e.code}: {error_body}")
    except Exception as e:
        return ChatResult(success=False, error=str(e))


def chat_cli(
    prompt: str,
    system: str = "",
    model: str = DEFAULT_CHAT_MODEL,
    attachments: Optional[List[str]] = None,
) -> ChatResult:
    """Chat via CLI (fallback if HTTP server not running)."""
    cmd = ["chatgpt-bridge", "chat", prompt]
    if system:
        cmd.extend(["--system", system])
    if model:
        cmd.extend(["--model", model])
    for att in (attachments or []):
        cmd.extend(["--attach", att])

    start = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        elapsed = (time.time() - start) * 1000

        if result.returncode != 0:
            return ChatResult(
                success=False,
                error=result.stderr.strip() or f"Exit code {result.returncode}",
                latency_ms=elapsed,
            )

        output = json.loads(result.stdout)
        return ChatResult(
            success=output.get("ok", False),
            text=output.get("text", ""),
            model=output.get("model", model),
            latency_ms=elapsed,
        )
    except subprocess.TimeoutExpired:
        return ChatResult(success=False, error="Timeout")
    except Exception as e:
        return ChatResult(success=False, error=str(e))


# ── Models listing ──────────────────────────────────────────────────────────────

def list_models() -> List[str]:
    """List available models from the bridge."""
    try:
        result = _bridge_request("GET", "/v1/models")
        return [m.get("id", "") for m in result.get("data", [])]
    except Exception:
        return []


def list_models_cli() -> List[str]:
    """List models via CLI."""
    try:
        result = subprocess.run(
            ["chatgpt-bridge", "models"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            output = json.loads(result.stdout)
            return output.get("models", [])
    except Exception:
        pass
    return []


# ── Status ──────────────────────────────────────────────────────────────────────

def bridge_status() -> Dict[str, Any]:
    """Get comprehensive bridge status."""
    auth_file = _find_auth_file()
    return {
        "installed": is_bridge_installed(),
        "has_auth": has_auth(),
        "auth_file": auth_file,
        "running": is_bridge_running(),
        "url": BRIDGE_URL,
        "available": is_bridge_available(),
    }


def print_bridge_status() -> None:
    """Print formatted bridge status."""
    s = bridge_status()
    print(f"\n{'='*50}")
    print(f"ChatGPT Bridge Status")
    print(f"{'='*50}")
    for k, v in s.items():
        if isinstance(v, bool):
            v = "OK" if v else "MISSING"
        print(f"  {k:15s}: {v}")
    print(f"{'='*50}\n")

    if not s["has_auth"]:
        print("  To authenticate:")
        print("    npx @openai/codex login")
    elif not s["running"]:
        print("  To start the bridge:")
        print("    chatgpt-bridge serve")
    else:
        print("  Bridge ready for image generation and chat.")
