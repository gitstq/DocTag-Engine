# Contributing to DocTag-Engine

Thank you for your interest in contributing to DocTag-Engine! 🎉

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/DocTag-Engine/issues)
2. If not, create a new issue with:
   - A clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version)

### Submitting Changes

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Write/update tests for your changes
5. Run tests: `python -m pytest tests/`
6. Commit with conventional commit messages:
   - `feat:` New features
   - `fix:` Bug fixes
   - `docs:` Documentation changes
   - `refactor:` Code refactoring
   - `test:` Test additions/changes
   - `chore:` Build/tooling changes
7. Push to your fork: `git push origin feature/your-feature-name`
8. Create a Pull Request

### Code Style

- Follow PEP 8 guidelines
- Add docstrings to new functions and classes
- Keep functions focused and small
- Add comments for complex logic

### Adding New Classification Rules

You can contribute new classification rules by:

1. Editing `rules/default.yaml`
2. Or creating a new rule file and documenting it in your PR

### Feature Requests

Feel free to open an issue with the `[Feature Request]` label to suggest new functionality.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
