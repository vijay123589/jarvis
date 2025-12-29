"""Mouse control and automation."""

import logging
import time

logger = logging.getLogger(__name__)

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    logger.warning("pyautogui not available, mouse control disabled")

from config.settings import ACTION_DELAY


class MouseController:
    """Controls mouse input."""
    
    def __init__(self):
        if not PYAUTOGUI_AVAILABLE:
            logger.error("Mouse controller unavailable")
    
    def click(self, x: int = None, y: int = None, button: str = "left", clicks: int = 1):
        """
        Click at position or current position.
        
        Args:
            x: X coordinate (None for current position)
            y: Y coordinate (None for current position)
            button: Mouse button ("left", "right", "middle")
            clicks: Number of clicks
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y, button=button, clicks=clicks)
                logger.info(f"Clicked at ({x}, {y}) with {button} button")
            else:
                pyautogui.click(button=button, clicks=clicks)
                logger.info(f"Clicked at current position with {button} button")
        
        except Exception as e:
            logger.error(f"Error clicking: {e}")
            raise
    
    def move_to(self, x: int, y: int, duration: float = 0.5):
        """
        Move mouse to position.
        
        Args:
            x: X coordinate
            y: Y coordinate
            duration: Movement duration in seconds
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            pyautogui.moveTo(x, y, duration=duration)
            logger.debug(f"Moved mouse to ({x}, {y})")
        
        except Exception as e:
            logger.error(f"Error moving mouse: {e}")
            raise
    
    def drag(self, x1: int, y1: int, x2: int, y2: int, duration: float = 1.0):
        """
        Drag from one position to another.
        
        Args:
            x1: Start X coordinate
            y1: Start Y coordinate
            x2: End X coordinate
            y2: End Y coordinate
            duration: Drag duration in seconds
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            pyautogui.drag(x2 - x1, y2 - y1, duration=duration, button='left')
            logger.info(f"Dragged from ({x1}, {y1}) to ({x2}, {y2})")
        
        except Exception as e:
            logger.error(f"Error dragging: {e}")
            raise
    
    def scroll(self, clicks: int, x: int = None, y: int = None):
        """
        Scroll mouse wheel.
        
        Args:
            clicks: Number of scroll clicks (positive=up, negative=down)
            x: X coordinate (None for current)
            y: Y coordinate (None for current)
        """
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError("pyautogui not available")
        
        try:
            if x is not None and y is not None:
                pyautogui.scroll(clicks, x=x, y=y)
            else:
                pyautogui.scroll(clicks)
            logger.debug(f"Scrolled {clicks} clicks")
        
        except Exception as e:
            logger.error(f"Error scrolling: {e}")
            raise

