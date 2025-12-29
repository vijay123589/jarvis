"""Input layer wrapper."""

import logging
import asyncio
from typing import Optional, Callable

logger = logging.getLogger(__name__)

from app.input.voice_input import VoiceInput
from app.input.text_input import TextInput


class InputLayer:
    """Wrapper for input layer components."""
    
    def __init__(self, enable_voice: bool = True, enable_text: bool = True):
        """
        Initialize input layer.
        
        Args:
            enable_voice: Enable voice input
            enable_text: Enable text input
        """
        self.voice_input = VoiceInput() if enable_voice else None
        self.text_input = TextInput() if enable_text else None
        self.on_command_callback: Optional[Callable[[str], None]] = None
    
    def register_command_callback(self, callback: Callable[[str], None]):
        """Register callback for commands."""
        self.on_command_callback = callback
        
        # Register with voice input
        if self.voice_input:
            self.voice_input.register_transcription_callback(self._handle_command)
        
        # Register with text input
        if self.text_input:
            self.text_input.register_callback(self._handle_command)
    
    def _handle_command(self, command: str):
        """Handle incoming command."""
        if self.on_command_callback:
            self.on_command_callback(command)
    
    def start_listening(self):
        """Start listening for input."""
        if self.voice_input:
            self.voice_input.start_listening()
            logger.info("Voice input started")
        
        if self.text_input:
            # Text input will be handled interactively or via API
            logger.info("Text input available")
    
    def stop_listening(self):
        """Stop listening."""
        if self.voice_input:
            self.voice_input.stop_listening()
    
    def process_text(self, text: str):
        """Process text input."""
        if self.text_input:
            self.text_input.process_text(text)

