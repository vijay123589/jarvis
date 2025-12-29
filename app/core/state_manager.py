"""State management for JARVIS-CORE system."""

import threading
from typing import Optional, Callable
from enum import Enum
from config.models import SystemState
import logging

logger = logging.getLogger(__name__)


class StateManager:
    """Manages system state transitions and notifications."""
    
    def __init__(self):
        self._state = SystemState.IDLE
        self._lock = threading.Lock()
        self._state_change_callbacks: list[Callable[[SystemState, SystemState], None]] = []
        self._state_history: list[tuple[float, SystemState]] = []
        self._current_task: Optional[str] = None
        
    @property
    def state(self) -> SystemState:
        """Get current system state."""
        return self._state
    
    @property
    def current_task(self) -> Optional[str]:
        """Get current task description."""
        return self._current_task
    
    def set_state(self, new_state: SystemState, task: Optional[str] = None) -> bool:
        """
        Transition to a new state.
        
        Args:
            new_state: The new state to transition to
            task: Optional task description
            
        Returns:
            True if transition was successful, False otherwise
        """
        with self._lock:
            old_state = self._state
            
            # Validate state transition
            if not self._is_valid_transition(old_state, new_state):
                logger.warning(f"Invalid state transition: {old_state.value} -> {new_state.value}")
                return False
            
            self._state = new_state
            self._current_task = task
            
            # Record state change
            import time
            self._state_history.append((time.time(), new_state))
            
            logger.info(f"State transition: {old_state.value} -> {new_state.value} (task: {task})")
            
            # Notify callbacks
            for callback in self._state_change_callbacks:
                try:
                    callback(old_state, new_state)
                except Exception as e:
                    logger.error(f"Error in state change callback: {e}")
            
            return True
    
    def _is_valid_transition(self, old_state: SystemState, new_state: SystemState) -> bool:
        """Check if state transition is valid."""
        # Allow any state to go to ERROR or DONE
        if new_state in (SystemState.ERROR, SystemState.DONE):
            return True
        
        # Allow ERROR to go back to IDLE
        if old_state == SystemState.ERROR and new_state == SystemState.IDLE:
            return True
        
        # Allow DONE to go back to IDLE
        if old_state == SystemState.DONE and new_state == SystemState.IDLE:
            return True
        
        # Typical flow: IDLE -> LISTENING -> THINKING -> EXECUTING -> DONE -> IDLE
        valid_transitions = {
            SystemState.IDLE: [SystemState.LISTENING, SystemState.THINKING],
            SystemState.LISTENING: [SystemState.THINKING, SystemState.IDLE],
            SystemState.THINKING: [SystemState.EXECUTING, SystemState.DONE, SystemState.IDLE],
            SystemState.EXECUTING: [SystemState.DONE, SystemState.ERROR, SystemState.THINKING],
            SystemState.DONE: [SystemState.IDLE],
        }
        
        return new_state in valid_transitions.get(old_state, [])
    
    def register_callback(self, callback: Callable[[SystemState, SystemState], None]):
        """Register a callback for state changes."""
        self._state_change_callbacks.append(callback)
    
    def unregister_callback(self, callback: Callable[[SystemState, SystemState], None]):
        """Unregister a state change callback."""
        if callback in self._state_change_callbacks:
            self._state_change_callbacks.remove(callback)
    
    def get_state_history(self, limit: int = 10) -> list[tuple[float, SystemState]]:
        """Get recent state history."""
        return self._state_history[-limit:]
    
    def reset(self):
        """Reset state manager to initial state."""
        with self._lock:
            self._state = SystemState.IDLE
            self._current_task = None
            logger.info("State manager reset to IDLE")

