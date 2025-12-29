# JARVIS-CORE Quick Start Guide

## Prerequisites

1. **Python 3.8+** installed
2. **Ollama** installed and running
   - Download from: https://ollama.ai
   - Pull a model: `ollama pull llama3.2` (or mistral, phi-3)
3. **Windows 10/11** (required for Windows-specific features)

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Ollama** (optional - uses defaults):
   - Default: `http://localhost:11434`
   - Model: `llama3.2`
   - Create `.env` file to override:
     ```
     OLLAMA_BASE_URL=http://localhost:11434
     OLLAMA_MODEL=llama3.2
     WHISPER_MODEL_SIZE=base
     WAKE_WORD=jarvis
     UI_ENABLED=false
     ```

3. **Install Whisper** (for voice input):
   - Uses `openai-whisper` by default
   - Or install `faster-whisper` for better performance
   - First run will download the model automatically

## Running JARVIS-CORE

```bash
python main.py
```

## Usage

### Voice Input
- Say "jarvis" followed by your command
- Example: "jarvis, open notepad"
- Works with continuous listening

### Text Input
- Commands can be processed programmatically via the input layer
- Interactive mode available (can be extended)

### Example Commands
- "open notepad"
- "type hello world"
- "read the screen"
- "fix the error" (when in a code editor)
- "close chrome"
- "search the web for python tutorials"

## Configuration

Edit `config/settings.py` or use `.env` file for:
- Ollama model and endpoint
- Whisper model size
- Wake word
- UI preferences
- Action confirmation levels

## Architecture Overview

- **Input Layer**: Voice (Whisper) + Text
- **Perception Layer**: Screen reading + OCR
- **Cognition Layer**: Intent extraction (Ollama) + Planning
- **Action Layer**: Keyboard, mouse, apps, files, code execution
- **Memory Layer**: JSON persistence + learning
- **Output Layer**: TTS + Text responses
- **UI Layer**: Optional floating orb widget

## Troubleshooting

1. **Ollama connection errors:**
   - Ensure Ollama is running: `ollama serve`
   - Check `OLLAMA_BASE_URL` in settings

2. **Voice input not working:**
   - Check microphone permissions
   - Install `pyaudio`: `pip install pyaudio`
   - On Windows, may need to install Visual C++ Redistributable

3. **OCR not working:**
   - Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
   - Or use Windows OCR (default on Windows)

4. **Action execution issues:**
   - Check Windows permissions
   - Some actions may require admin rights

## Development

The system is modular - each layer can be extended independently:
- Add new action types in `app/actions/`
- Extend intent extraction in `app/cognition/intent_extractor.py`
- Add new perception capabilities in `app/perception/`
- Customize memory in `app/memory/`

## Next Steps

1. Test with simple commands
2. Train on your usage patterns
3. Extend with custom actions
4. Integrate with your workflow

