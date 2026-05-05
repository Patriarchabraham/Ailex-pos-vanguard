"""
AILEX v6.0 — Ultra Premium Luxury AI System
===========================================

A next-generation AI agent orchestration system with premium capabilities
across all domains: frontend, backend, mobile, architecture, security, UX,
research, copywriting, and more.

Version: 6.0.0 ultra-premium
Author: AILEX Systems
Last Updated: 2026-04-30
"""

__version__ = "6.0.0"
__author__ = "AILEX Systems"

from .types import *
from .config import AilexConfig, AgentTier, MODEL_ROUTING
from .prelude import PreludeDecoder, IntentType
from .agents import AgentPool, AgentResponse
from .core import RecurrentCore
from .pipeline import AilexPipeline

__all__ = [
    "AilexConfig",
    "AgentTier",
    "MODEL_ROUTING",
    "PreludeDecoder",
    "IntentType",
    "AgentPool",
    "AgentResponse",
    "RecurrentCore",
    "AilexPipeline",
]
