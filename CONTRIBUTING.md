# Contributing to Splunk SOAR REST API Client

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Getting Started

1. **Fork the repository** and clone your fork
2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -e .
   pip install -r requirements.txt
   ```
4. **Configure your environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your SOAR instance details
   ```

## Development Guidelines

### Code Style
- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Write docstrings for all public functions and classes
- Keep functions focused and modular

### Testing
- Write tests for new features
- Ensure all tests pass before submitting PR:
  ```bash
  pytest tests/
  ```
- Aim for high code coverage

### Commit Messages
- Use clear, descriptive commit messages
- Format: `[type]: brief description`
- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
- Example: `feat: add support for custom list endpoints`

## Pull Request Process

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**:
   - Write clean, well-documented code
   - Add tests for new functionality
   - Update documentation as needed

3. **Test thoroughly**:
   ```bash
   pytest tests/
   python -m black .
   python -m flake8 src/
   ```

4. **Submit PR**:
   - Provide clear description of changes
   - Reference any related issues
   - Ensure CI checks pass

## Adding New Endpoints

When adding support for new SOAR API endpoints:

1. Create endpoint class in `src/splunk_soar/endpoints/`
2. Follow existing patterns (see `containers.py` as example)
3. Add endpoint to `SoarClient` in `client.py`
4. Write tests in `tests/`
5. Update README with new functionality
6. Add example script in `examples/`

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other contributors

## Questions?

Feel free to open an issue for:
- Bug reports
- Feature requests
- Questions about usage
- General discussions

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (see LICENSE file).
