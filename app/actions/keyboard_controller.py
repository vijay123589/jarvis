"""Keyboard control and automation."""

import logging
import time

logger = logging.getLogger(__name__)

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
    # Safety settings
    pyautogui.PAUSE = 0.1
    pyautogui.FAILSAFE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    logger.warning("pyautogui not available, keyboard control disabled")

from config.settings import ACTION_DELAY


class KeyboardController:
    """Controls keyboard input."""
    
    def __init__(self):
        if not PYAUTOGUI_AVAILABLE:
            logger.error("Keyboard controller unavailable")
    
    def type_text(self, text: str, delay: float = None):
        """
        Type text at current cursor position.
        
        Args:
            text: Text to type
            delay: Delay between keystrokes
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            if delay is None:
                delay = ACTION_DELAY
            
            pyautogui.write(text, interval=delay)
            logger.info(f"Typed text: {text[:50]}...")
        
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            raise
    
    def press_key(self, key: str):
        """
        Press a single key.
        
        Args:
            key: Key to press (e.g., "enter", "tab", "space")
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            pyautogui.press(key)
            logger.info(f"Pressed key: {key}")
        
        except Exception as e:
            logger.error(f"Error pressing key: {e}")
            raise
    
    def press_hotkey(self, *keys):
        """
        Press multiple keys simultaneously (hotkey).
        
        Args:
            *keys: Keys to press (e.g., "ctrl", "s")
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            pyautogui.hotkey(*keys)
            logger.info(f"Pressed hotkey: {'+'.join(keys)}")
        
        except Exception as e:
            logger.error(f"Error pressing hotkey: {e}")
            raise
    
    def key_down(self, key: str):
        """Press and hold a key."""
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        pyautogui.keyDown(key)
    
    def key_up(self, key: str):
        """Release a key."""
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        pyautogui.keyUp(key)

