# ToneyMediaSplitter

Tony Media Splitter is a lightweight, open-source desktop application that allows users to extract audio and video streams from video files quickly and efficiently using FFmpeg.

## Features

- **Drag & Drop** — Drop video files or folders directly onto the app
- **Batch processing** — Process multiple files at once
- **Folder import** — Automatically picks all supported files from a folder
- **Extract audio** — Saves as `filename_audio.mp3`
- **Extract video** — Removes audio, saves as `filename_video.mp4`
- **Fast processing** — No re-encode when possible (`-c copy`)
- **Cancellable** — Cancel processing at any time
- **Status tracking** — Pending / Processing / Done / Error indicators
- **Custom output folder** — Choose where files are saved
- **Dark UI** — Clean, minimal dark theme

## Supported Formats

`.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.flv`, `.webm`, `.m4v`, `.mpeg`, `.mpg`, `.ts`, `.3gp`

## Requirements

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/download.html) (must be on PATH or placed in `./ffmpeg/`)
- PySide6

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## FFmpeg

Install FFmpeg and ensure it is available on your system PATH, or place the binary at `./ffmpeg/ffmpeg` (or `./ffmpeg/ffmpeg.exe` on Windows).

## Project Structure

```
ToneyMediaSplitter/
├── app/
│   ├── core/
│   │   ├── file_validator.py   # File format validation
│   │   └── processor.py        # Batch processing worker
│   ├── services/
│   │   └── ffmpeg_service.py   # FFmpeg wrapper
│   └── ui/
│       ├── drop_zone.py        # Drag & drop widget
│       ├── file_list.py        # File list with status indicators
│       └── main_window.py      # Main application window
├── tests/
│   ├── test_file_validator.py
│   └── test_ffmpeg_service.py
├── main.py
├── requirements.txt
└── README.md
```

## Running Tests

```bash
python -m pytest tests/ -v
```

## License

MIT License — see [LICENSE](LICENSE) for details.

FFmpeg is licensed under the LGPL. PySide6 is licensed under the LGPL.

## Support

If you find this app useful, consider supporting development:

☕ [Buy Me a Coffee](https://www.buymeacoffee.com/)

