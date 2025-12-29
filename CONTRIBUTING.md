# Contributing to JARVIS-CORE

Thank you for your interest in contributing to JARVIS-CORE!

## Development Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Install development dependencies (if any): `pip install -r requirements-dev.txt`
4. Set up pre-commit hooks (if configured)

## Code Style

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Write docstrings for all classes and functions
- Keep functions focused and modular

## Adding New Features

1. **New Actions**: Add to `app/actions/` directory
2. **New Intent Types**: Extend `app/cognition/intent_extractor.py`
3. **New Perception Capabilities**: Add to `app/perception/`
4. **Memory Extensions**: Modify `app/memory/`

## Testing

- Write unit tests for new features
- Test on Windows 10/11
- Ensure graceful degradation when dependencies are missing

## Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request with a clear description

## Reporting Issues

Please include:
- Operating system and version
- Python version
- Error messages and logs
- Steps to reproduce

## Questions?

Open an issue for discussion!

