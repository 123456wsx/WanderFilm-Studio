from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import ExifTags, Image


def _iso_from_timestamp(value: float) -> str:
    return datetime.fromtimestamp(value).astimezone().isoformat(timespec="seconds")


def photo_metadata(path: Path) -> dict[str, Any]:
    try:
        with Image.open(path) as image:
            exif = image.getexif()
            named = {ExifTags.TAGS.get(k, str(k)): v for k, v in exif.items()}
            return {
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "mode": image.mode,
                "taken_at": str(named.get("DateTimeOriginal") or named.get("DateTime") or "") or None,
                "camera": str(named.get("Model") or "") or None,
            }
    except Exception as exc:
        if path.suffix.lower() == ".heic":
            raise RuntimeError("无法读取 HEIC；请安装可选依赖：pip install pillow-heif") from exc
        raise RuntimeError(f"照片读取失败：{exc}") from exc


def video_metadata(path: Path) -> dict[str, Any]:
    executable = os.getenv("TRAVEL_VLOG_FFPROBE") or shutil.which("ffprobe")
    if not executable:
        raise RuntimeError("未找到 ffprobe。请安装 FFmpeg 并将 ffprobe 加入 PATH。")
    command = [executable, "-v", "error", "-show_entries", "format=duration:format_tags=creation_time:stream=codec_type,width,height,avg_frame_rate", "-of", "json", str(path)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "ffprobe 读取失败")
    payload = json.loads(result.stdout or "{}")
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    rate = video.get("avg_frame_rate")
    fps = None
    if isinstance(rate, str) and "/" in rate:
        numerator, denominator = rate.split("/", 1)
        try:
            fps = round(float(numerator) / float(denominator), 3) if float(denominator) else None
        except ValueError:
            pass
    fmt = payload.get("format", {})
    try:
        duration = float(fmt.get("duration"))
    except (TypeError, ValueError):
        duration = None
    return {"duration_seconds": duration, "width": video.get("width"), "height": video.get("height"), "fps": fps, "taken_at": fmt.get("tags", {}).get("creation_time")}


def file_metadata(path: Path, root: Path) -> dict[str, Any]:
    stat = path.stat()
    return {
        "path": str(path.resolve()),
        "relative_path": str(path.resolve().relative_to(root.resolve())),
        "filename": path.name,
        "extension": path.suffix.lower(),
        "size_bytes": stat.st_size,
        "modified_at": _iso_from_timestamp(stat.st_mtime),
    }
