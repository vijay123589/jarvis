"""Preference management."""

import logging
from typing import Any, Optional
from pathlib import Path
import json

logger = logging.getLogger(__name__)

from config.settings import PREFERENCES_FILE


class PreferenceManager:
    """Manages user preferences."""
    
    def __init__(self, preferences_file: Path = None):
        """
        Initialize preference manager.
        
        Args:
            preferences_file: Path to preferences JSON file
        """
        self.preferences_file = preferences_file or PREFERENCES_FILE
        self.preferences = {}
        self._load()
    
    def _load(self):
        """Load preferences from file."""
        try:
            if self.preferences_file.exists():
                with open(self.preferences_file, 'r', encoding='utf-8') as f:
                    self.preferences = json.load(f)
                logger.info(f"Loaded preferences from {self.preferences_file}")
            else:
                logger.info("Preferences file does not exist, starting with defaults")
                self.preferences = {
                    "voice_enabled": True,
                    "ui_enabled": False,
                    "confirmations": "high",
                    "learning_enabled": True
                }
                self._save()
        except Exception as e:
            logger.error(f"Error loading preferences: {e}")
            self.preferences = {}
    
    def _save(self):
        """Save preferences to file."""
        try:
            self.preferences_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.preferences_file, 'w', encoding='utf-8') as f:
                json.dump(self.preferences, f, indent=2, ensure_ascii=False)
            logger.debug("Preferences saved")
        except Exception as e:
            logger.error(f"Error saving preferences: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a preference value."""
        return self.preferences.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set a preference value."""
        self.preferences[key] = value
        self._save()
        logger.info(f"Set preference: {key} = {value}")
    
    def get_all(self) -> dict:
        """Get all preferences."""
        return self.preferences.copy()

