"""Text input fallback handler."""

import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class TextInput:
    """Text input handler for fallback when voice is unavailable."""
    
    def __init__(self):
        self.on_text_callback: Optional[Callable[[str], None]] = None
        self.is_active = False
    
    def process_text(self, text: str):
        """
        Process text input.
        
        Args:
            text: Input text string
        """
        if not text or not text.strip():
            return
        
        logger.info(f"Text input received: {text}")
        
        if self.on_text_callback:
            self.on_text_callback(text.strip())
    
    def register_callback(self, callback: Callable[[str], None]):
        """Register callback for text input."""
        self.on_text_callback = callback
    
    def get_input_interactive(self) -> Optional[str]:
        """
        Get input from user interactively (blocking).
        
        Returns:
            Input text or None if cancelled
        """
        try:
            text = input("JARVIS> ")
            return text.strip() if text else None
        except (EOFError, KeyboardInterrupt):
            return None
    
    def start_interactive_mode(self):
        """Start interactive text input mode."""
        self.is_active = True
        logger.info("Interactive text input mode started")
        
        while self.is_active:
            try:
                text = self.get_input_interactive()
                if text:
                    self.process_text(text)
            except KeyboardInterrupt:
                break
        
        logger.info("Interactive text input mode stopped")
    
    def stop_interactive_mode(self):
        """Stop interactive text input mode."""
        self.is_active = False

