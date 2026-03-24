import os

from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent

from app.core.file_validator import FileValidator


class DropZone(QWidget):
    """A drag-and-drop target that accepts video files and folders."""

    files_dropped = Signal(list)  # list of validated file paths

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self._setup_ui()
        self._set_idle_style()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._icon_label = QLabel("📂", self)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = self._icon_label.font()
        font.setPointSize(36)
        self._icon_label.setFont(font)

        self._text_label = QLabel(
            "Drag & Drop video files or folders here\nor click to select files",
            self,
        )
        self._text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._text_label.setWordWrap(True)

        layout.addWidget(self._icon_label)
        layout.addWidget(self._text_label)
        self.setMinimumHeight(140)

    def _set_idle_style(self):
        self.setStyleSheet(
            """
            DropZone {
                border: 2px dashed #555;
                border-radius: 10px;
                background-color: #2b2b2b;
            }
            QLabel {
                color: #aaa;
                font-size: 13px;
                border: none;
                background: transparent;
            }
            """
        )

    def _set_hover_style(self):
        self.setStyleSheet(
            """
            DropZone {
                border: 2px dashed #4caf50;
                border-radius: 10px;
                background-color: #1e3a1e;
            }
            QLabel {
                color: #4caf50;
                font-size: 13px;
                border: none;
                background: transparent;
            }
            """
        )

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._set_hover_style()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self._set_idle_style()

    def dropEvent(self, event: QDropEvent):
        self._set_idle_style()
        paths = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if os.path.isdir(path):
                paths.extend(FileValidator.collect_from_folder(path))
            elif FileValidator.is_supported(path):
                paths.append(path)
        if paths:
            self.files_dropped.emit(paths)
        event.acceptProposedAction()
