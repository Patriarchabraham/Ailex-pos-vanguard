"""
AILEX-MYTHOS v5 — public API.
"""
from .config   import VERSION, MythosCognitiveConfig, AGENT_MODEL_TIER
from .pipeline import AILEXMythosPipeline
from .types    import AgentContribution, CodaOutput, PreludeOutput
from .routing  import HiddenState
from .prelude  import Prelude
from .memory   import SessionMemory

__version__ = VERSION
__all__ = [
    "AILEXMythosPipeline",
    "MythosCognitiveConfig",
    "AGENT_MODEL_TIER",
    "AgentContribution",
    "CodaOutput",
    "PreludeOutput",
    "HiddenState",
    "Prelude",
    "SessionMemory",
    "VERSION",
]
