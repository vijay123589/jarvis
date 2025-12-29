"""Voice output using TTS."""

import logging
import asyncio
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

from config.settings import TTS_ENGINE, VOICE_RATE, VOICE_VOLUME, ENABLE_VOICE_OUTPUT


class VoiceOutput:
    """Text-to-speech output."""
    
    def __init__(self, engine: str = None):
        """
        Initialize voice output.
        
        Args:
            engine: TTS engine ("pyttsx3" or "edge-tts")
        """
        self.engine_name = engine or TTS_ENGINE
        self.enabled = ENABLE_VOICE_OUTPUT
        self.engine = None
        self._initialize()
    
    def _initialize(self):
        """Initialize TTS engine."""
        if not self.enabled:
            return
        
        try:
            if self.engine_name == "edge-tts" and EDGE_TTS_AVAILABLE:
                logger.info("Using edge-tts engine")
                self.engine = "edge-tts"
            elif PYTTSX3_AVAILABLE:
                logger.info("Using pyttsx3 engine")
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', VOICE_RATE)
                self.engine.setProperty('volume', VOICE_VOLUME)
            else:
                logger.warning("No TTS engine available")
                self.enabled = False
        
        except Exception as e:
            logger.error(f"Error initializing TTS: {e}")
            self.enabled = False
    
    async def speak(self, text: str, wait: bool = True):
        """
        Speak text.
        
        Args:
            text: Text to speak
            wait: Whether to wait for speech to complete
        """
        if not self.enabled or not text:
            return
        
        try:
            if self.engine == "edge-tts":
                await self._speak_edge_tts(text, wait)
            elif self.engine:
                await self._speak_pyttsx3(text, wait)
        
        except Exception as e:
            logger.error(f"Error speaking: {e}")
    
    async def _speak_edge_tts(self, text: str, wait: bool):
        """Speak using edge-tts."""
        try:
            import tempfile
            import os
            import subprocess
            
            communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            temp_file.close()
            
            await communicate.save(temp_file.name)
            
            # Play audio using system default player
            try:
                if os.name == 'nt':  # Windows
                    os.startfile(temp_file.name)
                else:  # Linux/Mac
                    subprocess.Popen(['xdg-open', temp_file.name] if os.name != 'darwin' else ['open', temp_file.name])
            except Exception as play_error:
                logger.warning(f"Could not play audio automatically: {play_error}")
            
            if wait:
                # Wait a bit for audio to play (rough estimate)
                await asyncio.sleep(len(text) * 0.05)  # ~50ms per character
            
            # Cleanup temp file after a delay
            async def cleanup():
                await asyncio.sleep(2)
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
            
            asyncio.create_task(cleanup())
            logger.info(f"Spoke: {text[:50]}...")
        
        except Exception as e:
            logger.error(f"Error in edge-tts: {e}")
    
    async def _speak_pyttsx3(self, text: str, wait: bool):
        """Speak using pyttsx3."""
        try:
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.engine.say, text)
            
            if wait:
                await loop.run_in_executor(None, self.engine.runAndWait)
            else:
                self.engine.startLoop(False)
        
        except Exception as e:
            logger.error(f"Error in pyttsx3: {e}")
    
    def set_rate(self, rate: int):
        """Set speech rate."""
        if self.engine and hasattr(self.engine, 'setProperty'):
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set speech volume."""
        if self.engine and hasattr(self.engine, 'setProperty'):
            self.engine.setProperty('volume', volume)

