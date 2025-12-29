"""Decision engine for autonomous action selection."""

import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

from config.models import Intent, Action, ScreenContext
from config.settings import ACTION_CONFIRMATION_THRESHOLD, REQUIRE_CONFIRMATION_FOR


class DecisionEngine:
    """Makes autonomous decisions about actions."""
    
    def __init__(self):
        self.confirmation_threshold = ACTION_CONFIRMATION_THRESHOLD
        self.require_confirmation_for = REQUIRE_CONFIRMATION_FOR
    
    def should_confirm(self, action: Action) -> bool:
        """
        Determine if action requires confirmation.
        
        Args:
            action: Action to check
            
        Returns:
            True if confirmation is required
        """
        # Check if action type requires confirmation
        if action.action_type in self.require_confirmation_for:
            return True
        
        # Check threshold level
        if self.confirmation_threshold == "high":
            return True
        elif self.confirmation_threshold == "medium":
            # Only confirm destructive actions
            destructive_actions = ["delete", "remove", "close", "shutdown", "format"]
            return any(destructive in action.action_type.lower() for destructive in destructive_actions)
        else:  # low
            return False
    
    def evaluate_action_safety(self, action: Action, context: Optional[ScreenContext] = None) -> Dict[str, Any]:
        """
        Evaluate safety of an action.
        
        Args:
            action: Action to evaluate
            context: Current screen context
            
        Returns:
            Dictionary with safety assessment
        """
        safety_score = 1.0
        warnings = []
        
        # Check for destructive actions
        destructive_keywords = ["delete", "remove", "format", "clear", "wipe"]
        if any(keyword in action.action_type.lower() for keyword in destructive_keywords):
            safety_score *= 0.3
            warnings.append("Destructive action detected")
        
        # Check for system-level actions
        system_keywords = ["shutdown", "restart", "kill", "terminate"]
        if any(keyword in action.action_type.lower() for keyword in system_keywords):
            safety_score *= 0.2
            warnings.append("System-level action detected")
        
        # Check context relevance
        if context:
            # If action is file-related but no file context, lower safety
            if "file" in action.action_type.lower() and not context.detected_code:
                safety_score *= 0.8
                warnings.append("File action without file context")
        
        return {
            "safety_score": safety_score,
            "warnings": warnings,
            "requires_confirmation": safety_score < 0.5
        }

