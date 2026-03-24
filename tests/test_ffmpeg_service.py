import os
import shutil
import pytest
from unittest.mock import patch, MagicMock

from app.services.ffmpeg_service import FFmpegService, FFmpegNotFoundError, SUPPORTED_EXTENSIONS


class TestFFmpegServicePaths:
    def test_build_audio_output_path(self, tmp_path):
        result = FFmpegService.build_audio_output_path("/some/dir/clip.mp4", str(tmp_path))
        assert result == str(tmp_path / "clip_audio.mp3")

    def test_build_video_output_path(self, tmp_path):
        result = FFmpegService.build_video_output_path("/some/dir/my video.mkv", str(tmp_path))
        assert result == str(tmp_path / "my video_video.mp4")

    def test_build_audio_preserves_stem(self, tmp_path):
        result = FFmpegService.build_audio_output_path("/a/b/c/test_file.avi", str(tmp_path))
        assert os.path.basename(result) == "test_file_audio.mp3"

    def test_build_video_preserves_stem(self, tmp_path):
        result = FFmpegService.build_video_output_path("/a/test.mov", str(tmp_path))
        assert os.path.basename(result) == "test_video.mp4"


class TestFFmpegServiceNotFound:
    def test_raises_when_ffmpeg_missing(self):
        with patch("shutil.which", return_value=None), \
             patch("os.path.isfile", return_value=False):
            with pytest.raises(FFmpegNotFoundError):
                FFmpegService()


class TestFFmpegServiceExtract:
    """Tests using a mocked ffmpeg binary."""

    @pytest.fixture
    def svc(self):
        with patch.object(FFmpegService, "_find_ffmpeg", return_value="/fake/ffmpeg"):
            return FFmpegService()

    def test_extract_audio_missing_input(self, svc, tmp_path):
        ok, msg = svc.extract_audio("/no/such/file.mp4", str(tmp_path / "out.mp3"))
        assert ok is False
        assert "not found" in msg

    def test_extract_video_missing_input(self, svc, tmp_path):
        ok, msg = svc.extract_video("/no/such/file.mp4", str(tmp_path / "out.mp4"))
        assert ok is False
        assert "not found" in msg

    def test_extract_audio_success(self, svc, tmp_path):
        input_file = tmp_path / "clip.mp4"
        input_file.write_bytes(b"fake")
        output_file = tmp_path / "clip_audio.mp3"

        mock_proc = MagicMock()
        mock_proc.returncode = 0
        mock_proc.communicate.return_value = ("", "")

        with patch("subprocess.Popen", return_value=mock_proc):
            ok, msg = svc.extract_audio(str(input_file), str(output_file))
        assert ok is True
        assert msg == ""

    def test_extract_audio_failure(self, svc, tmp_path):
        input_file = tmp_path / "clip.mp4"
        input_file.write_bytes(b"fake")
        output_file = tmp_path / "clip_audio.mp3"

        mock_proc = MagicMock()
        mock_proc.returncode = 1
        mock_proc.communicate.return_value = ("", "No audio stream found")

        with patch("subprocess.Popen", return_value=mock_proc):
            ok, msg = svc.extract_audio(str(input_file), str(output_file))
        assert ok is False
        assert "No audio stream found" in msg

    def test_extract_video_success(self, svc, tmp_path):
        input_file = tmp_path / "clip.mp4"
        input_file.write_bytes(b"fake")
        output_file = tmp_path / "clip_video.mp4"

        mock_proc = MagicMock()
        mock_proc.returncode = 0
        mock_proc.communicate.return_value = ("", "")

        with patch("subprocess.Popen", return_value=mock_proc):
            ok, msg = svc.extract_video(str(input_file), str(output_file))
        assert ok is True
        assert msg == ""

    def test_extract_creates_output_dir(self, svc, tmp_path):
        input_file = tmp_path / "clip.mp4"
        input_file.write_bytes(b"fake")
        out_dir = tmp_path / "subdir" / "nested"
        output_file = out_dir / "clip_audio.mp3"

        mock_proc = MagicMock()
        mock_proc.returncode = 0
        mock_proc.communicate.return_value = ("", "")

        with patch("subprocess.Popen", return_value=mock_proc):
            ok, msg = svc.extract_audio(str(input_file), str(output_file))
        assert ok is True
        assert out_dir.is_dir()

    def test_cancel_event_stops_processing(self, svc, tmp_path):
        import threading
        input_file = tmp_path / "clip.mp4"
        input_file.write_bytes(b"fake")
        output_file = tmp_path / "clip_audio.mp3"

        cancel_event = threading.Event()
        cancel_event.set()  # pre-set

        mock_proc = MagicMock()
        mock_proc.returncode = 0

        with patch("subprocess.Popen", return_value=mock_proc):
            ok, msg = svc.extract_audio(str(input_file), str(output_file), cancel_event)
        assert ok is False
        assert "Cancelled" in msg
