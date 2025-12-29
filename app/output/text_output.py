"""Text output handler."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

from config.settings import ENABLE_TEXT_OUTPUT


class TextOutput:
    """Handles text output."""
    
    def __init__(self):
        self.enabled = ENABLE_TEXT_OUTPUT
    
    def print(self, text: str, level: str = "info"):
        """
        Print text output.
        
        Args:
            text: Text to print
            level: Log level ("info", "warning", "error")
        """
        if not self.enabled:
            return
        
        prefix = {
            "info": "JARVIS>",
            "warning": "JARVIS [WARNING]>",
            "error": "JARVIS [ERROR]>"
        }.get(level, "JARVIS>")
        
        print(f"{prefix} {text}")
        logger.log(getattr(logging, level.upper()), text)
    
    def format_response(self, message: str, details: Optional[dict] = None) -> str:
        """
        Format a response message.
        
        Args:
            message: Main message
            details: Optional additional details
            
        Returns:
            Formatted response string
        """
        response = message
        
        if details:
            if "actions_executed" in details:
                response += f" (Executed {details['actions_executed']} actions)"
            if "errors" in details and details["errors"]:
                response += f" Errors: {', '.join(details['errors'])}"
        
        return response

