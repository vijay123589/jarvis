"""Action executor that coordinates all action modules."""

import logging
import asyncio
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

from config.models import Plan, Action
from config.settings import ACTION_DELAY, VERIFY_ACTIONS
from app.actions.keyboard_controller import KeyboardController
from app.actions.mouse_controller import MouseController
from app.actions.app_controller import AppController
from app.actions.file_operations import FileOperations
from app.actions.code_executor import CodeExecutor
from app.actions.browser_automation import BrowserAutomation


class ActionExecutor:
    """Executes plans by coordinating action modules."""
    
    def __init__(self):
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        self.apps = AppController()
        self.files = FileOperations()
        self.code = CodeExecutor()
        self.browser = BrowserAutomation()
    
    async def execute_plan(self, plan: Plan) -> Dict[str, Any]:
        """
        Execute a plan.
        
        Args:
            plan: Plan to execute
            
        Returns:
            Dictionary with execution results
        """
        results = {
            "success": True,
            "actions_executed": 0,
            "actions_failed": 0,
            "message": "",
            "errors": []
        }
        
        logger.info(f"Executing plan: {plan.goal}")
        
        for i, action in enumerate(plan.actions):
            try:
                logger.info(f"Executing action {i+1}/{len(plan.actions)}: {action.action_type}")
                
                success = await self._execute_action(action)
                
                if success:
                    results["actions_executed"] += 1
                else:
                    results["actions_failed"] += 1
                    results["success"] = False
                    error_msg = f"Action {i+1} failed: {action.action_type}"
                    results["errors"].append(error_msg)
                
                # Delay between actions
                await asyncio.sleep(ACTION_DELAY)
            
            except Exception as e:
                logger.error(f"Error executing action {i+1}: {e}")
                results["actions_failed"] += 1
                results["success"] = False
                results["errors"].append(str(e))
        
        if results["success"]:
            results["message"] = f"Successfully executed {results['actions_executed']} actions"
        else:
            results["message"] = f"Executed {results['actions_executed']} actions, {results['actions_failed']} failed"
        
        return results
    
    async def _execute_action(self, action: Action) -> bool:
        """
        Execute a single action.
        
        Args:
            action: Action to execute
            
        Returns:
            True if successful
        """
        try:
            action_type = action.action_type.lower()
            
            if action_type == "type_text":
                text = action.parameters.get("text", "")
                self.keyboard.type_text(text)
                return True
            
            elif action_type == "key_press":
                keys = action.parameters.get("keys", [])
                if isinstance(keys, list):
                    self.keyboard.press_hotkey(*keys)
                else:
                    self.keyboard.press_key(keys)
                return True
            
            elif action_type == "click":
                x = action.parameters.get("x")
                y = action.parameters.get("y")
                button = action.parameters.get("button", "left")
                self.mouse.click(x, y, button)
                return True
            
            elif action_type == "move":
                x = action.parameters.get("x")
                y = action.parameters.get("y")
                duration = action.parameters.get("duration", 0.5)
                self.mouse.move_to(x, y, duration)
                return True
            
            elif action_type == "open_app":
                app_name = action.parameters.get("app_name", action.target)
                path = action.parameters.get("path")
                return self.apps.open_app(app_name, path)
            
            elif action_type == "close_app":
                app_name = action.parameters.get("app_name", action.target)
                return self.apps.close_app(app_name)
            
            elif action_type == "read_file":
                path = action.parameters.get("path", action.target)
                content = self.files.read_file(path)
                return content is not None
            
            elif action_type == "write_file":
                path = action.parameters.get("path", action.target)
                content = action.parameters.get("content", "")
                append = action.parameters.get("append", False)
                return self.files.write_file(path, content, append)
            
            elif action_type == "delete_file":
                path = action.parameters.get("path", action.target)
                return self.files.delete_file(path)
            
            elif action_type == "execute_command":
                command = action.parameters.get("command", "")
                result = self.code.execute_command(command)
                return result["success"]
            
            elif action_type == "execute_code":
                code = action.parameters.get("code", "")
                result = self.code.execute_python(code)
                return result["success"]
            
            elif action_type == "open_url":
                url = action.parameters.get("url", action.target)
                return self.browser.open_url(url)
            
            elif action_type == "search_web":
                query = action.parameters.get("query", action.target)
                engine = action.parameters.get("engine", "google")
                return self.browser.search(query, engine)
            
            elif action_type == "wait":
                seconds = action.parameters.get("seconds", 1.0)
                await asyncio.sleep(seconds)
                return True
            
            else:
                logger.warning(f"Unknown action type: {action_type}")
                return False
        
        except Exception as e:
            logger.error(f"Error executing action {action.action_type}: {e}")
            return False

