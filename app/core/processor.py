import threading
from enum import Enum, auto
from pathlib import Path

from PySide6.QtCore import QObject, Signal, QThread

from app.services.ffmpeg_service import FFmpegService, FFmpegNotFoundError
from app.core.file_validator import FileValidator


class FileStatus(Enum):
    PENDING = auto()
    PROCESSING = auto()
    DONE = auto()
    ERROR = auto()
    CANCELLED = auto()


class FileItem:
    def __init__(self, path: str):
        self.path = path
        self.name = Path(path).name
        self.status = FileStatus.PENDING
        self.error_message = ""


class ProcessorWorker(QThread):
    """Worker thread that processes a list of FileItem objects."""

    progress = Signal(int, FileStatus, str)  # index, status, message
    finished = Signal()

    def __init__(self, items: list, output_dir: str, ffmpeg_service: FFmpegService):
        super().__init__()
        self._items = items
        self._output_dir = output_dir
        self._ffmpeg = ffmpeg_service
        self._cancel_event = threading.Event()

    def cancel(self):
        self._cancel_event.set()

    def run(self):
        for idx, item in enumerate(self._items):
            if self._cancel_event.is_set():
                self.progress.emit(idx, FileStatus.CANCELLED, "Cancelled")
                continue

            self.progress.emit(idx, FileStatus.PROCESSING, "")

            valid, error = FileValidator.validate(item.path)
            if not valid:
                self.progress.emit(idx, FileStatus.ERROR, error)
                continue

            audio_out = FFmpegService.build_audio_output_path(item.path, self._output_dir)
            video_out = FFmpegService.build_video_output_path(item.path, self._output_dir)

            ok, err = self._ffmpeg.extract_audio(item.path, audio_out, self._cancel_event)
            if self._cancel_event.is_set():
                self.progress.emit(idx, FileStatus.CANCELLED, "Cancelled")
                continue
            if not ok:
                self.progress.emit(idx, FileStatus.ERROR, f"Audio: {err}")
                continue

            ok, err = self._ffmpeg.extract_video(item.path, video_out, self._cancel_event)
            if self._cancel_event.is_set():
                self.progress.emit(idx, FileStatus.CANCELLED, "Cancelled")
                continue
            if not ok:
                self.progress.emit(idx, FileStatus.ERROR, f"Video: {err}")
                continue

            self.progress.emit(idx, FileStatus.DONE, "")

        self.finished.emit()


class Processor(QObject):
    """High-level controller for batch processing."""

    item_status_changed = Signal(int, FileStatus, str)
    processing_finished = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker: ProcessorWorker | None = None
        try:
            self._ffmpeg = FFmpegService()
        except FFmpegNotFoundError as exc:
            self._ffmpeg = None
            self._ffmpeg_error = str(exc)
        else:
            self._ffmpeg_error = ""

    @property
    def ffmpeg_available(self) -> bool:
        return self._ffmpeg is not None

    @property
    def ffmpeg_error(self) -> str:
        return self._ffmpeg_error

    def start(self, items: list, output_dir: str):
        if self._worker and self._worker.isRunning():
            return

        if not self._ffmpeg:
            return

        self._worker = ProcessorWorker(items, output_dir, self._ffmpeg)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def cancel(self):
        if self._worker:
            self._worker.cancel()

    def _on_progress(self, idx: int, status: FileStatus, message: str):
        self.item_status_changed.emit(idx, status, message)

    def _on_finished(self):
        self.processing_finished.emit()
