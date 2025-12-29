"""Main orchestrator for coordinating JARVIS-CORE modules."""

import logging
from typing import Optional
from config.models import SystemState
from app.core.state_manager import StateManager

logger = logging.getLogger(__name__)


class Orchestrator:
    """Coordinates all JARVIS-CORE modules."""
    
    def __init__(self):
        self.state_manager = StateManager()
        self.input_layer = None
        self.perception_layer = None
        self.cognition_layer = None
        self.action_layer = None
        self.memory_layer = None
        self.output_layer = None
        self.ui_layer = None
        
        # Register state change handler
        self.state_manager.register_callback(self._on_state_change)
        
    def _on_state_change(self, old_state: SystemState, new_state: SystemState):
        """Handle state changes."""
        logger.debug(f"State changed from {old_state.value} to {new_state.value}")
        # Update UI if available
        if self.ui_layer:
            try:
                self.ui_layer.update_state(new_state)
            except Exception as e:
                logger.error(f"Error updating UI state: {e}")
    
    def initialize(self):
        """Initialize all modules."""
        logger.info("Initializing JARVIS-CORE orchestrator...")
        
        try:
            # Initialize layers if not already registered
            if not self.perception_layer:
                from app.perception.perception_layer import PerceptionLayer
                self.perception_layer = PerceptionLayer()
            
            if not self.cognition_layer:
                from app.cognition.cognition_layer import CognitionLayer
                self.cognition_layer = CognitionLayer()
            
            if not self.action_layer:
                from app.actions.action_executor import ActionExecutor
                self.action_layer = ActionExecutor()
            
            if not self.memory_layer:
                from app.memory.memory_store import MemoryStore
                self.memory_layer = MemoryStore()
            
            if not self.output_layer:
                from app.output.output_layer import OutputLayer
                self.output_layer = OutputLayer()
            
            logger.info("Orchestrator initialized successfully")
            self.state_manager.set_state(SystemState.IDLE)
        except Exception as e:
            logger.error(f"Error initializing orchestrator: {e}")
            self.state_manager.set_state(SystemState.ERROR, "Initialization failed")
            raise
    
    def register_input_layer(self, input_layer):
        """Register input layer module."""
        self.input_layer = input_layer
        logger.info("Input layer registered")
    
    def register_perception_layer(self, perception_layer):
        """Register perception layer module."""
        self.perception_layer = perception_layer
        logger.info("Perception layer registered")
    
    def register_cognition_layer(self, cognition_layer):
        """Register cognition layer module."""
        self.cognition_layer = cognition_layer
        logger.info("Cognition layer registered")
    
    def register_action_layer(self, action_layer):
        """Register action layer module."""
        self.action_layer = action_layer
        logger.info("Action layer registered")
    
    def register_memory_layer(self, memory_layer):
        """Register memory layer module."""
        self.memory_layer = memory_layer
        logger.info("Memory layer registered")
    
    def register_output_layer(self, output_layer):
        """Register output layer module."""
        self.output_layer = output_layer
        logger.info("Output layer registered")
    
    def register_ui_layer(self, ui_layer):
        """Register UI layer module."""
        self.ui_layer = ui_layer
        logger.info("UI layer registered")
    
    async def process_command(self, command: str) -> Optional[str]:
        """
        Main command processing pipeline.
        
        Args:
            command: User command (voice or text)
            
        Returns:
            Response message if available
        """
        try:
            # Update state
            self.state_manager.set_state(SystemState.THINKING, "Processing command")
            
            # Get screen context
            context = None
            if self.perception_layer:
                context = self.perception_layer.get_current_context()
            
            # Extract intent
            intent = None
            if self.cognition_layer:
                intent = await self.cognition_layer.extract_intent(command, context)
            
            if not intent:
                self.state_manager.set_state(SystemState.DONE)
                return "I couldn't understand that command."
            
            # Check memory for relevant information
            memory_context = None
            if self.memory_layer:
                memory_context = self.memory_layer.get_relevant_memory(intent)
            
            # Create plan
            plan = None
            if self.cognition_layer:
                plan = await self.cognition_layer.create_plan(intent, context, memory_context)
            
            if not plan:
                self.state_manager.set_state(SystemState.DONE)
                return "I couldn't create a plan for that command."
            
            # Execute plan
            if plan.requires_confirmation:
                response = await self._request_confirmation(plan)
                if not response:
                    self.state_manager.set_state(SystemState.DONE)
                    return "Command cancelled."
            
            self.state_manager.set_state(SystemState.EXECUTING, plan.goal)
            
            result = None
            if self.action_layer:
                result = await self.action_layer.execute_plan(plan)
            
            # Store in memory
            if self.memory_layer:
                self.memory_layer.store_command(command, intent, plan, result)
            
            self.state_manager.set_state(SystemState.DONE)
            
            # Format response
            response_message = result.get("message", "Command executed successfully.") if result else "Command completed."
            
            # Output response
            if self.output_layer:
                await self.output_layer.speak(response_message)
            
            return response_message
            
        except Exception as e:
            logger.error(f"Error processing command: {e}", exc_info=True)
            self.state_manager.set_state(SystemState.ERROR, str(e))
            return f"Error: {str(e)}"
        finally:
            # Return to idle after a delay (only if not already in error state)
            if self.state_manager.state != SystemState.ERROR:
                import asyncio
                await asyncio.sleep(1)
                self.state_manager.set_state(SystemState.IDLE)
    
    async def _request_confirmation(self, plan) -> bool:
        """Request user confirmation for a plan."""
        if self.output_layer:
            message = f"This action will: {plan.goal}. Continue? (yes/no)"
            await self.output_layer.speak(message)
            # For now, auto-confirm (will be enhanced with input handling)
            return True
        return True
    
    def shutdown(self):
        """Shutdown orchestrator and all modules."""
        logger.info("Shutting down JARVIS-CORE orchestrator...")
        self.state_manager.set_state(SystemState.IDLE)
        # Cleanup modules will be handled here
        logger.info("Orchestrator shut down")

