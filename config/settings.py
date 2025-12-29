"""Configuration settings for JARVIS-CORE."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MEMORY_FILE = DATA_DIR / "memory.json"
PREFERENCES_FILE = DATA_DIR / "preferences.json"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")  # or mistral, phi-3

# Whisper Configuration
WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")  # tiny/base/small/medium/large
USE_FASTER_WHISPER = os.getenv("USE_FASTER_WHISPER", "true").lower() == "true"
WAKE_WORD = os.getenv("WAKE_WORD", "jarvis")
STOP_WORDS = ["stop", "cancel", "abort"]

# Audio Configuration
SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
AUDIO_CHANNELS = 1
AUDIO_FORMAT = "int16"

# Screen Reading Configuration
SCREEN_CAPTURE_FPS = 2  # Frames per second for screen monitoring
OCR_ENGINE = os.getenv("OCR_ENGINE", "windows")  # "windows" or "tesseract"
CODE_EDITOR_PATTERNS = {
    "vscode": ["Visual Studio Code", "Code.exe"],
    "pycharm": ["PyCharm", "pycharm64.exe"],
    "sublime": ["Sublime Text", "sublime_text.exe"],
    "notepad++": ["Notepad++", "notepad++.exe"],
}

# Action Configuration
ACTION_CONFIRMATION_THRESHOLD = "high"  # low, medium, high
REQUIRE_CONFIRMATION_FOR = [
    "delete_file",
    "close_app",
    "system_shutdown",
    "modify_system_settings",
]
ACTION_DELAY = 0.1  # Delay between actions in seconds
VERIFY_ACTIONS = True  # Whether to verify actions succeeded

# Memory Configuration
MEMORY_MAX_ENTRIES = 10000
MEMORY_AUTO_CLEANUP = True
LEARNING_ENABLED = True

# Output Configuration
TTS_ENGINE = os.getenv("TTS_ENGINE", "edge-tts")  # "pyttsx3" or "edge-tts"
VOICE_RATE = 150  # Words per minute
VOICE_VOLUME = 0.8
ENABLE_VOICE_OUTPUT = True
ENABLE_TEXT_OUTPUT = True

# UI Configuration
UI_ENABLED = os.getenv("UI_ENABLED", "false").lower() == "true"
UI_ORB_SIZE = 50
UI_ORB_POSITION = (100, 100)  # Initial position (x, y)
UI_OPACITY = 0.8

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = BASE_DIR / "jarvis.log"

# Performance Configuration
MAX_PLAN_LENGTH = 50  # Maximum number of actions in a plan
MAX_THINKING_TIME = 30  # Maximum seconds for thinking phase
ENABLE_PARALLEL_ACTIONS = False  # Whether to execute actions in parallel

# Error Handling
MAX_RETRIES = 3
RETRY_DELAY = 1.0
GRACEFUL_DEGRADATION = True  # Continue with reduced functionality on errors

