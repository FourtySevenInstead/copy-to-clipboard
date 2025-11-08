# copy-to-clipboard

Copy files to the system clipboard for pasting in file managers and GUIs on Linux with X11.

**Critical:** This tool copies **FILE REFERENCES**, not file contents. When you run `copy-to-clipboard /path/to/file`, the file reference is copied to the clipboard, allowing you to paste the file into file managers, web browsers, and other applications using Ctrl+V.

## Features

- ✅ Copy file references to clipboard (not file contents)
- ✅ Paste files into file managers (Nautilus, Thunar, Caja) with Ctrl+V
- ✅ Paste files into web browser upload fields
- ✅ Support for multiple files
- ✅ Glob pattern support (`*.pdf`, `~/Downloads/*.txt`)
- ✅ Relative path expansion and resolution
- ✅ Comprehensive error handling
- ✅ Type-safe with mypy/pyright
- ✅ Fully tested with pytest

## Requirements

- Linux with X11 display server
- Python 3.11 or higher
- `xclip` system utility (can be installed via package manager)

### Installing xclip

```bash
# Ubuntu/Debian
sudo apt install xclip

# Fedora/RHEL
sudo dnf install xclip

# Arch
sudo pacman -S xclip

# macOS (via Homebrew)
brew install xclip
```

## Installation

### Via pipx (Recommended for CLI-only use)

```bash
pipx install copy-to-clipboard
```

### Via pip

```bash
pip install copy-to-clipboard
```

### Via Poetry

```bash
poetry add copy-to-clipboard
```

### From GitHub

```bash
pipx install git+https://github.com/yourusername/copy-to-clipboard.git
```

## Usage

### Command Line

```bash
# Show help
copy-to-clipboard --help

# Copy a single file reference
copy-to-clipboard /etc/hostname

# Copy multiple file references
copy-to-clipboard file1.txt file2.pdf /etc/hosts

# Copy with glob patterns
copy-to-clipboard *.py ~/Downloads/*.pdf

# Verbose mode (shows what's being copied)
copy-to-clipboard -v /path/to/file

# Show version
copy-to-clipboard --version
```

### In Python Code

```python
from copy_to_clipboard import Clipboard

# Copy a single file
Clipboard.copy_files(["/path/to/file"])

# Copy multiple files with verbose output
Clipboard.copy_files(["/path/to/file1", "/path/to/file2"], verbose=True)
```

## Example Workflows

### Copy files from terminal to file manager

```bash
# Terminal window 1: Copy file references
copy-to-clipboard ~/Downloads/document.pdf ~/Downloads/image.jpg

# Terminal window 2: Open file manager
nautilus ~/Downloads

# In file manager: Press Ctrl+V to paste the file references
# You can now move, copy, or open these files
```

### Use with file glob patterns

```bash
# Copy all Python files in current directory
copy-to-clipboard *.py

# Copy all PDFs from Downloads
copy-to-clipboard ~/Downloads/*.pdf

# Copy specific file types
copy-to-clipboard src/**/*.py docs/**/*.md
```

### Integration with LazyVim

Add to `~/.config/nvim/init.lua`:

```lua
-- Copy current file reference to clipboard
vim.keymap.set('n', '<leader>fcb', ':!copy-to-clipboard %<CR>', 
  { noremap = true, silent = true, desc = 'Copy file to clipboard' })

-- Copy all modified files
vim.keymap.set('n', '<leader>fca', ':!copy-to-clipboard $(git diff --name-only)<CR>', 
  { noremap = true, silent = true, desc = 'Copy all changed files' })
```

## How It Works

This tool leverages the standard `text/uri-list` MIME type, which is how file managers handle file clipboard operations on Linux/X11:

1. **File Resolution**: Converts input paths to absolute paths, expands globs and home directories
2. **URI Formatting**: Formats paths as `file:///absolute/path` URIs (text/uri-list MIME type)
3. **Clipboard Copy**: Uses the `xclip` system utility with `-t text/uri-list` flag
4. **Pasting**: Files become available for pasting (Ctrl+V) in file managers and GUIs

This is different from copying file contents (which would be text/plain MIME type) and enables proper file reference handling in desktop applications.

## Development

### Setup

```bash
# Clone repository
git clone https://github.com/yourusername/copy-to-clipboard.git
cd copy-to-clipboard

# Configure Poetry for in-project venv
poetry config virtualenvs.in-project true

# Create environment and install dependencies
poetry env use python3.11
poetry install

# Activate shell
poetry shell
```

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src/copy_to_clipboard

# Run specific test
poetry run pytest tests/test_clipboard.py::test_copy_single_file
```

### Code Quality

```bash
# Format code
poetry run black src tests

# Lint code
poetry run ruff check src tests

# Type check
poetry run mypy src
poetry run pyright src

# All checks
poetry run black src tests && poetry run ruff check src tests && poetry run mypy src
```

### Running the Tool in Development

```bash
# From project directory
poetry run copy-to-clipboard --help
poetry run copy-to-clipboard -v /etc/hostname

# Or after 'poetry shell'
copy-to-clipboard --help
```

## Project Structure

```
copy-to-clipboard/
├── src/copy_to_clipboard/
│   ├── __init__.py          # Package initialization
│   ├── clipboard.py         # Core Clipboard class
│   └── cli.py               # CLI entry point
├── tests/
│   ├── __init__.py
│   ├── test_clipboard.py    # Tests for Clipboard class
│   └── test_cli.py          # Tests for CLI
├── pyproject.toml           # Poetry configuration
├── README.md                # This file
├── LICENSE                  # MIT License
├── CONTRIBUTING.md          # Contribution guidelines
└── .gitignore               # Git ignore rules
```

## Troubleshooting

### Error: "xclip not found"

Solution: Install xclip via your package manager (see Requirements section)

```bash
sudo apt install xclip  # Ubuntu/Debian
```

### Error: "X11 display not found"

Solution: Check that you have a running X11 session

```bash
echo $DISPLAY
# Should output something like :0 or :1
```

### Files not pasting in file manager

Ensure:
1. xclip is installed and accessible
2. You're using an X11 desktop environment (not Wayland)
3. The file paths are valid and readable
4. The file manager supports file pasting (most modern ones do)

### Permission denied errors

Solution: Ensure you have read permissions on the files you're copying

```bash
# Check file permissions
ls -l /path/to/file

# Make readable if needed
chmod +r /path/to/file
```

## API Reference

### Clipboard Class

```python
from copy_to_clipboard import Clipboard

# Check if all dependencies are available
Clipboard.check_dependencies()  # Raises ClipboardError if missing

# Resolve file paths and handle globs
files = Clipboard.resolve_files(["/path/to/file", "*.pdf"])

# Format paths as file:// URIs
uri_list = Clipboard.format_uri_list(files)

# Copy URIs to clipboard
Clipboard.copy_to_clipboard(uri_list)

# Main method: resolve, format, and copy
Clipboard.copy_files(["/path/to/file1", "/path/to/file2"], verbose=False)
```

### Exceptions

```python
from copy_to_clipboard.clipboard import ClipboardError

try:
    Clipboard.copy_files(["/nonexistent/file"])
except ClipboardError as e:
    print(f"Error: {e}")
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License © 2025 - See [LICENSE](LICENSE) file for details

## Related Tools

- **xclip** - X11 clipboard copy/paste utility
- **xsel** - Another X11 selection tool
- **wl-copy/wl-paste** - Wayland clipboard utilities
