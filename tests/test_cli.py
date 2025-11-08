"""Tests for the CLI module."""

from unittest import mock

import pytest

from copy_to_clipboard.cli import create_parser, main
from copy_to_clipboard.clipboard import ClipboardError


class TestCreateParser:
    """Tests for create_parser()."""

    def test_parser_creation(self) -> None:
        """Test that parser is created successfully."""
        parser = create_parser()
        assert parser is not None
        assert parser.prog == "copy-to-clipboard"

    def test_parser_files_argument(self) -> None:
        """Test parsing of files argument."""
        parser = create_parser()
        args = parser.parse_args(["/path/to/file"])
        assert args.files == ["/path/to/file"]

    def test_parser_multiple_files(self) -> None:
        """Test parsing of multiple files."""
        parser = create_parser()
        args = parser.parse_args(["file1.txt", "file2.pdf"])
        assert args.files == ["file1.txt", "file2.pdf"]

    def test_parser_verbose_flag(self) -> None:
        """Test parsing of verbose flag."""
        parser = create_parser()
        args = parser.parse_args(["-v", "file.txt"])
        assert args.verbose is True

    def test_parser_verbose_long_flag(self) -> None:
        """Test parsing of verbose long flag."""
        parser = create_parser()
        args = parser.parse_args(["--verbose", "file.txt"])
        assert args.verbose is True

    def test_parser_no_verbose(self) -> None:
        """Test that verbose defaults to False."""
        parser = create_parser()
        args = parser.parse_args(["file.txt"])
        assert args.verbose is False

    def test_parser_empty_files(self) -> None:
        """Test parsing with no files."""
        parser = create_parser()
        args = parser.parse_args([])
        assert args.files == []


class TestMain:
    """Tests for main() CLI function."""

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_success(self, mock_copy: mock.MagicMock) -> None:
        """Test successful main execution."""
        result = main(["/etc/hostname"])
        assert result == 0
        mock_copy.assert_called_once()

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_verbose(self, mock_copy: mock.MagicMock) -> None:
        """Test main with verbose flag."""
        result = main(["-v", "/etc/hostname"])
        assert result == 0
        _, kwargs = mock_copy.call_args
        assert kwargs["verbose"] is True

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_multiple_files(self, mock_copy: mock.MagicMock) -> None:
        """Test main with multiple files."""
        result = main(["file1.txt", "file2.pdf"])
        assert result == 0
        args, _ = mock_copy.call_args
        assert args[0] == ["file1.txt", "file2.pdf"]

    def test_main_no_files(self, capsys: pytest.CaptureFixture) -> None:
        """Test main with no files shows help."""
        result = main([])
        assert result == 1
        captured = capsys.readouterr()
        assert "usage:" in captured.out or "help" in captured.out.lower()

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_clipboard_error(
        self, mock_copy: mock.MagicMock, capsys: pytest.CaptureFixture
    ) -> None:
        """Test main handles ClipboardError."""
        mock_copy.side_effect = ClipboardError("xclip not found")
        result = main(["/etc/hostname"])
        assert result == 1
        captured = capsys.readouterr()
        assert "Error" in captured.err

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_keyboard_interrupt(
        self, mock_copy: mock.MagicMock, capsys: pytest.CaptureFixture
    ) -> None:
        """Test main handles KeyboardInterrupt."""
        mock_copy.side_effect = KeyboardInterrupt()
        result = main(["/etc/hostname"])
        assert result == 130
        captured = capsys.readouterr()
        assert "Cancelled" in captured.err

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_unexpected_error(
        self, mock_copy: mock.MagicMock, capsys: pytest.CaptureFixture
    ) -> None:
        """Test main handles unexpected errors."""
        mock_copy.side_effect = RuntimeError("Unexpected error")
        result = main(["/etc/hostname"])
        assert result == 1
        captured = capsys.readouterr()
        assert "Unexpected error" in captured.err

    def test_main_version_flag(self, capsys: pytest.CaptureFixture) -> None:
        """Test --version flag."""
        with pytest.raises(SystemExit) as exc_info:
            main(["--version"])
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert "0.1.0" in captured.out

    def test_main_help_flag(self, capsys: pytest.CaptureFixture) -> None:
        """Test --help flag."""
        with pytest.raises(SystemExit) as exc_info:
            main(["--help"])
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert "copy-to-clipboard" in captured.out.lower()

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_glob_pattern(self, mock_copy: mock.MagicMock) -> None:
        """Test main with glob pattern."""
        result = main(["*.pdf"])
        assert result == 0
        args, _ = mock_copy.call_args
        assert args[0] == ["*.pdf"]

    @mock.patch("copy_to_clipboard.cli.Clipboard.copy_files")
    def test_main_default_argv_is_none(self, mock_copy: mock.MagicMock) -> None:
        """Test main with argv=None uses sys.argv."""
        # This would use real sys.argv, so we just test that it doesn't error
        # with argv=None when we provide real arguments
        with mock.patch("sys.argv", ["copy-to-clipboard", "/etc/hostname"]):
            result = main(None)
            assert result == 0
