"""Command-line interface for the copy-to-clipboard tool."""

import argparse
import sys

from copy_to_clipboard.clipboard import Clipboard, ClipboardError

# Import version directly to avoid circular import
__version__ = "0.1.0"


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser.

    Returns:
        ArgumentParser configured with all CLI options
    """
    parser = argparse.ArgumentParser(
        prog="copy-to-clipboard",
        description=(
            "Copy file references to the system clipboard for pasting in "
            "file managers and GUIs (Ctrl+V). This copies FILE REFERENCES, "
            "not file contents."
        ),
        epilog=(
            "Examples:\n"
            "  copy-to-clipboard /etc/hostname\n"
            "  copy-to-clipboard file1.pdf file2.pdf\n"
            "  copy-to-clipboard *.py ~/Downloads/*.pdf\n"
            "  copy-to-clipboard -v /path/to/file\n"
            "\n"
            "Then paste in file managers or browsers with Ctrl+V"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "files",
        nargs="*",
        help=(
            "Files to copy to clipboard (supports glob patterns like *.pdf, "
            "~/Downloads/*.txt)"
        ),
        metavar="FILES",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show detailed output of what's being copied",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show version and exit",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for copy-to-clipboard.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # Check if files were provided
    if not args.files:
        parser.print_help()
        return 1

    try:
        Clipboard.copy_files(args.files, verbose=args.verbose)
    except ClipboardError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelled", file=sys.stderr)
        return 130  # Standard exit code for Ctrl+C
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
