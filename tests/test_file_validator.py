import os
import tempfile
import pytest

from app.core.file_validator import FileValidator
from app.services.ffmpeg_service import SUPPORTED_EXTENSIONS


class TestFileValidator:
    def test_is_supported_mp4(self):
        assert FileValidator.is_supported("video.mp4") is True

    def test_is_supported_mkv(self):
        assert FileValidator.is_supported("clip.MKV") is True

    def test_is_not_supported_txt(self):
        assert FileValidator.is_supported("document.txt") is False

    def test_is_not_supported_mp3(self):
        assert FileValidator.is_supported("audio.mp3") is False

    def test_is_supported_all_extensions(self):
        for ext in SUPPORTED_EXTENSIONS:
            assert FileValidator.is_supported(f"file{ext}") is True

    def test_exists_false_for_missing_file(self):
        assert FileValidator.exists("/nonexistent/path/video.mp4") is False

    def test_exists_true_for_real_file(self, tmp_path):
        f = tmp_path / "test.mp4"
        f.write_bytes(b"")
        assert FileValidator.exists(str(f)) is True

    def test_validate_missing_file(self):
        valid, msg = FileValidator.validate("/no/such/file.mp4")
        assert valid is False
        assert "does not exist" in msg

    def test_validate_unsupported_format(self, tmp_path):
        f = tmp_path / "file.txt"
        f.write_bytes(b"data")
        valid, msg = FileValidator.validate(str(f))
        assert valid is False
        assert "Unsupported" in msg

    def test_validate_ok(self, tmp_path):
        f = tmp_path / "clip.mp4"
        f.write_bytes(b"data")
        valid, msg = FileValidator.validate(str(f))
        assert valid is True
        assert msg == ""

    def test_collect_from_folder_empty(self, tmp_path):
        files = FileValidator.collect_from_folder(str(tmp_path))
        assert files == []

    def test_collect_from_folder_returns_supported(self, tmp_path):
        (tmp_path / "a.mp4").write_bytes(b"")
        (tmp_path / "b.mkv").write_bytes(b"")
        (tmp_path / "c.txt").write_bytes(b"")
        files = FileValidator.collect_from_folder(str(tmp_path))
        names = [os.path.basename(f) for f in files]
        assert "a.mp4" in names
        assert "b.mkv" in names
        assert "c.txt" not in names

    def test_collect_from_folder_nonexistent(self):
        files = FileValidator.collect_from_folder("/nonexistent/dir")
        assert files == []
