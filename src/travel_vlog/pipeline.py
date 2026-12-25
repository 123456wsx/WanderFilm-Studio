from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .analysis import basic_photo_assessment, extract_video_keyframes, make_photo_thumbnail
from .manifest import write_json
from .metadata import file_metadata, photo_metadata, video_metadata
from .reports import write_reports
from .scanner import media_kind, scan_media


def analyze_media(source_dir: Path, output_dir: Path, keyframe_interval: float = 5.0) -> dict[str, Any]:
    source = source_dir.expanduser().resolve()
    output = output_dir.expanduser().resolve()
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"输出目录非空，为避免覆盖请更换目录：{output}")
    if output == source or source in output.parents:
        raise ValueError("分析输出目录不能与素材目录相同，也不能位于素材目录内部")
    output.mkdir(parents=True, exist_ok=True)
    assets: list[dict[str, Any]] = []
    for index, path in enumerate(scan_media(source), start=1):
        kind = media_kind(path)
        asset: dict[str, Any] = {"id": f"asset-{index:05d}", "kind": kind, **file_metadata(path, source), "segments": [], "assessment": {"score": None, "review_status": "needs_visual_review", "tags": []}, "keyframes": []}
        try:
            asset["metadata"] = photo_metadata(path) if kind == "photo" else video_metadata(path)
            if kind == "photo":
                thumb = output / "thumbnails" / "photos" / f"{asset['id']}.jpg"
                make_photo_thumbnail(path, thumb)
                asset["thumbnail"] = str(thumb.relative_to(output))
                asset["assessment"] = basic_photo_assessment(path)
            else:
                frames_dir = output / "keyframes" / asset["id"]
                asset["keyframes"] = [str(Path(p).relative_to(output)) for p in extract_video_keyframes(path, frames_dir, keyframe_interval)]
                asset["segments"] = [{"start_seconds": 0.0, "end_seconds": asset["metadata"].get("duration_seconds"), "description": None, "score": None, "tags": []}]
                asset["assessment"]["review_status"] = "needs_clip_review"
        except (OSError, RuntimeError, ValueError, TypeError) as exc:
            asset["error"] = str(exc)
            asset["assessment"]["review_status"] = "analysis_error"
        asset["review_status"] = asset["assessment"].get("review_status")
        assets.append(asset)
    manifest = {"schema_version": "1.0", "generated_at": datetime.now(UTC).isoformat(), "source_dir": str(source), "assets": assets}
    write_json(output / "manifest.json", manifest)
    write_reports(output, assets)
    return manifest
