# Contributing to copy-to-clipboard

Thank you for considering contributing to `copy-to-clipboard`! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

Please be respectful and constructive in all interactions with other contributors and maintainers.

## How to Contribute

### Reporting Bugs

Before creating bug reports, check the issue list to ensure the bug hasn't already been reported.

When creating a bug report, include:
- A clear, descriptive title
- Step-by-step reproduction instructions
- Expected behavior vs. actual behavior
- Your environment (OS, Python version, xclip version)
- Error messages and stack traces

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When suggesting an enhancement:
- Use a clear, descriptive title
- Provide a detailed description of the enhancement
- Explain why this enhancement would be useful
- List any alternative solutions you've considered

### Pull Requests

1. **Fork the repository** and create a new branch from `main`
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** with clear, atomic commits
   ```bash
   git commit -m "Add feature: description of changes"
   ```

3. **Ensure code quality**:
   ```bash
   poetry run black src tests
   poetry run ruff check src tests
   poetry run mypy src
   poetry run pytest
   ```

4. **Update documentation** if your changes affect user-facing behavior

5. **Push to your fork** and create a Pull Request with:
   - Clear description of changes
   - Reference to related issue(s)
   - Description of testing performed

## Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/copy-to-clipboard.git
cd copy-to-clipboard

# Setup Poetry
poetry config virtualenvs.in-project true
poetry env use python3.11
poetry install

# Activate shell
poetry shell
```

## Code Style Guidelines

- **Formatting**: Use `black` with 100 character line length
- **Linting**: Use `ruff` with strict settings
- **Type Hints**: All functions must have type hints (strict mode)
- **Docstrings**: Use Google-style docstrings for all public functions/classes
- **Tests**: Aim for high coverage (80%+)

### Example Function

```python
def example_function(file_path: str, verbose: bool = False) -> list[str]:
    """Process a file and return results.
    
    Args:
        file_path: Path to the file to process.
        verbose: If True, print detailed output.
        
    Returns:
        List of processed results.
        
    Raises:
        FileNotFoundError: If file_path does not exist.
        ValueError: If file_path is invalid.
    """
    if not Path(file_path).exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    results: list[str] = []
    # Implementation here
    return results
```

## Testing

- Write tests for all new functionality
- Use `pytest` for testing framework
- Run tests before submitting PR: `poetry run pytest`
- Aim for >80% code coverage
- Test error cases and edge conditions

### Example Test

```python
import pytest
from copy_to_clipboard.clipboard import Clipboard, ClipboardError

def test_copy_single_file(tmp_path):
    """Test copying a single file reference."""
    test_file = tmp_path / "test.txt"
    test_file.write_text("content")
    
    # Should not raise
    Clipboard.copy_files([str(test_file)])

def test_copy_nonexistent_file():
    """Test that copying nonexistent file raises error."""
    with pytest.raises(ClipboardError):
        Clipboard.copy_files(["/nonexistent/file"])
```

## Commit Messages

Follow conventional commits format:
- `feat: add new feature`
- `fix: fix bug in module`
- `docs: update documentation`
- `style: format code`
- `test: add tests for feature`
- `chore: update dependencies`

Example:
```
feat: add glob pattern support

- Support for *.pdf patterns
- Support for ~/Downloads/* expansion
- Tests for glob resolution

Closes #42
```

## Documentation

- Update README.md for user-facing changes
- Update docstrings for API changes
- Add examples for new features
- Ensure docs are accurate and clear

## Release Process

Maintainers will:
1. Update version in `pyproject.toml`
2. Update CHANGELOG.md
3. Create GitHub release
4. Publish to PyPI with `poetry publish`

## Questions?

- Open an issue for questions
- Check existing issues/discussions first
- Be clear and provide context

## License

By contributing to `copy-to-clipboard`, you agree that your contributions will be licensed under its MIT License.

Thank you for contributing! 🎉
