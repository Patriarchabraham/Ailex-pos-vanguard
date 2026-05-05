"""
AILEX — ollama_backend.py
Local model support via Ollama — zero cost, full privacy.
Drop-in replacement for Anthropic API using local Llama 3, Mistral, etc.
"""
from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Map AILEX model tiers to Ollama models
OLLAMA_MODEL_MAP: Dict[str, str] = {
    "claude-opus-4-7":           os.getenv("OLLAMA_OPUS_MODEL",   "llama3.1:70b"),
    "claude-sonnet-4-6":         os.getenv("OLLAMA_SONNET_MODEL", "llama3.1:8b"),
    "claude-haiku-4-5-20251001": os.getenv("OLLAMA_HAIKU_MODEL",  "llama3.2:3b"),
}


class OllamaClient:
    """
    Ollama-backed client with same interface as anthropic.Anthropic().
    Use when ANTHROPIC_API_KEY is not set or AILEX_USE_OLLAMA=1.
    """

    def __init__(self, base_url: str = OLLAMA_BASE):
        self.base_url  = base_url.rstrip("/")
        self.available = self._check()
        self.messages  = OllamaMessages(self)

    def _check(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags")
            with urllib.request.urlopen(req, timeout=3):
                return True
        except Exception:
            return False

    def list_models(self) -> List[str]:
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags")
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read())
            return [m["name"] for m in data.get("models", [])]
        except Exception:
            return []


@dataclass
class OllamaResponse:
    content: list
    model:   str

    class Usage:
        input_tokens:  int = 0
        output_tokens: int = 0

    usage = Usage()


class OllamaMessages:
    def __init__(self, client: OllamaClient):
        self.client = client

    def create(self, model: str, max_tokens: int = 4096,
               system: Any = None, messages: list = [],
               **kwargs) -> OllamaResponse:
        # Map Anthropic model → Ollama model
        ollama_model = OLLAMA_MODEL_MAP.get(model, "llama3.1:8b")

        # Build prompt from system + messages
        sys_text = ""
        if isinstance(system, list):
            sys_text = " ".join(
                b.get("text","") for b in system if isinstance(b, dict)
            )
        elif isinstance(system, str):
            sys_text = system

        # Convert messages to Ollama format
        ollama_msgs = []
        if sys_text:
            ollama_msgs.append({"role": "system", "content": sys_text})
        for m in messages:
            role    = m.get("role", "user")
            content = m.get("content", "")
            if isinstance(content, list):
                content = " ".join(
                    c.get("text","") for c in content if isinstance(c, dict) and c.get("type")=="text"
                )
            ollama_msgs.append({"role": role, "content": content})

        payload = json.dumps({
            "model":    ollama_model,
            "messages": ollama_msgs,
            "stream":   False,
            "options":  {"num_predict": max_tokens},
        }).encode()

        try:
            req = urllib.request.Request(
                f"{self.client.base_url}/api/chat",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read())
            text = data.get("message", {}).get("content", "")

            class Block:
                def __init__(self, t): self.text = t; self.type = "text"

            return OllamaResponse(
                content=[Block(text)],
                model=ollama_model,
            )
        except Exception as e:
            class Block:
                def __init__(self, t): self.text = t; self.type = "text"
            return OllamaResponse(
                content=[Block(f"[Ollama error: {e}]")],
                model=ollama_model,
            )


def get_client(api_key: Optional[str] = None) -> Any:
    """
    Return the best available client: Anthropic if key set, Ollama if running, else None.
    """
    key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
    use_ollama = os.getenv("AILEX_USE_OLLAMA", "0") == "1"

    if key and not use_ollama:
        try:
            import anthropic
            return anthropic.Anthropic(api_key=key)
        except ImportError:
            pass

    client = OllamaClient()
    if client.available:
        models = client.list_models()
        print(f"[Ollama] Using local models: {', '.join(models[:3])}")
        return client

    return None


def install_model(model: str = "llama3.1:8b") -> bool:
    """Pull a model via Ollama CLI."""
    import subprocess
    try:
        r = subprocess.run(["ollama", "pull", model],
                           capture_output=False, timeout=600)
        return r.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
