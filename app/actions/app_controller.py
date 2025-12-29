"""Application control and management."""

import logging
import subprocess
import time
import os

logger = logging.getLogger(__name__)

try:
    import pywinauto
    from pywinauto import Application
    PYWINAUTO_AVAILABLE = True
except ImportError:
    PYWINAUTO_AVAILABLE = False
    logger.warning("pywinauto not available, some app control features disabled")

try:
    import win32gui
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False
    logger.warning("pywin32 not available, Windows-specific features disabled")


class AppController:
    """Controls applications (open, close, switch)."""
    
    def __init__(self):
        self.running_apps = {}
    
    def open_app(self, app_name: str, path: str = None, args: list = None) -> bool:
        """
        Open an application.
        
        Args:
            app_name: Name or identifier of the app
            path: Full path to executable (optional)
            args: Command line arguments (optional)
            
        Returns:
            True if successful
        """
        try:
            if path:
                exe_path = path
            else:
                # Try to find common applications
                exe_path = self._find_app_path(app_name)
            
            if not exe_path:
                logger.error(f"Could not find application: {app_name}")
                return False
            
            if args:
                subprocess.Popen([exe_path] + args)
            else:
                subprocess.Popen([exe_path])
            
            logger.info(f"Opened application: {app_name}")
            time.sleep(1)  # Give app time to start
            
            return True
        
        except Exception as e:
            logger.error(f"Error opening app {app_name}: {e}")
            return False
    
    def close_app(self, app_name: str) -> bool:
        """
        Close an application.
        
        Args:
            app_name: Name or identifier of the app
            
        Returns:
            True if successful
        """
        try:
            if PYWINAUTO_AVAILABLE:
                app = Application().connect(title_re=f".*{app_name}.*")
                app.kill()
                logger.info(f"Closed application: {app_name}")
                return True
            else:
                # Fallback: use taskkill
                subprocess.run(["taskkill", "/F", "/IM", f"{app_name}.exe"], 
                             capture_output=True)
                logger.info(f"Closed application: {app_name}")
                return True
        
        except Exception as e:
            logger.error(f"Error closing app {app_name}: {e}")
            return False
    
    def switch_to_app(self, app_name: str) -> bool:
        """
        Switch to an application (bring to front).
        
        Args:
            app_name: Name or identifier of the app
            
        Returns:
            True if successful
        """
        if not WIN32_AVAILABLE:
            return False
        
        try:
            def enum_windows_callback(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    window_title = win32gui.GetWindowText(hwnd)
                    if app_name.lower() in window_title.lower():
                        windows.append((hwnd, window_title))
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            if windows:
                hwnd, title = windows[0]
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                logger.info(f"Switched to application: {title}")
                return True
            else:
                logger.warning(f"Application not found: {app_name}")
                return False
        
        except Exception as e:
            logger.error(f"Error switching to app {app_name}: {e}")
            return False
    
    def _find_app_path(self, app_name: str) -> str:
        """Find executable path for common applications."""
        common_apps = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "cmd": "cmd.exe",
            "powershell": "powershell.exe",
            "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
            "code": r"C:\Users\{}\AppData\Local\Programs\Microsoft VS Code\Code.exe".format(os.getenv("USERNAME")),
        }
        
        app_lower = app_name.lower()
        
        # Direct match
        if app_lower in common_apps:
            path = common_apps[app_lower]
            if os.path.exists(path):
                return path
        
        # Try as executable name
        if app_lower.endswith(".exe"):
            return app_name
        elif not app_lower.endswith(".exe"):
            # Try adding .exe
            exe_name = f"{app_name}.exe"
            # Search in common paths
            search_paths = [
                os.path.join(os.getenv("ProgramFiles", ""), app_name),
                os.path.join(os.getenv("ProgramFiles(x86)", ""), app_name),
                os.path.join(os.getenv("LOCALAPPDATA", ""), "Programs", app_name),
            ]
            
            for base_path in search_paths:
                exe_path = os.path.join(base_path, exe_name)
                if os.path.exists(exe_path):
                    return exe_path
        
        return None

