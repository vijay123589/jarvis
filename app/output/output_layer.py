"""Output layer wrapper."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

from app.output.voice_output import VoiceOutput
from app.output.text_output import TextOutput


class OutputLayer:
    """Wrapper for output layer components."""
    
    def __init__(self):
        self.voice_output = VoiceOutput()
        self.text_output = TextOutput()
    
    async def speak(self, text: str, wait: bool = True):
        """Speak text."""
        await self.voice_output.speak(text, wait)
        self.text_output.print(text)
    
    def print(self, text: str, level: str = "info"):
        """Print text."""
        self.text_output.print(text, level)
    
    def format_response(self, message: str, details: Optional[dict] = None) -> str:
        """Format response."""
        return self.text_output.format_response(message, details)

