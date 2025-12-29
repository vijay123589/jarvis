"""Cognition layer wrapper that combines intent extraction and planning."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

from config.models import Intent, Plan, ScreenContext
from app.cognition.intent_extractor import IntentExtractor
from app.cognition.planner import Planner
from app.cognition.decision_engine import DecisionEngine


class CognitionLayer:
    """Wrapper for cognition layer components."""
    
    def __init__(self, ollama_base_url: str = None, model: str = None):
        """
        Initialize cognition layer.
        
        Args:
            ollama_base_url: Ollama API base URL
            model: Model name
        """
        self.intent_extractor = IntentExtractor(ollama_base_url, model)
        self.planner = Planner(ollama_base_url, model)
        self.decision_engine = DecisionEngine()
    
    async def extract_intent(self, command: str, context: Optional[ScreenContext] = None) -> Optional[Intent]:
        """Extract intent from command."""
        return await self.intent_extractor.extract_intent(command, context)
    
    async def create_plan(self, intent: Intent, context: Optional[ScreenContext] = None, 
                         memory: Optional[dict] = None) -> Optional[Plan]:
        """Create execution plan from intent."""
        return await self.planner.create_plan(intent, context, memory)
    
    def should_confirm(self, action) -> bool:
        """Check if action requires confirmation."""
        return self.decision_engine.should_confirm(action)

