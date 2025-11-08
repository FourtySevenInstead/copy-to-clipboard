"""Core clipboard functionality for copying file references to system clipboard."""

import os
import shutil
import subprocess
from pathlib import Path


class ClipboardError(Exception):
    """Base exception for clipboard-related errors."""


class Clipboard:
    """Utility class for copying file references to the system clipboard.

    This class provides static methods for copying file references (not contents)
    to the system clipboard using the text/uri-list MIME type, which allows
    files to be pasted into file managers and GUIs using Ctrl+V.
    """

    MIME_TYPE = "text/uri-list"
    URI_SCHEME = "file://"

    @staticmethod
    def check_dependencies() -> None:
        """Verify that all required dependencies are available.

        Checks for:
        - xclip command-line utility
        - X11 display server (DISPLAY environment variable)

        Raises:
            ClipboardError: If xclip is not installed or X11 is not available.
        """
        # Check if xclip is installed
        if shutil.which("xclip") is None:
            msg = (
                "xclip not found. Install with:\n"
                "  Ubuntu/Debian: sudo apt install xclip\n"
                "  Fedora/RHEL: sudo dnf install xclip\n"
                "  Arch: sudo pacman -S xclip"
            )
            raise ClipboardError(msg)

        # Check if X11 display is available
        if not os.getenv("DISPLAY"):
            msg = (
                "X11 display not found. Check with: echo $DISPLAY\n"
                "This tool requires X11. Are you using a Wayland session?"
            )
            raise ClipboardError(msg)

    @staticmethod
    def resolve_files(file_args: list[str]) -> list[Path]:
        """Resolve file paths and handle glob patterns.

        Converts input file paths to absolute Path objects. Handles:
        - Relative paths (resolves relative to current working directory)
        - Home directory expansion (~)
        - Glob patterns (*.pdf, ~/Downloads/*.txt)

        Args:
            file_args: List of file paths (may include glob patterns)

        Returns:
            List of resolved Path objects

        Raises:
            ClipboardError: If file doesn't exist or is not a regular file
        """
        resolved_files: list[Path] = []

        for file_arg in file_args:
            # Expand home directory
            expanded_path = Path(file_arg).expanduser()

            # Check if it contains glob patterns
            if "*" in str(expanded_path) or "?" in str(expanded_path):
                # Handle glob patterns
                parent = expanded_path.parent
                pattern = expanded_path.name

                # Find matching files
                matches = list(parent.glob(pattern))

                if not matches:
                    msg = f"No files matching pattern: {file_arg}"
                    raise ClipboardError(msg)

                for match in matches:
                    if not match.is_file():
                        msg = f"Not a regular file: {match}"
                        raise ClipboardError(msg)
                    resolved_files.append(match.resolve())
            else:
                # Regular file path
                path = expanded_path.resolve()

                if not path.exists():
                    msg = f"File does not exist: {file_arg}"
                    raise ClipboardError(msg)

                if not path.is_file():
                    msg = f"Not a regular file (is a directory?): {file_arg}"
                    raise ClipboardError(msg)

                resolved_files.append(path)

        if not resolved_files:
            msg = "No files to copy"
            raise ClipboardError(msg)

        return resolved_files

    @staticmethod
    def format_uri_list(files: list[Path]) -> str:
        """Format file paths as text/uri-list MIME type.

        Converts absolute file paths to file:// URIs in text/uri-list format,
        which is the standard format for file clipboard operations in file managers
        and desktop applications on Linux/X11.

        Args:
            files: List of Path objects

        Returns:
            String in text/uri-list format (URIs separated by newlines)
        """
        uris = [f"{Clipboard.URI_SCHEME}{file.as_posix()}" for file in files]
        return "\n".join(uris)

    @staticmethod
    def _execute_xclip(uri_list: str) -> None:
        """Execute xclip command to copy URI list to clipboard.

        Helper method that executes the actual xclip subprocess.
        Separated to satisfy TRY301 linting rule.

        Args:
            uri_list: Formatted text/uri-list string

        Raises:
            ClipboardError: If xclip command fails
        """
        process = subprocess.Popen(
            ["xclip", "-selection", "clipboard", "-t", Clipboard.MIME_TYPE, "-i"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        _, stderr = process.communicate(input=uri_list.encode("utf-8"))

        if process.returncode != 0:
            error_msg = stderr.decode("utf-8", errors="replace").strip()
            msg = f"xclip failed: {error_msg}"
            raise ClipboardError(msg)

    @staticmethod
    def copy_to_clipboard(uri_list: str) -> None:
        """Copy URI list to system clipboard using xclip.

        Uses xclip with text/uri-list MIME type to copy file references to
        the system clipboard. This allows the files to be pasted with Ctrl+V
        into file managers and GUIs.

        Args:
            uri_list: Formatted text/uri-list string

        Raises:
            ClipboardError: If xclip command fails
        """
        try:
            Clipboard._execute_xclip(uri_list)
        except FileNotFoundError as e:
            msg = f"xclip command failed: {e}"
            raise ClipboardError(msg) from e
        except ClipboardError:
            raise
        except Exception as e:
            msg = f"Unexpected error during clipboard copy: {e}"
            raise ClipboardError(msg) from e

    @staticmethod
    def copy_files(files: list[str], verbose: bool = False) -> None:
        """Main method to copy file references to clipboard.

        This is the primary public API method. It:
        1. Checks all dependencies
        2. Resolves file paths and handles globs
        3. Formats paths as file:// URIs
        4. Copies URIs to clipboard

        Args:
            files: List of file paths (supports glob patterns)
            verbose: If True, print details of what's being copied

        Raises:
            ClipboardError: If any step fails (missing files, dependencies, etc.)

        Example:
            >>> from copy_to_clipboard import Clipboard
            >>> Clipboard.copy_files(["/etc/hostname"])
            >>> Clipboard.copy_files(["*.pdf"], verbose=True)
        """
        # Check dependencies
        Clipboard.check_dependencies()

        # Resolve files
        resolved_files = Clipboard.resolve_files(files)

        if verbose:
            print(f"Copying {len(resolved_files)} file(s) to clipboard:")
            for file in resolved_files:
                print(f"  - {file}")

        # Format as URI list
        uri_list = Clipboard.format_uri_list(resolved_files)

        # Copy to clipboard
        Clipboard.copy_to_clipboard(uri_list)

        if verbose:
            print("✓ Files copied to clipboard (text/uri-list)")
