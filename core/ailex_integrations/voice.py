"""
AILEX Integrations — voice.py
Voice interface: Whisper transcription (input) + TTS playback (output).
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from typing import Any, Optional


class VoiceInterface:
    """
    Voice input via OpenAI Whisper, output via system TTS or pyttsx3.
    Works offline after model download.
    """

    def __init__(self, client: Any = None):
        self.client    = client
        self._whisper  = None
        self._tts      = None
        self._init_whisper()
        self._init_tts()

    def _init_whisper(self) -> None:
        try:
            import whisper
            self._whisper = whisper.load_model("base")
        except ImportError:
            pass

    def _init_tts(self) -> None:
        try:
            import pyttsx3
            self._tts = pyttsx3.init()
            self._tts.setProperty("rate", 175)
        except ImportError:
            pass

    def transcribe_file(self, audio_path: str) -> str:
        """Transcribe audio file to text."""
        if self._whisper:
            result = self._whisper.transcribe(audio_path)
            return result["text"].strip()
        # Fallback: Anthropic API (if available and audio is supported)
        return ""

    def record_and_transcribe(self, seconds: int = 5) -> str:
        """Record from microphone and transcribe."""
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                path = f.name
            # Record via arecord (Linux) or sox
            cmd = ["arecord", "-d", str(seconds), "-f", "cd", "-t", "wav", path]
            subprocess.run(cmd, check=True, capture_output=True)
            return self.transcribe_file(path)
        except Exception as e:
            return ""

    def speak(self, text: str) -> None:
        """Speak text aloud."""
        if self._tts:
            self._tts.say(text[:500])
            self._tts.runAndWait()
        else:
            # Fallback: system say/espeak
            for cmd in [["espeak", text[:200]], ["say", text[:200]]]:
                try:
                    subprocess.run(cmd, capture_output=True, timeout=10)
                    return
                except (FileNotFoundError, subprocess.TimeoutExpired):
                    continue

    def voice_loop(self, pilot: Any) -> None:
        """Interactive voice loop with AILEX."""
        print("AILEX Voice — speak to interact. Say 'exit' to quit.")
        self.speak("AILEX Voice ready. How can I help?")
        while True:
            print("Listening…")
            text = self.record_and_transcribe(seconds=5)
            if not text:
                continue
            print(f"You: {text}")
            if "exit" in text.lower() or "quit" in text.lower():
                self.speak("Goodbye.")
                break
            result = pilot.process(text, include_context=False,
                                   run_code=False, fmt="concise")
            response = result.get("report", result.get("error", "No response"))
            response = response[:300]
            print(f"AILEX: {response}")
            self.speak(response)

    @property
    def available(self) -> dict:
        return {
            "whisper": self._whisper is not None,
            "tts":     self._tts is not None,
        }
