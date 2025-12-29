"""Screen reading using Windows APIs and OCR."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    logger.warning("numpy not available, screen capture will use PIL arrays")

try:
    from PIL import ImageGrab
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False
    logger.warning("Pillow not available, screen capture disabled")

try:
    import win32gui
    import win32con
    import win32ui
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False
    logger.warning("pywin32 not available, Windows-specific features disabled")

from config.settings import OCR_ENGINE
from config.models import ScreenContext


class ScreenReader:
    """Reads and analyzes screen content."""
    
    def __init__(self):
        self.ocr_engine = OCR_ENGINE
        self._ocr = None
        self._initialize_ocr()
    
    def _initialize_ocr(self):
        """Initialize OCR engine."""
        try:
            if self.ocr_engine == "windows":
                # Windows.Media.Ocr via winrt
                try:
                    import winrt.windows.media.ocr as ocr
                    import winrt.windows.graphics.imaging as imaging
                    self._ocr = ocr.OcrEngine.get_for_user_language()
                    logger.info("Windows OCR initialized")
                except ImportError:
                    logger.warning("winrt not available, falling back to pytesseract")
                    self.ocr_engine = "tesseract"
            
            if self.ocr_engine == "tesseract":
                try:
                    import pytesseract
                    self._ocr = pytesseract
                    logger.info("Tesseract OCR initialized")
                except ImportError:
                    logger.warning("pytesseract not available, OCR disabled")
                    self._ocr = None
        
        except Exception as e:
            logger.error(f"Error initializing OCR: {e}")
            self._ocr = None
    
    def capture_screen(self, region: Optional[tuple] = None):
        """
        Capture screen or region.
        
        Args:
            region: (left, top, width, height) or None for full screen
            
        Returns:
            Image as numpy array or PIL Image
        """
        if not PILLOW_AVAILABLE:
            return None
        
        try:
            if region:
                bbox = (region[0], region[1], region[0] + region[2], region[1] + region[3])
                img = ImageGrab.grab(bbox=bbox)
            else:
                img = ImageGrab.grab()
            
            if NUMPY_AVAILABLE:
                return np.array(img)
            else:
                return img
        except Exception as e:
            logger.error(f"Error capturing screen: {e}")
            return None
    
    def capture_active_window(self):
        """Capture active window content."""
        if not WIN32_AVAILABLE:
            return self.capture_screen()
        
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return None
            
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            width = right - left
            height = bottom - top
            
            return self.capture_screen((left, top, width, height))
        except Exception as e:
            logger.error(f"Error capturing active window: {e}")
            return None
    
    def extract_text(self, image) -> str:
        """
        Extract text from image using OCR.
        
        Args:
            image: Image as numpy array or PIL Image
            
        Returns:
            Extracted text
        """
        if self._ocr is None:
            return ""
        
        try:
            if self.ocr_engine == "windows":
                # Windows OCR implementation
                # Note: This requires additional winrt setup
                # For now, fallback to basic implementation
                return self._extract_text_tesseract(image)
            else:
                return self._extract_text_tesseract(image)
        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            return ""
    
    def _extract_text_tesseract(self, image) -> str:
        """Extract text using Tesseract."""
        if self._ocr is None:
            return ""
        
        try:
            from PIL import Image
            
            # Convert to PIL Image if needed
            if NUMPY_AVAILABLE and isinstance(image, np.ndarray):
                pil_image = Image.fromarray(image)
            elif isinstance(image, Image.Image):
                pil_image = image
            else:
                logger.warning("Unsupported image type for OCR")
                return ""
            
            text = self._ocr.image_to_string(pil_image)
            return text.strip()
        except Exception as e:
            logger.error(f"Error in Tesseract OCR: {e}")
            return ""
    
    def get_active_window_info(self) -> dict:
        """
        Get information about the active window.
        
        Returns:
            Dictionary with window information
        """
        if not WIN32_AVAILABLE:
            return {}
        
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return {}
            
            title = win32gui.GetWindowText(hwnd)
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            
            # Get process name
            try:
                import psutil
                pid = win32gui.GetWindowThreadProcessId(hwnd)[1]
                process = psutil.Process(pid)
                exe_name = process.name()
            except ImportError:
                exe_name = None
            except Exception:
                exe_name = None
            
            return {
                "title": title,
                "left": left,
                "top": top,
                "width": right - left,
                "height": bottom - top,
                "exe_name": exe_name,
                "hwnd": hwnd
            }
        except Exception as e:
            logger.error(f"Error getting window info: {e}")
            return {}
    
    def get_cursor_position(self) -> Optional[tuple]:
        """
        Get current cursor position.
        
        Returns:
            (x, y) tuple or None
        """
        try:
            import pyautogui
            return pyautogui.position()
        except Exception as e:
            logger.error(f"Error getting cursor position: {e}")
            return None

