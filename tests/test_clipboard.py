"""Tests for the clipboard module."""

import os
from pathlib import Path
from unittest import mock

import pytest

from copy_to_clipboard.clipboard import Clipboard, ClipboardError


class TestCheckDependencies:
    """Tests for Clipboard.check_dependencies()."""

    def test_dependencies_available(self) -> None:
        """Test that check passes when xclip and X11 are available."""
        # This test assumes xclip is installed and X11 is available
        # Should not raise
        try:
            Clipboard.check_dependencies()
        except ClipboardError:
            pytest.skip("xclip or X11 not available in test environment")

    def test_missing_xclip(self) -> None:
        """Test that check fails when xclip is not available."""
        with mock.patch("shutil.which", return_value=None), pytest.raises(
            ClipboardError, match="xclip not found"
        ):
            Clipboard.check_dependencies()

    def test_missing_display(self) -> None:
        """Test that check fails when X11 display is not available."""
        with mock.patch.dict(os.environ, clear=True), pytest.raises(
            ClipboardError, match="X11 display not found"
        ):
            Clipboard.check_dependencies()


class TestResolveFiles:
    """Tests for Clipboard.resolve_files()."""

    def test_resolve_single_file(self, tmp_path: Path) -> None:
        """Test resolving a single file path."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        resolved = Clipboard.resolve_files([str(test_file)])

        assert len(resolved) == 1
        assert resolved[0] == test_file.resolve()

    def test_resolve_multiple_files(self, tmp_path: Path) -> None:
        """Test resolving multiple file paths."""
        file1 = tmp_path / "file1.txt"
        file2 = tmp_path / "file2.txt"
        file1.write_text("content1")
        file2.write_text("content2")

        resolved = Clipboard.resolve_files([str(file1), str(file2)])

        assert len(resolved) == 2
        assert resolved[0] == file1.resolve()
        assert resolved[1] == file2.resolve()

    def test_expand_home_directory(self, tmp_path: Path) -> None:
        """Test expansion of home directory (~)."""
        # Create a temporary file in a directory
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        # Use a relative path and mock expanduser
        with mock.patch.object(Path, "expanduser", return_value=test_file):
            resolved = Clipboard.resolve_files(["~/test.txt"])
            assert len(resolved) == 1

    def test_glob_pattern_single_match(self, tmp_path: Path) -> None:
        """Test glob pattern with single matching file."""
        test_file = tmp_path / "test.pdf"
        test_file.write_text("content")

        # Change to temp directory and use relative glob
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            resolved = Clipboard.resolve_files(["*.pdf"])

            assert len(resolved) == 1
            assert resolved[0].name == "test.pdf"
        finally:
            os.chdir(original_cwd)

    def test_glob_pattern_multiple_matches(self, tmp_path: Path) -> None:
        """Test glob pattern with multiple matching files."""
        file1 = tmp_path / "test1.pdf"
        file2 = tmp_path / "test2.pdf"
        file1.write_text("content1")
        file2.write_text("content2")

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            resolved = Clipboard.resolve_files(["*.pdf"])

            assert len(resolved) == 2
            names = {f.name for f in resolved}
            assert names == {"test1.pdf", "test2.pdf"}
        finally:
            os.chdir(original_cwd)

    def test_glob_pattern_no_matches(self, tmp_path: Path) -> None:
        """Test glob pattern with no matching files."""
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            with pytest.raises(ClipboardError, match="No files matching pattern"):
                Clipboard.resolve_files(["*.pdf"])
        finally:
            os.chdir(original_cwd)

    def test_nonexistent_file(self) -> None:
        """Test that nonexistent file raises error."""
        with pytest.raises(ClipboardError, match="File does not exist"):
            Clipboard.resolve_files(["/nonexistent/path/file.txt"])

    def test_directory_not_file(self, tmp_path: Path) -> None:
        """Test that directory is rejected."""
        with pytest.raises(ClipboardError, match="Not a regular file"):
            Clipboard.resolve_files([str(tmp_path)])

    def test_empty_file_list(self) -> None:
        """Test that empty file list raises error."""
        with pytest.raises(ClipboardError, match="No files to copy"):
            Clipboard.resolve_files([])


class TestFormatUriList:
    """Tests for Clipboard.format_uri_list()."""

    def test_single_file_uri(self, tmp_path: Path) -> None:
        """Test formatting single file as URI."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        uri_list = Clipboard.format_uri_list([test_file])

        assert uri_list == f"file://{test_file.as_posix()}"

    def test_multiple_files_uri(self, tmp_path: Path) -> None:
        """Test formatting multiple files as URI list."""
        file1 = tmp_path / "file1.txt"
        file2 = tmp_path / "file2.txt"
        file1.write_text("content1")
        file2.write_text("content2")

        uri_list = Clipboard.format_uri_list([file1, file2])

        lines = uri_list.split("\n")
        assert len(lines) == 2
        assert lines[0] == f"file://{file1.as_posix()}"
        assert lines[1] == f"file://{file2.as_posix()}"

    def test_uri_format_absolute_path(self, tmp_path: Path) -> None:
        """Test that URIs use absolute paths."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        uri_list = Clipboard.format_uri_list([test_file])

        assert uri_list.startswith("file:///")
        assert not uri_list.startswith("file://~/")


class TestCopyToClipboard:
    """Tests for Clipboard.copy_to_clipboard()."""

    @mock.patch("subprocess.Popen")
    def test_copy_to_clipboard_success(self, mock_popen: mock.MagicMock) -> None:
        """Test successful clipboard copy."""
        mock_process = mock.MagicMock()
        mock_process.communicate.return_value = (b"", b"")
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        uri_list = "file:///test/file.txt"
        Clipboard.copy_to_clipboard(uri_list)

        mock_popen.assert_called_once()
        args, _ = mock_popen.call_args
        assert args[0][0] == "xclip"
        assert "-t" in args[0]
        assert "text/uri-list" in args[0]

    @mock.patch("subprocess.Popen")
    def test_copy_to_clipboard_xclip_failure(self, mock_popen: mock.MagicMock) -> None:
        """Test that xclip failure raises error."""
        mock_process = mock.MagicMock()
        mock_process.communicate.return_value = (b"", b"Error message")
        mock_process.returncode = 1
        mock_popen.return_value = mock_process

        with pytest.raises(ClipboardError, match="xclip failed"):
            Clipboard.copy_to_clipboard("file:///test/file.txt")

    @mock.patch("subprocess.Popen", side_effect=FileNotFoundError)
    def test_copy_to_clipboard_command_not_found(self, mock_popen: mock.MagicMock) -> None:
        """Test that missing xclip command raises error."""
        with pytest.raises(ClipboardError, match="xclip command failed"):
            Clipboard.copy_to_clipboard("file:///test/file.txt")


class TestCopyFiles:
    """Tests for Clipboard.copy_files()."""

    @mock.patch("copy_to_clipboard.clipboard.Clipboard.check_dependencies")
    @mock.patch("copy_to_clipboard.clipboard.Clipboard.copy_to_clipboard")
    def test_copy_files_success(
        self, mock_copy: mock.MagicMock, mock_check: mock.MagicMock, tmp_path: Path
    ) -> None:
        """Test successful copy_files call."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        Clipboard.copy_files([str(test_file)])

        mock_check.assert_called_once()
        mock_copy.assert_called_once()

    @mock.patch("copy_to_clipboard.clipboard.Clipboard.check_dependencies")
    def test_copy_files_missing_dependencies(
        self, mock_check: mock.MagicMock, tmp_path: Path
    ) -> None:
        """Test that missing dependencies are caught."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        mock_check.side_effect = ClipboardError("xclip not found")

        with pytest.raises(ClipboardError, match="xclip not found"):
            Clipboard.copy_files([str(test_file)])

    @mock.patch("copy_to_clipboard.clipboard.Clipboard.check_dependencies")
    @mock.patch("copy_to_clipboard.clipboard.Clipboard.copy_to_clipboard")
    def test_copy_files_verbose_mode(
        self,
        mock_copy: mock.MagicMock,
        mock_check: mock.MagicMock,
        tmp_path: Path,
        capsys: pytest.CaptureFixture,
    ) -> None:
        """Test verbose output mode."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        Clipboard.copy_files([str(test_file)], verbose=True)

        captured = capsys.readouterr()
        assert "Copying 1 file(s)" in captured.out
        assert str(test_file) in captured.out

    @mock.patch("copy_to_clipboard.clipboard.Clipboard.check_dependencies")
    @mock.patch("copy_to_clipboard.clipboard.Clipboard.copy_to_clipboard")
    def test_copy_files_glob_pattern(
        self,
        mock_copy: mock.MagicMock,
        mock_check: mock.MagicMock,
        tmp_path: Path,
    ) -> None:
        """Test copy_files with glob patterns."""
        file1 = tmp_path / "test1.pdf"
        file2 = tmp_path / "test2.pdf"
        file1.write_text("content1")
        file2.write_text("content2")

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            Clipboard.copy_files(["*.pdf"])

            mock_copy.assert_called_once()
        finally:
            os.chdir(original_cwd)

    @mock.patch("copy_to_clipboard.clipboard.Clipboard.check_dependencies")
    def test_copy_files_no_files_provided(self, mock_check: mock.MagicMock) -> None:
        """Test that no files raises error."""
        with pytest.raises(ClipboardError, match="No files to copy"):
            Clipboard.copy_files([])
