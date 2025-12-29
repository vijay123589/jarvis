"""Context analyzer for active window, cursor, and app detection."""

import logging
from typing import Optional
import re

logger = logging.getLogger(__name__)

from config.models import ScreenContext
from config.settings import CODE_EDITOR_PATTERNS
from app.perception.screen_reader import ScreenReader


class ContextAnalyzer:
    """Analyzes screen context and application state."""
    
    def __init__(self, screen_reader: ScreenReader):
        self.screen_reader = screen_reader
    
    def get_current_context(self) -> ScreenContext:
        """
        Get current screen context.
        
        Returns:
            ScreenContext object with current state information
        """
        context = ScreenContext()
        
        # Get active window info
        window_info = self.screen_reader.get_active_window_info()
        context.window_title = window_info.get("title")
        context.active_window = window_info.get("exe_name")
        
        # Detect application type
        context.application_type = self._detect_application_type(context.active_window, context.window_title)
        
        # Get cursor position
        context.cursor_position = self.screen_reader.get_cursor_position()
        
        # Capture and analyze screen content
        screen_image = self.screen_reader.capture_active_window()
        if screen_image is not None:
            # Extract visible text
            context.visible_text = self.screen_reader.extract_text(screen_image)
            
            # Detect code if in code editor
            if context.application_type in CODE_EDITOR_PATTERNS:
                context.detected_code = self._extract_code_from_text(context.visible_text)
                context.detected_errors = self._detect_errors(context.visible_text)
        
        return context
    
    def _detect_application_type(self, exe_name: Optional[str], window_title: Optional[str]) -> Optional[str]:
        """Detect application type from exe name or window title."""
        if not exe_name and not window_title:
            return None
        
        exe_lower = (exe_name or "").lower()
        title_lower = (window_title or "").lower()
        
        # Check code editors
        for app_type, patterns in CODE_EDITOR_PATTERNS.items():
            for pattern in patterns:
                if pattern.lower() in exe_lower or pattern.lower() in title_lower:
                    return app_type
        
        # Check for browser
        browser_indicators = ["chrome", "firefox", "edge", "opera", "brave"]
        if any(browser in exe_lower for browser in browser_indicators):
            return "browser"
        
        # Check for terminal
        terminal_indicators = ["cmd", "powershell", "terminal", "wsl", "git-bash"]
        if any(term in exe_lower for term in terminal_indicators):
            return "terminal"
        
        return "unknown"
    
    def _extract_code_from_text(self, text: str) -> Optional[str]:
        """Extract code snippets from text (simple heuristic)."""
        if not text:
            return None
        
        # Look for code-like patterns
        # This is a simple heuristic; can be enhanced with AST parsing
        code_patterns = [
            r'def\s+\w+\s*\([^)]*\):',  # Python functions
            r'class\s+\w+',  # Classes
            r'import\s+\w+',  # Imports
            r'<\w+.*?>',  # HTML/XML tags
            r'function\s+\w+\s*\(',  # JavaScript functions
            r'const\s+\w+\s*=',  # JavaScript constants
        ]
        
        for pattern in code_patterns:
            matches = re.findall(pattern, text, re.MULTILINE)
            if matches:
                # Return first substantial match
                return matches[0] if matches else None
        
        # If text contains braces/brackets, might be code
        if any(char in text for char in ['{', '}', '[', ']', '(', ')']):
            lines = text.split('\n')
            code_lines = [line for line in lines if any(char in line for char in ['=', '(', '{', '['])]
            if code_lines:
                return '\n'.join(code_lines[:20])  # Return first 20 code-like lines
        
        return None
    
    def _detect_errors(self, text: str) -> list:
        """Detect error messages in text."""
        if not text:
            return []
        
        errors = []
        
        # Common error patterns
        error_patterns = [
            r'Error:.*',
            r'Exception:.*',
            r'Traceback.*',
            r'Failed.*',
            r'Error \d+.*',
            r'SyntaxError.*',
            r'NameError.*',
            r'TypeError.*',
            r'ValueError.*',
            r'FileNotFoundError.*',
        ]
        
        for pattern in error_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            errors.extend(matches)
        
        return errors[:10]  # Limit to first 10 errors

