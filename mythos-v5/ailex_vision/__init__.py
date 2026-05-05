"""AILEX Vision v4.0.0 — public API."""
from .visual_pipeline    import VisualPipeline, VisualReport
from .web_capture        import WebCapture, WebSnapshot
from .visual_analyzer    import VisualAnalyzer, VisualAnalysis
from .image_craft        import ImageCraft, GenerationResult
from .video_craft        import VideoCraft, VideoResult
from .claude_design      import ClaudeDesign, DesignOutput
from .browser            import BrowserCapture, BrowserSnapshot
from .design_system      import DesignSystemExtractor, DesignTokens, ComponentLibraryGenerator
from .design_to_code     import DesignToCode, DesignToCodeResult
from .diagram            import DiagramGenerator, DiagramResult
from .accessibility      import AccessibilityAuditor, AccessibilityReport
from .site_architect     import SiteArchitect, SiteSpec, PageSpec, GeneratedSite, GeneratedPage

__version__ = "5.0.0"
__all__ = [
    "VisualPipeline", "VisualReport",
    "WebCapture", "WebSnapshot",
    "VisualAnalyzer", "VisualAnalysis",
    "ImageCraft", "GenerationResult",
    "VideoCraft", "VideoResult",
    "ClaudeDesign", "DesignOutput",
    "BrowserCapture", "BrowserSnapshot",
    "DesignSystemExtractor", "DesignTokens", "ComponentLibraryGenerator",
    "DesignToCode", "DesignToCodeResult",
    "DiagramGenerator", "DiagramResult",
    "AccessibilityAuditor", "AccessibilityReport",
    "SiteArchitect", "SiteSpec", "PageSpec", "GeneratedSite", "GeneratedPage",
]


from .luxury_generator   import LuxuryGenerator, LuxuryDesignTokens, LuxuryResult, UNSPLASH_LIBRARY

from .html_qa import HTMLQualityAssurance, QAReport, QACheck, qa_before_deploy
