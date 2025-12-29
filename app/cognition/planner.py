"""Task planning and decomposition."""

import logging
from typing import Optional, List, Dict, Any
import requests

logger = logging.getLogger(__name__)

from config.models import Intent, Plan, Action, ScreenContext
from config.settings import OLLAMA_BASE_URL, OLLAMA_MODEL, MAX_PLAN_LENGTH


class Planner:
    """Creates execution plans from intents."""
    
    def __init__(self, base_url: str = None, model: str = None):
        """
        Initialize planner.
        
        Args:
            base_url: Ollama API base URL
            model: Model name to use
        """
        self.base_url = (base_url or OLLAMA_BASE_URL).rstrip('/')
        self.model = model or OLLAMA_MODEL
        self.api_url = f"{self.base_url}/api/generate"
    
    async def create_plan(self, intent: Intent, context: Optional[ScreenContext] = None, 
                         memory: Optional[Dict] = None) -> Optional[Plan]:
        """
        Create execution plan from intent.
        
        Args:
            intent: Extracted intent
            context: Screen context
            memory: Relevant memory context
            
        Returns:
            Plan object or None if planning fails
        """
        try:
            prompt = self._build_planning_prompt(intent, context, memory)
            response_text = await self._call_ollama(prompt)
            
            plan_data = self._parse_plan_response(response_text)
            
            if plan_data:
                actions = [
                    Action(
                        action_type=action.get("type"),
                        target=action.get("target"),
                        parameters=action.get("parameters", {}),
                        verification=action.get("verification")
                    )
                    for action in plan_data.get("actions", [])
                ]
                
                # Limit plan length
                if len(actions) > MAX_PLAN_LENGTH:
                    actions = actions[:MAX_PLAN_LENGTH]
                    logger.warning(f"Plan truncated to {MAX_PLAN_LENGTH} actions")
                
                return Plan(
                    goal=plan_data.get("goal", intent.action),
                    actions=actions,
                    estimated_time=plan_data.get("estimated_time"),
                    requires_confirmation=intent.requires_confirmation or plan_data.get("requires_confirmation", False)
                )
            
            return None
        
        except Exception as e:
            logger.error(f"Error creating plan: {e}")
            return None
    
    def _build_planning_prompt(self, intent: Intent, context: Optional[ScreenContext], 
                              memory: Optional[Dict]) -> str:
        """Build planning prompt for Ollama."""
        prompt = f"""Create a step-by-step execution plan for this intent. Return JSON only.

Intent:
- Action: {intent.action}
- Target: {intent.target or "none"}
- Parameters: {intent.parameters}

"""
        
        if context:
            prompt += f"""Screen Context:
- Application: {context.application_type or "unknown"}
- Has errors: {bool(context.detected_errors)}
- Has code: {bool(context.detected_code)}

"""
        
        if memory:
            prompt += f"""Relevant Memory:
{memory}

"""
        
        prompt += """Return JSON in this exact format:
{
  "goal": "description of what this plan achieves",
  "actions": [
    {
      "type": "action_type",
      "target": "target_description",
      "parameters": {{"key": "value"}},
      "verification": "how to verify this action succeeded"
    }
  ],
  "estimated_time": 10.5,
  "requires_confirmation": true/false
}

Available action types:
- type_text: Type text (parameters: {"text": "..."})
- click: Click at location (parameters: {"x": 100, "y": 200} or {"element": "..."})
- key_press: Press key(s) (parameters: {"keys": ["ctrl", "s"]})
- open_app: Open application (parameters: {"app_name": "..."})
- close_app: Close application
- read_screen: Read screen content
- read_file: Read file (parameters: {"path": "..."})
- write_file: Write file (parameters: {"path": "...", "content": "..."})
- execute_command: Execute system command (parameters: {"command": "..."})
- wait: Wait/delay (parameters: {"seconds": 1.0})

Return only the JSON, no other text:"""
        
        return prompt
    
    async def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API."""
        import asyncio
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }
            
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.post(self.api_url, json=payload, timeout=60)
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Ollama API: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Ollama call: {e}")
            raise
    
    def _parse_plan_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """Parse plan JSON response."""
        try:
            import json
            
            response_text = response_text.strip()
            
            # Find JSON object
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_str = response_text[start:end]
                return json.loads(json_str)
            
            return json.loads(response_text)
        
        except Exception as e:
            logger.error(f"Error parsing plan response: {e}")
            logger.debug(f"Response text: {response_text}")
            return None

