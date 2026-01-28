# Contributing to pyQuARC-lite

We welcome contributions to pyQuARC-lite! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

## Development Workflow

1. Create a new branch for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and add tests
3. Run the test suite:
   ```bash
   pytest
   ```

4. Run code formatting and linting:
   ```bash
   black src/ tests/
   isort src/ tests/
   flake8 src/ tests/
   mypy src/
   ```

5. Commit your changes with a descriptive message
6. Push to your fork and create a pull request

## Code Style

- Follow PEP 8 style guidelines
- Use Black for code formatting
- Use isort for import sorting
- Add type hints to all functions
- Write docstrings for all public functions and classes

## Testing

- Write tests for all new functionality
- Maintain or improve test coverage
- Use pytest for testing
- Place tests in the `tests/` directory

## Adding New Rules

To add a new validation rule:

1. Create a new rule class in `src/pyquarc_lite/rules/`
2. Inherit from `BaseRule`
3. Implement the `validate()` method
4. Register the rule in `registry.py`
5. Add tests for the new rule
6. Update documentation

Example:
```python
from .base import BaseRule
from ..models import Finding

class MyNewRule(BaseRule):
    def validate(self, metadata):
        findings = []
        if not self.enabled:
            return findings
        
        # Your validation logic here
        
        return findings
```

## Adding New Profiles

To add a new validation profile:

1. Create a JSON file in the `profiles/` directory
2. Follow the existing profile structure
3. Add tests for the new profile
4. Update documentation

## Documentation

- Update README.md for user-facing changes
- Add docstrings to all new functions and classes
- Update examples if needed

## Pull Request Guidelines

- Provide a clear description of the changes
- Reference any related issues
- Ensure all tests pass
- Update documentation as needed
- Keep pull requests focused and atomic

## Reporting Issues

When reporting issues:

- Use a clear, descriptive title
- Provide steps to reproduce the issue
- Include relevant metadata examples
- Specify your Python version and OS

## Code of Conduct

Please be respectful and constructive in all interactions. We aim to create a welcoming environment for all contributors.

## Questions?

If you have questions about contributing, please open an issue or start a discussion on GitHub.