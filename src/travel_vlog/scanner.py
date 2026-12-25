from __future__ import annotations

from pathlib import Path

PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi"}


def scan_media(root: Path) -> list[Path]:
    """Return supported media paths in stable order without changing source files."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"素材目录不存在或不是目录：{root}")
    return sorted(
        (p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in PHOTO_EXTENSIONS | VIDEO_EXTENSIONS),
        key=lambda p: str(p).casefold(),
    )


def media_kind(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in PHOTO_EXTENSIONS:
        return "photo"
    if ext in VIDEO_EXTENSIONS:
        return "video"
    return "unknown"
