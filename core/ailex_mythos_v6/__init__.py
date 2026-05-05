"""AILEX-MYTHOS v6 — __init__.py"""
from .config   import VERSION, MythosCognitiveConfig, AGENT_MODEL_TIER
from .pipeline import AILEXMythosPipeline
from .types    import AgentContribution, CodaOutput, CritiqueResult, PreludeOutput
from .routing  import HiddenState
from .prelude  import Prelude
from .memory   import SessionMemory

__version__ = VERSION
__all__ = [
    "AILEXMythosPipeline", "MythosCognitiveConfig", "AGENT_MODEL_TIER",
    "AgentContribution", "CodaOutput", "CritiqueResult", "PreludeOutput",
    "HiddenState", "Prelude", "SessionMemory", "VERSION",
]
