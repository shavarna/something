"""Scan local directories for supported media files."""

from pathlib import Path

SUPPORTED_AUDIO = {".mp3", ".wav", ".ogg", ".flac", ".aac", ".wma", ".m4a"}
SUPPORTED_VIDEO = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"}
SUPPORTED_EXTENSIONS = SUPPORTED_AUDIO | SUPPORTED_VIDEO


def scan_directory(directory: str | Path, recursive: bool = True) -> list[Path]:
    """Return sorted list of supported media files in *directory*."""
    root = Path(directory)
    if not root.is_dir():
        return []

    pattern = "**/*" if recursive else "*"
    files = [
        p for p in root.glob(pattern)
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    files.sort(key=lambda p: p.name.lower())
    return files
