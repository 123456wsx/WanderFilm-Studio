from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .editor import create_edit_plan
from .pipeline import analyze_media
from .render import render_timeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="wanderfilm", description="WanderFilm Studio：旅行影像分析与电影化剪辑工作流")
    commands = parser.add_subparsers(dest="command", required=True)
    analyze = commands.add_parser("analyze", help="扫描素材并生成 manifest、缩略图、关键帧和报告")
    analyze.add_argument("source", type=Path, help="原始素材目录（只读，可位于 D 盘等任意磁盘）")
    analyze.add_argument("--output", type=Path, required=True, help="独立分析输出目录")
    analyze.add_argument("--keyframe-interval", type=float, default=5.0)
    scan = commands.add_parser("scan", help="仅列出支持的素材文件")
    scan.add_argument("source", type=Path)
    review = commands.add_parser("review", help="在 manifest 中标记素材精选状态")
    review.add_argument("manifest", type=Path)
    review.add_argument("--asset-id", required=True)
    review.add_argument("--status", choices=["selected", "rejected", "needs_visual_review", "needs_clip_review"], required=True)
    plan = commands.add_parser("plan-edit", help="根据精选素材生成 EDL 和 timeline JSON")
    plan.add_argument("manifest", type=Path)
    plan.add_argument("--output", type=Path, required=True)
    plan.add_argument("--duration", type=float, default=240.0, help="目标时长 180–300 秒")
    render = commands.add_parser("render", help="使用 FFmpeg 将时间线渲染为 MP4")
    render.add_argument("timeline", type=Path)
    render.add_argument("--output", type=Path, required=True)
    render.add_argument("--width", type=int, default=1920)
    render.add_argument("--height", type=int, default=1080)
    render.add_argument("--fps", type=int, default=30)
    render.add_argument("--music", type=Path, help="用户提供或已获授权的背景音乐")
    render.add_argument("--subtitles", type=Path, help="SRT 字幕文件")
    render.add_argument("--title", help="片头标题")
    render.add_argument("--ffmpeg", help="FFmpeg 可执行文件路径")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "scan":
            from .scanner import scan_media
            for path in scan_media(args.source):
                print(path)
            return 0
        if args.command == "analyze":
            result = analyze_media(args.source, args.output, args.keyframe_interval)
            print(f"分析完成：{len(result['assets'])} 个素材；输出：{args.output.resolve()}")
            return 0
        if args.command == "review":
            manifest_path = args.manifest.expanduser().resolve()
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
            asset = next((item for item in payload.get("assets", []) if item.get("id") == args.asset_id), None)
            if asset is None:
                raise ValueError(f"manifest 中不存在素材 ID：{args.asset_id}")
            asset.setdefault("assessment", {})["review_status"] = args.status
            asset["review_status"] = args.status
            asset["selected"] = args.status == "selected"
            manifest_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"已更新 {args.asset_id}：{args.status}")
            return 0
        if args.command == "plan-edit":
            result = create_edit_plan(args.manifest, args.output, args.duration)
            print(f"剪辑计划已生成：{len(result['clips'])} 个镜头；预计 {result['planned_duration_seconds']} 秒")
            return 0
        if args.command == "render":
            result = render_timeline(
                args.timeline, args.output, width=args.width, height=args.height, fps=args.fps,
                music_path=args.music, subtitle_path=args.subtitles, title=args.title, ffmpeg_path=args.ffmpeg,
            )
            print(f"视频渲染完成：{result}")
            return 0
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 1
