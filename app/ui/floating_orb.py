"""Optional floating orb UI widget."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

from config.models import SystemState
from config.settings import UI_ENABLED, UI_ORB_SIZE, UI_ORB_POSITION, UI_OPACITY

try:
    import tkinter as tk
    from tkinter import ttk
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    logger.warning("tkinter not available, UI disabled")


class FloatingOrb:
    """Floating orb widget for visual feedback."""
    
    def __init__(self):
        self.enabled = UI_ENABLED and TKINTER_AVAILABLE
        self.root = None
        self.canvas = None
        self.current_state = SystemState.IDLE
        self.state_colors = {
            SystemState.IDLE: "#808080",  # Gray
            SystemState.LISTENING: "#00FF00",  # Green
            SystemState.THINKING: "#FFFF00",  # Yellow
            SystemState.EXECUTING: "#0000FF",  # Blue
            SystemState.DONE: "#00FFFF",  # Cyan
            SystemState.ERROR: "#FF0000",  # Red
        }
        
        if self.enabled:
            self._initialize_ui()
    
    def _initialize_ui(self):
        """Initialize UI window."""
        try:
            self.root = tk.Tk()
            self.root.title("JARVIS")
            self.root.overrideredirect(True)  # Remove window decorations
            self.root.attributes("-topmost", True)
            self.root.attributes("-alpha", UI_OPACITY)
            
            # Set position
            x, y = UI_ORB_POSITION
            self.root.geometry(f"{UI_ORB_SIZE}x{UI_ORB_SIZE}+{x}+{y}")
            
            # Create canvas
            self.canvas = tk.Canvas(
                self.root,
                width=UI_ORB_SIZE,
                height=UI_ORB_SIZE,
                highlightthickness=0,
                bg="black"
            )
            self.canvas.pack()
            
            # Draw initial orb
            self._draw_orb(SystemState.IDLE)
            
            # Make window draggable
            self.root.bind("<Button-1>", self._start_drag)
            self.root.bind("<B1-Motion>", self._on_drag)
            
            logger.info("Floating orb UI initialized")
        
        except Exception as e:
            logger.error(f"Error initializing UI: {e}")
            self.enabled = False
    
    def _draw_orb(self, state: SystemState):
        """Draw orb with state color."""
        if not self.canvas:
            return
        
        self.canvas.delete("all")
        
        color = self.state_colors.get(state, "#808080")
        
        # Draw circle
        padding = 5
        self.canvas.create_oval(
            padding, padding,
            UI_ORB_SIZE - padding, UI_ORB_SIZE - padding,
            fill=color,
            outline="white",
            width=2
        )
        
        # Add text label
        state_text = state.value[0].upper()  # First letter
        self.canvas.create_text(
            UI_ORB_SIZE // 2,
            UI_ORB_SIZE // 2,
            text=state_text,
            fill="white",
            font=("Arial", 12, "bold")
        )
    
    def _start_drag(self, event):
        """Start dragging window."""
        self.root.start_x = event.x
        self.root.start_y = event.y
    
    def _on_drag(self, event):
        """Handle window dragging."""
        x = self.root.winfo_x() + event.x - self.root.start_x
        y = self.root.winfo_y() + event.y - self.root.start_y
        self.root.geometry(f"+{x}+{y}")
    
    def update_state(self, state: SystemState):
        """Update orb state."""
        self.current_state = state
        if self.enabled and self.canvas:
            self._draw_orb(state)
            self.root.update_idletasks()
    
    def run(self):
        """Run UI main loop (blocking)."""
        if self.enabled and self.root:
            try:
                self.root.mainloop()
            except Exception as e:
                logger.error(f"Error in UI main loop: {e}")
    
    def update(self):
        """Update UI (non-blocking)."""
        if self.enabled and self.root:
            try:
                self.root.update_idletasks()
            except Exception as e:
                logger.error(f"Error updating UI: {e}")
    
    def close(self):
        """Close UI."""
        if self.enabled and self.root:
            try:
                self.root.quit()
                self.root.destroy()
            except Exception as e:
                logger.error(f"Error closing UI: {e}")

