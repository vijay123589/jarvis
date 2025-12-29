"""Local JSON-based memory store."""

import logging
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

from config.settings import MEMORY_FILE, MEMORY_MAX_ENTRIES
from config.models import MemoryEntry


class MemoryStore:
    """Manages local JSON-based memory storage."""
    
    def __init__(self, memory_file: Path = None):
        """
        Initialize memory store.
        
        Args:
            memory_file: Path to memory JSON file
        """
        self.memory_file = memory_file or MEMORY_FILE
        self.data = {
            "preferences": {},
            "commands": [],
            "patterns": [],
            "facts": []
        }
        self._load()
    
    def _load(self):
        """Load memory from file."""
        try:
            if self.memory_file.exists():
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                logger.info(f"Loaded memory from {self.memory_file}")
            else:
                logger.info("Memory file does not exist, starting with empty memory")
                self._save()
        except Exception as e:
            logger.error(f"Error loading memory: {e}")
            self.data = {
                "preferences": {},
                "commands": [],
                "patterns": [],
                "facts": []
            }
    
    def _save(self):
        """Save memory to file."""
        try:
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            logger.debug("Memory saved")
        except Exception as e:
            logger.error(f"Error saving memory: {e}")
    
    def store_preference(self, key: str, value: Any):
        """Store a user preference."""
        self.data["preferences"][key] = value
        self._save()
        logger.info(f"Stored preference: {key} = {value}")
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference."""
        return self.data["preferences"].get(key, default)
    
    def store_command(self, command: str, intent: Any, plan: Any, result: Any):
        """Store a command execution."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "intent": {
                "action": intent.action if hasattr(intent, 'action') else str(intent),
                "target": intent.target if hasattr(intent, 'target') else None,
            },
            "plan_goal": plan.goal if hasattr(plan, 'goal') else str(plan),
            "result": result if isinstance(result, (str, int, float, bool, dict, list)) else str(result)
        }
        
        self.data["commands"].append(entry)
        
        # Limit command history
        if len(self.data["commands"]) > MEMORY_MAX_ENTRIES:
            self.data["commands"] = self.data["commands"][-MEMORY_MAX_ENTRIES:]
        
        self._save()
        logger.debug(f"Stored command: {command}")
    
    def store_pattern(self, pattern: str, description: str):
        """Store a learned pattern."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "pattern": pattern,
            "description": description
        }
        
        self.data["patterns"].append(entry)
        self._save()
        logger.info(f"Stored pattern: {pattern}")
    
    def store_fact(self, key: str, value: Any, context: Dict[str, Any] = None):
        """Store a contextual fact."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "key": key,
            "value": value,
            "context": context or {}
        }
        
        self.data["facts"].append(entry)
        self._save()
        logger.info(f"Stored fact: {key} = {value}")
    
    def get_relevant_memory(self, intent: Any) -> Optional[Dict[str, Any]]:
        """
        Get relevant memory for an intent.
        
        Args:
            intent: Intent object
            
        Returns:
            Dictionary with relevant memory context
        """
        context = {
            "preferences": {},
            "relevant_commands": [],
            "patterns": [],
            "facts": []
        }
        
        action = intent.action if hasattr(intent, 'action') else str(intent)
        target = intent.target if hasattr(intent, 'target') else None
        
        # Get relevant preferences
        context["preferences"] = self.data["preferences"].copy()
        
        # Get recent relevant commands (last 10)
        relevant_commands = [
            cmd for cmd in self.data["commands"][-50:]
            if action in cmd.get("intent", {}).get("action", "")
        ]
        context["relevant_commands"] = relevant_commands[-10:]
        
        # Get relevant patterns
        context["patterns"] = self.data["patterns"][-10:]
        
        # Get relevant facts
        if target:
            relevant_facts = [
                fact for fact in self.data["facts"][-50:]
                if target.lower() in fact.get("key", "").lower()
            ]
            context["facts"] = relevant_facts[-10:]
        
        return context
    
    def search_commands(self, query: str, limit: int = 10) -> List[Dict]:
        """Search command history."""
        query_lower = query.lower()
        matches = [
            cmd for cmd in self.data["commands"]
            if query_lower in cmd.get("command", "").lower()
        ]
        return matches[-limit:]
    
    def clear_old_entries(self, days: int = 30):
        """Clear entries older than specified days."""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=days)
        cutoff_str = cutoff.isoformat()
        
        original_count = len(self.data["commands"])
        self.data["commands"] = [
            cmd for cmd in self.data["commands"]
            if cmd.get("timestamp", "") > cutoff_str
        ]
        
        removed = original_count - len(self.data["commands"])
        self._save()
        logger.info(f"Cleared {removed} old command entries")
        return removed

