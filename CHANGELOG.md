# Changelog

All notable changes to JARVIS-CORE will be documented in this file.

## [0.1.0] - 2024-12-XX

### Added
- Complete modular architecture with 7 layers
- Voice input with Whisper (openai-whisper and faster-whisper support)
- Text input fallback
- Screen reading with Windows UI Automation
- OCR support (Windows OCR and Tesseract)
- Context analysis for active windows and applications
- Code parsing and error detection
- Intent extraction using Ollama LLM
- Task planning and decomposition
- Decision engine for action confirmation
- Keyboard and mouse automation (pyautogui)
- Application control (open/close/switch)
- File operations (read/write/search/delete)
- Code execution and validation
- Browser automation
- Local JSON-based memory system
- Preference management
- Learning engine for pattern recognition
- Voice output (TTS with pyttsx3 and edge-tts)
- Text output formatting
- Optional floating orb UI widget
- State management system
- Orchestrator for module coordination
- Comprehensive configuration system
- Logging system
- Error handling and graceful degradation

### Features
- Local-only processing (no cloud APIs)
- Wake word detection ("jarvis")
- Autonomous task execution
- Memory persistence
- Context-aware decision making
- Modular and extensible architecture

### Documentation
- README.md with architecture overview
- QUICKSTART.md with setup instructions
- CONTRIBUTING.md for developers
- Code documentation and docstrings

### Configuration
- Environment variable support (.env file)
- Configurable Ollama model and endpoint
- Whisper model size selection
- UI preferences
- Action confirmation thresholds

