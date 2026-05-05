"""AILEX Integrations v2.0.0 — public API."""
from .telegram_bot import run_bot as run_telegram_bot
from .slack_bot    import run_bot as run_slack_bot
from .voice        import VoiceInterface
from .iac          import IaCGenerator, IaCResult

__version__ = "2.0.0"
__all__ = [
    "run_telegram_bot", "run_slack_bot",
    "VoiceInterface",
    "IaCGenerator", "IaCResult",
]
