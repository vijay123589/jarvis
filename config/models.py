"""Data models for JARVIS-CORE system."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class SystemState(Enum):
    """System operational states."""
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    EXECUTING = "executing"
    DONE = "done"
    ERROR = "error"


@dataclass
class Intent:
    """Extracted intent from user input."""
    action: str
    target: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.0
    requires_confirmation: bool = False


@dataclass
class ScreenContext:
    """Current screen context information."""
    active_window: Optional[str] = None
    window_title: Optional[str] = None
    visible_text: Optional[str] = None
    cursor_position: Optional[tuple] = None
    detected_code: Optional[str] = None
    detected_errors: List[str] = field(default_factory=list)
    application_type: Optional[str] = None  # e.g., "vscode", "browser", "terminal"


@dataclass
class Action:
    """An executable action."""
    action_type: str  # e.g., "type_text", "click", "open_app"
    target: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    verification: Optional[str] = None  # How to verify this action succeeded


@dataclass
class Plan:
    """A plan consisting of multiple actions."""
    goal: str
    actions: List[Action] = field(default_factory=list)
    estimated_time: Optional[float] = None
    requires_confirmation: bool = False


@dataclass
class MemoryEntry:
    """A single memory entry."""
    timestamp: str
    category: str  # e.g., "preference", "command", "pattern", "fact"
    key: str
    value: Any
    context: Dict[str, Any] = field(default_factory=dict)

