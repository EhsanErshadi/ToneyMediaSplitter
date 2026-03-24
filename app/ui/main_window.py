import os
import sys

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QMessageBox,
    QStatusBar,
    QSizePolicy,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl

from app.ui.drop_zone import DropZone
from app.ui.file_list import FileListWidget
from app.core.processor import Processor, FileStatus
from app.core.file_validator import FileValidator
from app.services.ffmpeg_service import FFmpegNotFoundError, SUPPORTED_EXTENSIONS


DONATION_URL = "https://www.buymeacoffee.com/"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tony Media Splitter")
        self.setMinimumSize(760, 600)
        self._processor = Processor(self)
        self._processor.item_status_changed.connect(self._on_item_status_changed)
        self._processor.processing_finished.connect(self._on_processing_finished)
        self._is_processing = False
        self._setup_ui()
        self._check_ffmpeg()
        self._apply_dark_theme()

    def _setup_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 12, 16, 8)
        root.setSpacing(10)

        # Header
        header = QLabel("🎬 Tony Media Splitter", self)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_font = header.font()
        header_font.setPointSize(20)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setStyleSheet("color: #ffffff;")
        root.addWidget(header)

        subtitle = QLabel(
            "Extract audio (MP3) and video (no audio) from your media files",
            self,
        )
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #888; font-size: 12px;")
        root.addWidget(subtitle)

        # Drop zone
        self._drop_zone = DropZone(self)
        self._drop_zone.files_dropped.connect(self._on_files_dropped)
        root.addWidget(self._drop_zone)

        # Toolbar: add files / add folder
        toolbar = QHBoxLayout()
        add_files_btn = QPushButton("➕ Add Files", self)
        add_files_btn.clicked.connect(self._browse_files)
        add_files_btn.setFixedHeight(30)

        add_folder_btn = QPushButton("📁 Add Folder", self)
        add_folder_btn.clicked.connect(self._browse_folder)
        add_folder_btn.setFixedHeight(30)

        for btn in (add_files_btn, add_folder_btn):
            btn.setStyleSheet(
                "QPushButton { background-color: #3a3a3a; color: #ccc; border-radius: 4px; padding: 4px 12px; }"
                "QPushButton:hover { background-color: #4a4a4a; }"
            )
            toolbar.addWidget(btn)
        toolbar.addStretch()
        root.addLayout(toolbar)

        # File list
        self._file_list = FileListWidget(self)
        self._file_list.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        root.addWidget(self._file_list, stretch=1)

        # Output folder row
        out_row = QHBoxLayout()
        out_label = QLabel("Output folder:", self)
        out_label.setStyleSheet("color: #ccc;")
        out_label.setFixedWidth(100)

        self._output_edit = QLineEdit(self)
        self._output_edit.setPlaceholderText("Select output folder…")
        self._output_edit.setReadOnly(True)
        self._output_edit.setStyleSheet(
            "QLineEdit { background-color: #2b2b2b; color: #ccc; border: 1px solid #444; "
            "border-radius: 4px; padding: 4px; }"
        )

        browse_out_btn = QPushButton("Browse", self)
        browse_out_btn.setFixedWidth(70)
        browse_out_btn.setFixedHeight(28)
        browse_out_btn.clicked.connect(self._browse_output)
        browse_out_btn.setStyleSheet(
            "QPushButton { background-color: #3a3a3a; color: #ccc; border-radius: 4px; padding: 2px 8px; }"
            "QPushButton:hover { background-color: #4a4a4a; }"
        )

        out_row.addWidget(out_label)
        out_row.addWidget(self._output_edit)
        out_row.addWidget(browse_out_btn)
        root.addLayout(out_row)

        # Action buttons
        action_row = QHBoxLayout()
        self._split_btn = QPushButton("✂️  Split", self)
        self._split_btn.setFixedHeight(40)
        self._split_btn.setStyleSheet(
            "QPushButton { background-color: #1976d2; color: white; border-radius: 6px; "
            "font-size: 15px; font-weight: bold; }"
            "QPushButton:hover { background-color: #1565c0; }"
            "QPushButton:disabled { background-color: #444; color: #777; }"
        )
        self._split_btn.clicked.connect(self._start_processing)

        self._cancel_btn = QPushButton("⛔ Cancel", self)
        self._cancel_btn.setFixedHeight(40)
        self._cancel_btn.setFixedWidth(120)
        self._cancel_btn.setEnabled(False)
        self._cancel_btn.setStyleSheet(
            "QPushButton { background-color: #b71c1c; color: white; border-radius: 6px; font-size: 14px; }"
            "QPushButton:hover { background-color: #c62828; }"
            "QPushButton:disabled { background-color: #444; color: #777; }"
        )
        self._cancel_btn.clicked.connect(self._cancel_processing)

        open_out_btn = QPushButton("📂 Open Output", self)
        open_out_btn.setFixedHeight(40)
        open_out_btn.setFixedWidth(130)
        open_out_btn.setStyleSheet(
            "QPushButton { background-color: #2e7d32; color: white; border-radius: 6px; font-size: 14px; }"
            "QPushButton:hover { background-color: #388e3c; }"
        )
        open_out_btn.clicked.connect(self._open_output_folder)

        action_row.addWidget(self._split_btn, stretch=1)
        action_row.addWidget(self._cancel_btn)
        action_row.addWidget(open_out_btn)
        root.addLayout(action_row)

        # Footer
        footer = QHBoxLayout()
        donate_btn = QPushButton("☕ Buy Me a Coffee", self)
        donate_btn.setFlat(True)
        donate_btn.setStyleSheet(
            "QPushButton { color: #ffcc02; font-size: 11px; border: none; }"
            "QPushButton:hover { color: #ffd740; text-decoration: underline; }"
        )
        donate_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(DONATION_URL)))

        version_label = QLabel("v1.0.0  |  MIT License", self)
        version_label.setStyleSheet("color: #555; font-size: 10px;")

        footer.addWidget(donate_btn)
        footer.addStretch()
        footer.addWidget(version_label)
        root.addLayout(footer)

        # Status bar
        self._status_bar = QStatusBar(self)
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("Ready")

    def _apply_dark_theme(self):
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background-color: #1a1a1a;
            }
            QStatusBar {
                background-color: #111;
                color: #888;
                font-size: 11px;
            }
            """
        )

    def _check_ffmpeg(self):
        if not self._processor.ffmpeg_available:
            self._split_btn.setEnabled(False)
            self._split_btn.setToolTip(self._processor.ffmpeg_error)
            self._status_bar.showMessage(
                "⚠️  FFmpeg not found — please install FFmpeg to use this app"
            )

    def _on_files_dropped(self, paths: list[str]):
        self._file_list.add_files(paths)
        self._status_bar.showMessage(f"{self._file_list.count} file(s) in queue")

    def _browse_files(self):
        exts = " ".join(f"*{e}" for e in sorted(SUPPORTED_EXTENSIONS))
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Video Files",
            "",
            f"Video Files ({exts});;All Files (*)",
        )
        if paths:
            self._file_list.add_files(paths)
            self._status_bar.showMessage(f"{self._file_list.count} file(s) in queue")

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            paths = FileValidator.collect_from_folder(folder)
            if paths:
                self._file_list.add_files(paths)
                self._status_bar.showMessage(f"{self._file_list.count} file(s) in queue")
            else:
                QMessageBox.information(
                    self,
                    "No supported files",
                    "The selected folder contains no supported video files.",
                )

    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self._output_edit.setText(folder)

    def _start_processing(self):
        if not self._file_list.count:
            QMessageBox.warning(self, "No files", "Please add files before splitting.")
            return

        output_dir = self._output_edit.text().strip()
        if not output_dir:
            QMessageBox.warning(
                self, "No output folder", "Please select an output folder."
            )
            return

        if not os.path.isdir(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except OSError as exc:
                QMessageBox.critical(
                    self, "Output Error", f"Cannot create output folder:\n{exc}"
                )
                return

        self._file_list.reset_statuses()
        self._is_processing = True
        self._split_btn.setEnabled(False)
        self._cancel_btn.setEnabled(True)
        self._status_bar.showMessage("Processing…")
        self._processor.start(self._file_list.items, output_dir)

    def _cancel_processing(self):
        self._processor.cancel()
        self._status_bar.showMessage("Cancelling…")
        self._cancel_btn.setEnabled(False)

    def _on_item_status_changed(self, idx: int, status: FileStatus, message: str):
        self._file_list.update_item_status(idx, status, message)

    def _on_processing_finished(self):
        self._is_processing = False
        self._split_btn.setEnabled(self._processor.ffmpeg_available)
        self._cancel_btn.setEnabled(False)
        self._status_bar.showMessage("Done! All files processed.")

    def _open_output_folder(self):
        folder = self._output_edit.text().strip()
        if not folder:
            QMessageBox.information(
                self, "No output folder", "Please select an output folder first."
            )
            return
        if not os.path.isdir(folder):
            QMessageBox.warning(
                self, "Folder not found", f"The folder does not exist:\n{folder}"
            )
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
