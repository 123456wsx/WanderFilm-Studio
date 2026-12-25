from __future__ import annotations

from pathlib import Path
from typing import Any

from .manifest import load_manifest, write_json


def create_edit_plan(manifest_path: Path, output_dir: Path, target_duration: float = 240.0) -> dict[str, Any]:
    if not 180 <= target_duration <= 300:
        raise ValueError("Cinematic Vlog 目标时长应为 180–300 秒（3–5 分钟）")
    manifest = load_manifest(manifest_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    if any(output_dir.iterdir()):
        raise FileExistsError(f"剪辑计划输出目录非空，为避免覆盖请更换目录：{output_dir}")
    usable = [a for a in manifest["assets"] if not a.get("error")]
    selected = [
        a for a in usable
        if a.get("selected") is True or a.get("assessment", {}).get("review_status") == "selected"
    ]
    if selected:
        usable = selected
    else:
        usable = [a for a in usable if a.get("assessment", {}).get("review_status") != "rejected"]
    preferred = {"video": 0, "photo": 1}
    usable.sort(key=lambda a: (preferred.get(a.get("kind"), 9), a.get("relative_path", "").casefold()))
    if not usable:
        raise ValueError("没有可用于剪辑规划的素材；请先在 review 阶段精选素材")
    per_clip = target_duration / len(usable)
    clips = []
    cursor = 0.0
    for asset in usable:
        clips.append({
            "asset_id": asset["id"],
            "source_path": asset["path"],
            "kind": asset["kind"],
            "timeline_start": round(cursor, 3),
            "timeline_end": round(cursor + per_clip, 3),
            "source_in": 0.0,
            "source_out": round(per_clip, 3),
            "duration_seconds": round(per_clip, 3),
            "role": "to_be_assigned",
            "transition": "cut",
            "notes": "请复核镜头内容、排序与入出点；短视频源将循环补足计划时长",
        })
        cursor += per_clip
    plan = {
        "schema_version": "1.1",
        "source_manifest": str(manifest_path.resolve()),
        "target_duration_seconds": target_duration,
        "planned_duration_seconds": round(cursor, 3),
        "style": "cinematic_travel",
        "music": {"status": "user_to_supply", "source": None},
        "clips": clips,
        "render_status": "ready_for_review",
    }
    write_json(output_dir / "timeline.json", plan)
    write_json(output_dir / "edl.json", {"format": "travel-vlog-edl-v1", "clips": clips})
    return plan
