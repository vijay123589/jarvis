# JARVIS-CORE

A modular AI assistant system with voice recognition, screen perception, and autonomous action execution. Built for Windows with local-only processing.

## Features

- **Voice Input**: Local Whisper-based voice recognition with wake word detection
- **Screen Perception**: Windows UI Automation and OCR for screen reading
- **Intent Understanding**: Ollama-based local LLM for natural language understanding
- **Autonomous Planning**: Task decomposition and action sequencing
- **System Automation**: Keyboard, mouse, and application control
- **Memory System**: Local JSON-based persistence and learning
- **Optional UI**: Floating orb widget for visual feedback

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    JARVIS-CORE System                        │
├─────────────────────────────────────────────────────────────┤
│  Input Layer          │ Voice (Whisper) + Text fallback     │
│  Perception Layer      │ Screen reading (Windows APIs)      │
│  Cognition Layer       │ Intent extraction (Ollama)          │
│  Planning Layer        │ Task decomposition & sequencing     │
│  Action Layer          │ System automation (pyautogui, etc) │
│  Memory Layer          │ Local JSON persistence              │
│  Interface Layer       │ Optional UI orb + Voice output     │
└─────────────────────────────────────────────────────────────┘
```

## Prerequisites

- Python 3.8+
- Windows 10/11
- Ollama installed and running (with a model like llama3.2, mistral, or phi-3)
- Microphone access

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd jarvise
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Ollama and download a model:
```bash
# Visit https://ollama.ai and install Ollama
# Then pull a model:
ollama pull llama3.2
# or
ollama pull mistral
```

4. Configure settings (optional):
Create a `.env` file in the root directory:
```
OLLAMA_MODEL=llama3.2
WHISPER_MODEL_SIZE=base
WAKE_WORD=jarvis
UI_ENABLED=false
```

## Usage

Run JARVIS-CORE:
```bash
python main.py
```

The system will start in IDLE state. Voice and text input are available. See `QUICKSTART.md` for detailed usage instructions.

## Project Structure

```
jarvis-core/
├── app/
│   ├── core/           # Orchestrator and state management
│   ├── input/          # Voice and text input
│   ├── perception/     # Screen reading and context
│   ├── cognition/      # Intent extraction and planning
│   ├── actions/        # System automation
│   ├── memory/         # Memory and learning
│   ├── output/         # Voice and text output
│   └── ui/             # Optional UI widget
├── config/             # Configuration and models
├── data/               # Memory and preferences storage
└── main.py             # Entry point
```

## Implementation Status

- [x] Phase 1: Core Infrastructure
- [x] Phase 2: Input Layer (Voice + Text)
- [x] Phase 3: Perception Layer (Screen Reading)
- [x] Phase 4: Cognition Layer (Intent + Planning)
- [x] Phase 5: Action Layer (Automation)
- [x] Phase 6: Memory & Learning
- [x] Phase 7: Output Layer (TTS + Text)
- [x] Phase 8: Optional UI (Floating Orb)
- [ ] Phase 9: Integration & Testing (Ready for testing)

## Configuration

See `config/settings.py` for all configuration options. Key settings can be overridden via environment variables in `.env`.

## License

[Your License Here]

## Contributing

[Contributing Guidelines]

