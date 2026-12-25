from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


def write_reports(output: Path, assets: list[dict[str, Any]]) -> None:
    csv_path = output / "assets.csv"
    with csv_path.open("x", newline="", encoding="utf-8-sig") as handle:
        fields = ["id", "kind", "filename", "relative_path", "size_bytes", "width", "height", "duration_seconds", "score", "review_status", "error"]
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for asset in assets:
            writer.writerow({**asset, **asset.get("metadata", {}), **asset.get("assessment", {})})
    photos = sum(a["kind"] == "photo" for a in assets)
    videos = sum(a["kind"] == "video" for a in assets)
    errors = sum(bool(a.get("error")) for a in assets)
    lines = ["# 素材分析总览", "", f"- 素材总数：{len(assets)}", f"- 照片：{photos}", f"- 视频：{videos}", f"- 分析异常：{errors}", "", "原始素材未被修改。评分/场景识别尚需人工或视觉模型复核。", "", "## 素材列表", "", "| 类型 | 文件 | 分辨率 | 时长 | 状态 |", "|---|---|---:|---:|---|"]
    for a in assets:
        meta = a.get("metadata", {})
        resolution = f"{meta.get('width', '')}×{meta.get('height', '')}" if meta.get("width") else "-"
        duration = f"{meta.get('duration_seconds'):.1f}s" if isinstance(meta.get("duration_seconds"), (int, float)) else "-"
        lines.append(f"| {a['kind']} | {a['filename']} | {resolution} | {duration} | {a.get('review_status', '待复核')} |")
    (output / "overview.md").open("x", encoding="utf-8").write("\n".join(lines) + "\n")
