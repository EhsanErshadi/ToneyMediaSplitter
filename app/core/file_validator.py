import os
from pathlib import Path

from app.services.ffmpeg_service import SUPPORTED_EXTENSIONS


class FileValidator:
    """Validates media files for compatibility with the splitter."""

    @staticmethod
    def is_supported(file_path: str) -> bool:
        """Return True if the file extension is in the supported list."""
        ext = Path(file_path).suffix.lower()
        return ext in SUPPORTED_EXTENSIONS

    @staticmethod
    def exists(file_path: str) -> bool:
        return os.path.isfile(file_path)

    @classmethod
    def validate(cls, file_path: str) -> tuple[bool, str]:
        """Validate a single file. Returns (valid, error_message)."""
        if not cls.exists(file_path):
            return False, f"File does not exist: {file_path}"
        if not cls.is_supported(file_path):
            ext = Path(file_path).suffix.lower() or "(no extension)"
            return False, (
                f"Unsupported file format {ext}. "
                f"Supported formats: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            )
        return True, ""

    @classmethod
    def collect_from_folder(cls, folder_path: str) -> list[str]:
        """Return all supported files inside a folder (non-recursive)."""
        if not os.path.isdir(folder_path):
            return []
        result = []
        for name in sorted(os.listdir(folder_path)):
            full = os.path.join(folder_path, name)
            if os.path.isfile(full) and cls.is_supported(full):
                result.append(full)
        return result
