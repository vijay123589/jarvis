"""Learning engine for pattern recognition."""

import logging
from typing import List, Dict, Any
from collections import Counter

logger = logging.getLogger(__name__)

from app.memory.memory_store import MemoryStore


class LearningEngine:
    """Learns patterns from command history."""
    
    def __init__(self, memory_store: MemoryStore):
        self.memory_store = memory_store
    
    def analyze_patterns(self) -> List[Dict[str, Any]]:
        """
        Analyze command history for patterns.
        
        Returns:
            List of detected patterns
        """
        commands = self.memory_store.data.get("commands", [])
        
        if len(commands) < 5:
            return []
        
        patterns = []
        
        # Pattern 1: Common action sequences
        action_sequences = []
        for cmd in commands[-50:]:
            intent = cmd.get("intent", {})
            action = intent.get("action", "")
            if action:
                action_sequences.append(action)
        
        # Find common sequences
        if len(action_sequences) >= 3:
            common_actions = Counter(action_sequences).most_common(5)
            for action, count in common_actions:
                if count >= 3:
                    patterns.append({
                        "type": "common_action",
                        "pattern": action,
                        "frequency": count,
                        "description": f"User frequently uses action: {action}"
                    })
        
        # Pattern 2: Time-based patterns (e.g., user always formats code after writing)
        # This is a simplified version - can be enhanced with more sophisticated analysis
        
        logger.info(f"Detected {len(patterns)} patterns")
        return patterns
    
    def learn_from_outcome(self, command: str, success: bool, context: Dict[str, Any] = None):
        """Learn from command outcome."""
        # Store pattern if command succeeded and was similar to previous successful commands
        if success:
            # Simple pattern: if user does this frequently, remember it
            similar_commands = self.memory_store.search_commands(command, limit=5)
            if len(similar_commands) >= 3:
                # User seems to prefer this approach
                pattern_desc = f"User prefers: {command}"
                self.memory_store.store_pattern(command, pattern_desc)
        
        logger.debug(f"Learned from outcome: {command} (success={success})")

