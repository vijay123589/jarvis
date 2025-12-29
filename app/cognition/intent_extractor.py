"""Intent extraction using Ollama LLM."""

import logging
import json
from typing import Optional, Dict, Any
import requests

logger = logging.getLogger(__name__)

from config.models import Intent, ScreenContext
from config.settings import OLLAMA_BASE_URL, OLLAMA_MODEL


class IntentExtractor:
    """Extracts intent from natural language using Ollama."""
    
    def __init__(self, base_url: str = None, model: str = None):
        """
        Initialize intent extractor.
        
        Args:
            base_url: Ollama API base URL
            model: Model name to use
        """
        self.base_url = (base_url or OLLAMA_BASE_URL).rstrip('/')
        self.model = model or OLLAMA_MODEL
        self.api_url = f"{self.base_url}/api/generate"
    
    async def extract_intent(self, command: str, context: Optional[ScreenContext] = None) -> Optional[Intent]:
        """
        Extract intent from user command.
        
        Args:
            command: User command text
            context: Optional screen context
            
        Returns:
            Intent object or None if extraction fails
        """
        try:
            prompt = self._build_prompt(command, context)
            response_text = await self._call_ollama(prompt)
            
            # Parse JSON response
            intent_data = self._parse_response(response_text)
            
            if intent_data:
                return Intent(
                    action=intent_data.get("action", "unknown"),
                    target=intent_data.get("target"),
                    parameters=intent_data.get("parameters", {}),
                    confidence=float(intent_data.get("confidence", 0.5)),
                    requires_confirmation=intent_data.get("requires_confirmation", False)
                )
            
            return None
        
        except Exception as e:
            logger.error(f"Error extracting intent: {e}")
            return None
    
    def _build_prompt(self, command: str, context: Optional[ScreenContext] = None) -> str:
        """Build prompt for Ollama."""
        prompt = f"""Extract the intent from this user command. Return JSON only.

User command: "{command}"

"""
        
        if context:
            prompt += f"""Context:
- Active application: {context.application_type or "unknown"}
- Window title: {context.window_title or "unknown"}
- Detected errors: {context.detected_errors}
- Has code visible: {bool(context.detected_code)}

"""
        
        prompt += """Return JSON in this exact format:
{
  "action": "action_name",
  "target": "target_description",
  "parameters": {"key": "value"},
  "confidence": 0.0-1.0,
  "requires_confirmation": true/false
}

Common actions:
- type_text: Type text into current application
- click: Click at location or element
- open_app: Open an application
- close_app: Close an application
- read_screen: Read and analyze screen content
- execute_code: Execute code snippet
- fix_error: Fix detected error in code
- search_file: Search for files
- read_file: Read file content
- write_file: Write content to file
- navigate: Navigate in browser or file explorer
- search_web: Search the web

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
                lambda: requests.post(self.api_url, json=payload, timeout=30)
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
    
    def _parse_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """Parse JSON response from Ollama."""
        try:
            # Try to extract JSON from response
            response_text = response_text.strip()
            
            # Find JSON object in response
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_str = response_text[start:end]
                return json.loads(json_str)
            
            # Try parsing entire response
            return json.loads(response_text)
        
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON response: {e}")
            logger.debug(f"Response text: {response_text}")
            return None
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return None

