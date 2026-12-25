from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Protocol

from PIL import Image, ImageStat


class VisionProvider(Protocol):
    """Optional semantic image/video analysis provider contract."""

    def describe_image(self, image_path: Path) -> dict[str, Any]: ...


def basic_photo_assessment(source: Path) -> dict[str, Any]:
    """Cheap technical hints only; not an aesthetic or semantic AI score."""
    with Image.open(source) as image:
        rgb = image.convert("RGB")
        brightness = sum(ImageStat.Stat(rgb).mean) / 3
        pixels = image.width * image.height
        return {
            "technical_hints": {"brightness_mean": round(brightness, 1), "megapixels": round(pixels / 1_000_000, 2)},
            "review_status": "needs_visual_review",
            "score": None,
            "tags": [],
        }


def make_photo_thumbnail(source: Path, destination: Path, max_size: tuple[int, int] = (640, 640)) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image.thumbnail(max_size)
        image.convert("RGB").save(destination, "JPEG", quality=85, optimize=True)


def extract_video_keyframes(source: Path, destination_dir: Path, interval: float = 5.0, limit: int = 24) -> list[str]:
    ffmpeg = os.getenv("TRAVEL_VLOG_FFMPEG") or shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("未找到 ffmpeg。请安装 FFmpeg 并将 ffmpeg 加入 PATH。")
    destination_dir.mkdir(parents=True, exist_ok=True)
    output = destination_dir / "frame-%04d.jpg"
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(source), "-vf", f"fps=1/{max(interval, 0.5)}", "-frames:v", str(limit), "-q:v", "3", str(output)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "ffmpeg 关键帧提取失败")
    return [str(p) for p in sorted(destination_dir.glob("frame-*.jpg"))]
