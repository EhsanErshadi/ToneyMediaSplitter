from PySide6.QtWidgets import (
    QWidget,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QVBoxLayout,
    QPushButton,
    QHBoxLayout,
    QAbstractItemView,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from app.core.processor import FileItem, FileStatus

_STATUS_COLOR = {
    FileStatus.PENDING: "#aaaaaa",
    FileStatus.PROCESSING: "#ffc107",
    FileStatus.DONE: "#4caf50",
    FileStatus.ERROR: "#f44336",
    FileStatus.CANCELLED: "#9e9e9e",
}

_STATUS_LABEL = {
    FileStatus.PENDING: "Pending",
    FileStatus.PROCESSING: "Processing…",
    FileStatus.DONE: "Done",
    FileStatus.ERROR: "Error",
    FileStatus.CANCELLED: "Cancelled",
}

_COL_NAME = 0
_COL_STATUS = 1
_COL_INFO = 2


class FileListWidget(QWidget):
    """Displays the list of files queued for processing."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: list[FileItem] = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._table = QTableWidget(0, 3, self)
        self._table.setHorizontalHeaderLabels(["File", "Status", "Info"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self._table.setColumnWidth(1, 100)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.setStyleSheet(
            """
            QTableWidget {
                background-color: #1e1e1e;
                color: #ddd;
                gridline-color: #333;
                border: 1px solid #333;
            }
            QTableWidget::item:alternate {
                background-color: #252525;
            }
            QHeaderView::section {
                background-color: #2b2b2b;
                color: #ccc;
                padding: 4px;
                border: 1px solid #333;
            }
            """
        )

        btn_layout = QHBoxLayout()
        self._clear_btn = QPushButton("Clear All", self)
        self._clear_btn.setFixedWidth(90)
        self._clear_btn.clicked.connect(self.clear_all)
        self._clear_btn.setStyleSheet(
            "QPushButton { background-color: #444; color: #ccc; border-radius: 4px; padding: 4px 8px; }"
            "QPushButton:hover { background-color: #555; }"
        )
        btn_layout.addStretch()
        btn_layout.addWidget(self._clear_btn)

        layout.addLayout(btn_layout)
        layout.addWidget(self._table)

    def add_files(self, paths: list[str]):
        existing = {item.path for item in self._items}
        for path in paths:
            if path not in existing:
                item = FileItem(path)
                self._items.append(item)
                self._add_table_row(item)
                existing.add(path)

    def _add_table_row(self, item: FileItem):
        row = self._table.rowCount()
        self._table.insertRow(row)
        self._table.setItem(row, _COL_NAME, QTableWidgetItem(item.name))
        status_item = QTableWidgetItem(_STATUS_LABEL[item.status])
        status_item.setForeground(QColor(_STATUS_COLOR[item.status]))
        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self._table.setItem(row, _COL_STATUS, status_item)
        self._table.setItem(row, _COL_INFO, QTableWidgetItem(""))

    def update_item_status(self, idx: int, status: FileStatus, message: str):
        if idx < 0 or idx >= len(self._items):
            return
        self._items[idx].status = status
        self._items[idx].error_message = message

        status_item = QTableWidgetItem(_STATUS_LABEL[status])
        status_item.setForeground(QColor(_STATUS_COLOR[status]))
        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self._table.setItem(idx, _COL_STATUS, status_item)
        self._table.setItem(idx, _COL_INFO, QTableWidgetItem(message))

    def reset_statuses(self):
        for idx, item in enumerate(self._items):
            item.status = FileStatus.PENDING
            item.error_message = ""
            status_item = QTableWidgetItem(_STATUS_LABEL[FileStatus.PENDING])
            status_item.setForeground(QColor(_STATUS_COLOR[FileStatus.PENDING]))
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(idx, _COL_STATUS, status_item)
            self._table.setItem(idx, _COL_INFO, QTableWidgetItem(""))

    def clear_all(self):
        self._items.clear()
        self._table.setRowCount(0)

    @property
    def items(self) -> list[FileItem]:
        return list(self._items)

    @property
    def count(self) -> int:
        return len(self._items)
