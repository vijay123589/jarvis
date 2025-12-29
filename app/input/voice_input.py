"""Voice input using Whisper for local speech recognition."""

import logging
import queue
import threading
import time
from typing import Optional, Callable

logger = logging.getLogger(__name__)

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    logger.warning("numpy not available, audio processing may be limited")

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    logger.warning("pyaudio not available, voice input will be disabled")

WHISPER_AVAILABLE = False
USE_FASTER_WHISPER = False

try:
    import whisper
    WHISPER_AVAILABLE = True
    USE_FASTER_WHISPER = False
except ImportError:
    try:
        from faster_whisper import WhisperModel
        WHISPER_AVAILABLE = True
        USE_FASTER_WHISPER = True
    except ImportError:
        WHISPER_AVAILABLE = False
        USE_FASTER_WHISPER = False
        logger.warning("Whisper not available, voice input will be disabled")

from config.settings import (
    WHISPER_MODEL_SIZE,
    USE_FASTER_WHISPER,
    SAMPLE_RATE,
    CHUNK_SIZE,
    AUDIO_CHANNELS,
    WAKE_WORD,
    STOP_WORDS,
)


class VoiceInput:
    """Voice input handler using Whisper for transcription."""
    
    def __init__(self, model_size: str = None, use_faster_whisper: bool = None):
        """
        Initialize voice input handler.
        
        Args:
            model_size: Whisper model size (tiny/base/small/medium/large)
            use_faster_whisper: Whether to use faster-whisper library
        """
        self.model_size = model_size or WHISPER_MODEL_SIZE
        self.use_faster_whisper = use_faster_whisper if use_faster_whisper is not None else USE_FASTER_WHISPER
        self.wake_word = WAKE_WORD.lower()
        self.stop_words = [w.lower() for w in STOP_WORDS]
        
        self.model = None
        self.audio_queue = queue.Queue()
        self.is_listening = False
        self.is_processing = False
        self.audio_thread = None
        self.process_thread = None
        
        self.on_transcription_callback: Optional[Callable[[str], None]] = None
        self.on_wake_word_callback: Optional[Callable[[], None]] = None
        
        if not PYAUDIO_AVAILABLE:
            logger.error("pyaudio not available, voice input disabled")
            return
        
        if not WHISPER_AVAILABLE:
            logger.error("Whisper not available, voice input disabled")
            return
        
        self._load_model()
    
    def _load_model(self):
        """Load Whisper model."""
        try:
            if self.use_faster_whisper:
                from faster_whisper import WhisperModel
                logger.info(f"Loading faster-whisper model: {self.model_size}")
                self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
            else:
                logger.info(f"Loading whisper model: {self.model_size}")
                self.model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            self.model = None
    
    def start_listening(self):
        """Start continuous listening."""
        if not self.model:
            logger.error("Model not loaded, cannot start listening")
            return False
        
        if self.is_listening:
            logger.warning("Already listening")
            return True
        
        self.is_listening = True
        
        # Start audio capture thread
        self.audio_thread = threading.Thread(target=self._audio_capture_loop, daemon=True)
        self.audio_thread.start()
        
        # Start processing thread
        self.process_thread = threading.Thread(target=self._process_audio_loop, daemon=True)
        self.process_thread.start()
        
        logger.info("Voice input started")
        return True
    
    def stop_listening(self):
        """Stop listening."""
        self.is_listening = False
        
        if self.audio_thread:
            self.audio_thread.join(timeout=2)
        if self.process_thread:
            self.process_thread.join(timeout=2)
        
        logger.info("Voice input stopped")
    
    def _audio_capture_loop(self):
        """Capture audio from microphone."""
        audio = pyaudio.PyAudio()
        
        try:
            stream = audio.open(
                format=pyaudio.paInt16,
                channels=AUDIO_CHANNELS,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=CHUNK_SIZE
            )
            
            logger.info("Audio stream opened")
            
            while self.is_listening:
                try:
                    data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
                    self.audio_queue.put(data)
                except Exception as e:
                    logger.error(f"Error reading audio: {e}")
                    break
            
            stream.stop_stream()
            stream.close()
        except Exception as e:
            logger.error(f"Error in audio capture: {e}")
        finally:
            audio.terminate()
    
    def _process_audio_loop(self):
        """Process audio chunks and transcribe."""
        audio_buffer = []
        buffer_duration = 3  # seconds
        buffer_size = int(SAMPLE_RATE * buffer_duration / CHUNK_SIZE) * CHUNK_SIZE
        
        silence_threshold = 0.01
        silence_duration = 1.0  # seconds
        last_sound_time = time.time()
        
        while self.is_listening:
            try:
                # Collect audio data
                chunk = self.audio_queue.get(timeout=0.1)
                audio_buffer.append(chunk)
                
                # Convert to numpy array
                audio_data = None
                if NUMPY_AVAILABLE:
                    audio_data = np.frombuffer(b''.join(audio_buffer), dtype=np.int16).astype(np.float32) / 32768.0
                    # Check for silence
                    if np.abs(audio_data).mean() > silence_threshold:
                        last_sound_time = time.time()
                else:
                    # Fallback: simple amplitude check
                    audio_bytes = b''.join(audio_buffer)
                    max_amplitude = max(abs(int.from_bytes(audio_bytes[i:i+2], 'little', signed=True)) 
                                       for i in range(0, min(len(audio_bytes), 1024), 2))
                    if max_amplitude > 1000:  # Rough threshold
                        last_sound_time = time.time()
                    audio_data = b''.join(audio_buffer)  # Use raw bytes as fallback
                
                # Process when buffer is full or after silence
                should_process = (
                    len(audio_buffer) * CHUNK_SIZE >= buffer_size or
                    (time.time() - last_sound_time > silence_duration and len(audio_buffer) > 0)
                )
                
                if should_process and len(audio_buffer) > 0 and audio_data is not None:
                    self._transcribe_audio(audio_data)
                    audio_buffer = []
                    last_sound_time = time.time()
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing audio: {e}")
    
    def _transcribe_audio(self, audio_data):
        """Transcribe audio using Whisper."""
        if self.is_processing:
            return
        
        if not self.model:
            return
        
        self.is_processing = True
        
        try:
            # Convert to numpy array if needed (for Whisper)
            if not NUMPY_AVAILABLE and isinstance(audio_data, bytes):
                # Fallback: convert bytes to numpy array
                import array
                audio_array = array.array('h', audio_data)
                if self.use_faster_whisper:
                    # faster-whisper might accept this
                    audio_data = audio_array
                else:
                    # openai-whisper needs numpy
                    logger.warning("numpy required for Whisper transcription")
                    return
            elif NUMPY_AVAILABLE and isinstance(audio_data, bytes):
                audio_data = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
            
            if self.use_faster_whisper:
                segments, info = self.model.transcribe(
                    audio_data,
                    beam_size=5,
                    language="en"
                )
                text = " ".join([segment.text for segment in segments]).strip()
            else:
                result = self.model.transcribe(audio_data, language="en")
                text = result["text"].strip()
            
            if text:
                logger.info(f"Transcribed: {text}")
                self._handle_transcription(text)
        
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
        finally:
            self.is_processing = False
    
    def _handle_transcription(self, text: str):
        """Handle transcribed text."""
        text_lower = text.lower()
        
        # Check for wake word
        if self.wake_word in text_lower:
            logger.info(f"Wake word '{self.wake_word}' detected")
            if self.on_wake_word_callback:
                self.on_wake_word_callback()
            # Remove wake word from text
            text = text.replace(self.wake_word, "", 1).strip()
            if not text:
                return
        
        # Check for stop words
        for stop_word in self.stop_words:
            if stop_word in text_lower:
                logger.info(f"Stop word '{stop_word}' detected")
                return
        
        # Call transcription callback
        if self.on_transcription_callback:
            self.on_transcription_callback(text)
    
    def transcribe_file(self, audio_file: str) -> str:
        """
        Transcribe an audio file.
        
        Args:
            audio_file: Path to audio file
            
        Returns:
            Transcribed text
        """
        if not self.model:
            raise RuntimeError("Whisper model not loaded")
        
        try:
            if self.use_faster_whisper:
                segments, info = self.model.transcribe(audio_file, language="en")
                text = " ".join([segment.text for segment in segments]).strip()
            else:
                result = self.model.transcribe(audio_file, language="en")
                text = result["text"].strip()
            
            return text
        except Exception as e:
            logger.error(f"Error transcribing file: {e}")
            raise
    
    def register_transcription_callback(self, callback: Callable[[str], None]):
        """Register callback for transcriptions."""
        self.on_transcription_callback = callback
    
    def register_wake_word_callback(self, callback: Callable[[], None]):
        """Register callback for wake word detection."""
        self.on_wake_word_callback = callback

