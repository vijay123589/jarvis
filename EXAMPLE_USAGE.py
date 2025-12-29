"""
Example usage of JARVIS-CORE system.

This demonstrates how to use the JARVIS-CORE components programmatically.
"""

import asyncio
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)

from app.core.orchestrator import Orchestrator


async def example_basic_usage():
    """Example of basic JARVIS-CORE usage."""
    
    # Initialize orchestrator
    orchestrator = Orchestrator()
    orchestrator.initialize()
    
    # Example commands to process
    commands = [
        "open notepad",
        "type hello world",
        "read the screen",
    ]
    
    print("Processing example commands...")
    for command in commands:
        print(f"\nCommand: {command}")
        response = await orchestrator.process_command(command)
        print(f"Response: {response}")
        await asyncio.sleep(1)  # Brief pause between commands
    
    orchestrator.shutdown()


async def example_custom_integration():
    """Example of custom integration with JARVIS-CORE."""
    
    from app.input.text_input import TextInput
    from app.cognition.cognition_layer import CognitionLayer
    from app.perception.perception_layer import PerceptionLayer
    from app.actions.action_executor import ActionExecutor
    
    # Initialize individual components
    text_input = TextInput()
    cognition = CognitionLayer()
    perception = PerceptionLayer()
    action_executor = ActionExecutor()
    
    # Process a command manually
    command = "open calculator"
    
    # Get context
    context = perception.get_current_context()
    print(f"Current context: {context.application_type}")
    
    # Extract intent
    intent = await cognition.extract_intent(command, context)
    if intent:
        print(f"Intent: {intent.action}, Target: {intent.target}")
        
        # Create plan
        plan = await cognition.create_plan(intent, context)
        if plan:
            print(f"Plan: {plan.goal}")
            print(f"Actions: {len(plan.actions)}")
            
            # Execute plan
            result = await action_executor.execute_plan(plan)
            print(f"Result: {result}")


if __name__ == "__main__":
    print("JARVIS-CORE Example Usage")
    print("=" * 50)
    
    # Run basic example
    asyncio.run(example_basic_usage())
    
    # Or run custom integration example
    # asyncio.run(example_custom_integration())

