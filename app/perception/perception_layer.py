"""Perception layer wrapper."""

import logging

logger = logging.getLogger(__name__)

from config.models import ScreenContext
from app.perception.screen_reader import ScreenReader
from app.perception.context_analyzer import ContextAnalyzer
from app.perception.code_parser import CodeParser


class PerceptionLayer:
    """Wrapper for perception layer components."""
    
    def __init__(self):
        self.screen_reader = ScreenReader()
        self.context_analyzer = ContextAnalyzer(self.screen_reader)
        self.code_parser = CodeParser()
    
    def get_current_context(self) -> ScreenContext:
        """Get current screen context."""
        return self.context_analyzer.get_current_context()
    
    def capture_screen(self, region=None):
        """Capture screen."""
        return self.screen_reader.capture_screen(region)
    
    def capture_active_window(self):
        """Capture active window."""
        return self.screen_reader.capture_active_window()

