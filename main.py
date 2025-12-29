"""Main entry point for JARVIS-CORE."""

import asyncio
import logging
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jarvis.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

from app.core.orchestrator import Orchestrator
from config.models import SystemState


async def main():
    """Main execution loop."""
    logger.info("Starting JARVIS-CORE...")
    
    # Initialize orchestrator
    orchestrator = Orchestrator()
    
    try:
        orchestrator.initialize()
        
        # Initialize input layer
        from app.input.input_layer import InputLayer
        input_layer = InputLayer(enable_voice=True, enable_text=True)
        
        # Create command queue for async processing
        command_queue = asyncio.Queue()
        
        def queue_command(cmd: str):
            """Queue command for processing."""
            command_queue.put_nowait(cmd)
        
        input_layer.register_command_callback(queue_command)
        orchestrator.register_input_layer(input_layer)
        
        # Initialize UI if enabled
        ui_layer = None
        from config.settings import UI_ENABLED
        if UI_ENABLED:
            try:
                from app.ui.floating_orb import FloatingOrb
                ui_layer = FloatingOrb()
                if ui_layer.enabled:
                    orchestrator.register_ui_layer(ui_layer)
            except Exception as e:
                logger.warning(f"UI initialization failed: {e}")
        
        logger.info("JARVIS-CORE is ready!")
        logger.info("Voice input: Wake word is 'jarvis'")
        logger.info("Text input: Type commands or use interactive mode")
        
        # Command processing task
        async def process_commands():
            """Process commands from queue."""
            while True:
                try:
                    command = await command_queue.get()
                    if command:
                        await orchestrator.process_command(command)
                except Exception as e:
                    logger.error(f"Error processing command: {e}")
                finally:
                    command_queue.task_done()
        
        # Start command processor
        command_task = asyncio.create_task(process_commands())
        
        # Start input listening
        input_layer.start_listening()
        
        # Keep running until interrupted
        try:
            while True:
                await asyncio.sleep(1)
                if ui_layer:
                    ui_layer.update()
        finally:
            # Cancel command processing task
            command_task.cancel()
            try:
                await command_task
            except asyncio.CancelledError:
                pass
            
    except KeyboardInterrupt:
        logger.info("Received shutdown signal...")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
    finally:
        if input_layer:
            input_layer.stop_listening()
        if ui_layer:
            ui_layer.close()
        orchestrator.shutdown()
        logger.info("JARVIS-CORE stopped.")


if __name__ == "__main__":
    asyncio.run(main())

