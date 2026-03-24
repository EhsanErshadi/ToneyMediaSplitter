import os
import subprocess
import shutil
from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv",
    ".webm", ".m4v", ".mpeg", ".mpg", ".ts", ".3gp",
}


class FFmpegNotFoundError(Exception):
    pass


class FFmpegService:
    def __init__(self, ffmpeg_path: str = None):
        self._ffmpeg_path = ffmpeg_path or self._find_ffmpeg()

    @staticmethod
    def _find_ffmpeg() -> str:
        path = shutil.which("ffmpeg")
        if path:
            return path
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", "..", "ffmpeg", "ffmpeg"),
            os.path.join(os.path.dirname(__file__), "..", "..", "ffmpeg", "ffmpeg.exe"),
        ]
        for candidate in candidates:
            if os.path.isfile(candidate):
                return os.path.abspath(candidate)
        raise FFmpegNotFoundError(
            "FFmpeg not found. Please install FFmpeg and ensure it is on your PATH, "
            "or place it in the /ffmpeg directory."
        )

    @property
    def ffmpeg_path(self) -> str:
        return self._ffmpeg_path

    def is_available(self) -> bool:
        try:
            result = subprocess.run(
                [self._ffmpeg_path, "-version"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            return False

    def extract_audio(
        self,
        input_path: str,
        output_path: str,
        cancel_event=None,
    ) -> tuple[bool, str]:
        """Extract audio from input_path to output_path as MP3.

        Returns (success, error_message).
        """
        if not os.path.isfile(input_path):
            return False, f"Input file not found: {input_path}"

        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.isdir(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except OSError as exc:
                return False, f"Cannot create output directory: {exc}"

        cmd = [
            self._ffmpeg_path,
            "-i", input_path,
            "-q:a", "0",
            "-map", "a",
            "-y",
            output_path,
        ]
        return self._run(cmd, cancel_event)

    def extract_video(
        self,
        input_path: str,
        output_path: str,
        cancel_event=None,
    ) -> tuple[bool, str]:
        """Extract video stream without audio from input_path to output_path.

        Returns (success, error_message).
        """
        if not os.path.isfile(input_path):
            return False, f"Input file not found: {input_path}"

        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.isdir(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except OSError as exc:
                return False, f"Cannot create output directory: {exc}"

        cmd = [
            self._ffmpeg_path,
            "-i", input_path,
            "-c", "copy",
            "-an",
            "-y",
            output_path,
        ]
        return self._run(cmd, cancel_event)

    def _run(self, cmd: list, cancel_event=None) -> tuple[bool, str]:
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    proc.kill()
                    proc.wait()
                    return False, "Cancelled by user"
                try:
                    stdout, stderr = proc.communicate(timeout=1)
                    break
                except subprocess.TimeoutExpired:
                    continue

            if proc.returncode == 0:
                return True, ""
            return False, stderr.strip() or "FFmpeg failed with no error message"
        except FileNotFoundError:
            return False, f"FFmpeg executable not found at: {cmd[0]}"
        except OSError as exc:
            return False, f"OS error while running FFmpeg: {exc}"

    @staticmethod
    def build_audio_output_path(input_path: str, output_dir: str) -> str:
        stem = Path(input_path).stem
        return str(Path(output_dir) / f"{stem}_audio.mp3")

    @staticmethod
    def build_video_output_path(input_path: str, output_dir: str) -> str:
        stem = Path(input_path).stem
        return str(Path(output_dir) / f"{stem}_video.mp4")
