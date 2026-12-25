from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


def run(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip()[-5000:] or "FFmpeg/FFprobe 执行失败")
    return result.stdout.strip()


def motion_photo_video(source: Path, target: Path) -> Path | None:
    """Extract the MotionPhoto MP4 tail using the XMP Container item length."""
    data = source.read_bytes()
    start = data.find(b"<x:xmpmeta")
    end_tag = b"</x:xmpmeta>"
    end = data.find(end_tag, start)
    if start < 0 or end < 0:
        return None
    xml = data[start : end + len(end_tag)].decode("utf-8", errors="ignore")
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return None
    length = None
    for item in root.iter():
        attrs = {key.rsplit("}", 1)[-1]: value for key, value in item.attrib.items()}
        if attrs.get("Mime") == "video/mp4" and attrs.get("Semantic") == "MotionPhoto":
            length = int(attrs.get("Length", "0"))
            break
    if not length or length > len(data):
        return None
    payload = data[-length:]
    if len(payload) < 12 or payload[4:8] != b"ftyp":
        return None
    target.write_bytes(payload)
    return target


def has_audio(ffprobe: str, source: Path) -> bool:
    result = run([
        ffprobe, "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=index", "-of", "csv=p=0", str(source),
    ])
    return bool(result)


def filter_path(path: Path) -> str:
    return path.resolve().as_posix().replace(":", r"\:").replace("'", r"\'")


def render(args: argparse.Namespace) -> Path:
    timeline_path = args.timeline.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f"输出文件已存在，为避免覆盖请更换路径：{output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = json.loads(timeline_path.read_text(encoding="utf-8"))
    clips = payload.get("clips") or []
    if not clips:
        raise ValueError("时间线没有可渲染镜头")
    if not args.music.is_file():
        raise FileNotFoundError(f"背景音乐不存在：{args.music}")

    ffmpeg, ffprobe = str(args.ffmpeg), str(args.ffprobe)
    width, height, fps = args.width, args.height, args.fps
    fade = args.transition_duration
    work = Path(tempfile.mkdtemp(prefix="wanderfilm-cinematic-", dir=output.parent))
    segments: list[Path] = []
    output_starts: list[float] = []
    chapter_entries: list[tuple[str, float]] = []
    current_duration = 0.0
    previous_chapter = None

    try:
        for index, clip in enumerate(clips):
            source = Path(clip["source_path"]).expanduser().resolve()
            if not source.is_file():
                raise FileNotFoundError(f"时间线素材不存在：{source}")
            duration = max(0.8, float(clip.get("duration_seconds") or 2.5))
            source_in = max(0.0, float(clip.get("source_in") or 0.0))
            kind = clip.get("kind")
            playable = source

            if kind == "photo":
                extracted = motion_photo_video(source, work / f"motion-{index:03d}.mp4")
                if extracted:
                    playable = extracted
                    kind = "motion_photo"

            segment = work / f"segment-{index:03d}.mp4"
            common = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
            if kind == "photo":
                frames = max(1, round(duration * fps))
                graph = (
                    f"split[bg][fg];"
                    f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,"
                    f"crop={width}:{height},gblur=sigma=25[bg];"
                    f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease[fg];"
                    f"[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,"
                    f"fps={fps},format=yuv420p[v]"
                )
                command = common + ["-loop", "1", "-framerate", str(fps), "-i", str(source),
                                    "-filter_complex", graph, "-map", "[v]", "-frames:v", str(frames)]
            else:
                frames = max(1, round(duration * fps))
                graph = (
                    f"split[bg][fg];"
                    f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,"
                    f"crop={width}:{height},gblur=sigma=25[bg];"
                    f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease[fg];"
                    f"[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,"
                    f"fps={fps},format=yuv420p[v]"
                )
                command = common + ["-stream_loop", "-1", "-ss", str(source_in), "-i", str(playable),
                                    "-t", str(duration), "-filter_complex", graph, "-map", "[v]",
                                    "-frames:v", str(frames)]
            command += ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-r", str(fps), str(segment)]
            run(command)
            segments.append(segment)

            if index == 0:
                output_start = 0.0
            else:
                output_start = current_duration - fade
            output_starts.append(output_start)
            chapter = str(clip.get("chapter") or "")
            if chapter and chapter != previous_chapter:
                chapter_entries.append((chapter.split("｜", 1)[-1], output_start))
                previous_chapter = chapter

            current_duration += duration if index == 0 else duration - fade

        # Build a continuous picture stream with overlapping dissolves instead of hard cuts.
        graph_parts = []
        for index in range(len(segments)):
            graph_parts.append(f"[{index}:v]settb=AVTB,setpts=PTS-STARTPTS[v{index}]")
        if len(segments) == 1:
            video_label = "v0"
        else:
            prior = "v0"
            elapsed = float(json.loads(timeline_path.read_text(encoding="utf-8"))["clips"][0]["duration_seconds"])
            for index in range(1, len(segments)):
                clip_duration = float(clips[index - 1].get("duration_seconds") or 2.5)
                offset = elapsed - fade
                transition = "fade" if clips[index].get("chapter") == clips[index - 1].get("chapter") else "fadeblack"
                label = f"xf{index}"
                graph_parts.append(
                    f"[{prior}][v{index}]xfade=transition={transition}:duration={fade}:offset={offset:.4f}[{label}]"
                )
                prior = label
                elapsed += float(clips[index].get("duration_seconds") or 2.5) - fade
            video_label = prior

        # Elegant title and chapter labels; all text is read from UTF-8 files.
        total_duration = current_duration
        title_file = work / "title.txt"
        title_file.write_text("借一程风雪，赴一场自由", encoding="utf-8")
        closing_file = work / "closing.txt"
        closing_file.write_text("一路风雪，不问归期", encoding="utf-8")
        font = Path(r"C:\Windows\Fonts\msyh.ttc")
        draw = []
        if font.is_file():
            font_expr = filter_path(font)
            draw.append(
                f"drawtext=fontfile='{font_expr}':textfile='{filter_path(title_file)}':"
                f"fontcolor=white:fontsize={max(28, width // 26)}:borderw=2:bordercolor=black@0.35:"
                "x=(w-text_w)/2:y=h*0.14:enable='between(t,0.4,4.8)'"
            )
            draw.append(
                f"drawtext=fontfile='{font_expr}':textfile='{filter_path(closing_file)}':"
                f"fontcolor=white:fontsize={max(28, width // 30)}:borderw=2:bordercolor=black@0.45:"
                f"x=(w-text_w)/2:y=h*0.46:enable='between(t,{max(0,total_duration-4.8):.3f},{max(0,total_duration-1.4):.3f})'"
            )
            for number, (chapter, start) in enumerate(chapter_entries, start=1):
                text_file = work / f"chapter-{number}.txt"
                text_file.write_text(chapter, encoding="utf-8")
                draw.append(
                    f"drawtext=fontfile='{font_expr}':textfile='{filter_path(text_file)}':"
                    f"fontcolor=white:fontsize={max(22, width // 42)}:borderw=2:bordercolor=black@0.45:"
                    f"x=72:y=h-105:enable='between(t,{start + 0.35:.3f},{start + 2.6:.3f})'"
                )
        graph_parts.append(
            f"[{video_label}]{','.join(draw) if draw else 'null'},"
            f"fade=t=in:st=0:d=1,fade=t=out:st={max(0,total_duration-1.6):.3f}:d=1.6,"
            "format=yuv420p[vout]"
        )

        # All camera, video, and Motion Photo source audio is intentionally disabled.
        # The final soundtrack contains only the selected background music.
        final_cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
        for segment in segments:
            final_cmd += ["-i", str(segment)]
        music_index = len(segments)
        final_cmd += ["-i", str(args.music)]
        total_duration = current_duration
        music_volume = (
            f"volume='if(lt(t,4),0.52,if(gt(t,{max(4,total_duration-8):.2f}),0.58,"
            f"0.78+0.08*sin(2*PI*t/18)))':eval=frame,"
            f"afade=t=in:st=0:d=3,afade=t=out:st={max(0,total_duration-6):.3f}:d=6"
        )
        audio_graph = [
            f"[{music_index}:a]atrim=duration={total_duration:.3f},asetpts=PTS-STARTPTS,{music_volume},alimiter=limit=0.95[aout]"
        ]

        full_graph = ";".join(graph_parts + audio_graph)
        final_cmd += ["-filter_complex", full_graph, "-map", "[vout]", "-map", "[aout]",
                      "-t", f"{total_duration:.3f}", "-c:v", "libx264", "-preset", "veryfast",
                      "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac",
                      "-b:a", "192k", "-movflags", "+faststart", str(output)]
        run(final_cmd)
        return output
    except Exception:
        output.unlink(missing_ok=True)
        raise
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a cinematic travel vlog with Motion Photos and smooth transitions")
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--music", type=Path, required=True)
    parser.add_argument("--ffmpeg", type=Path, required=True)
    parser.add_argument("--ffprobe", type=Path, required=True)
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=540)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--transition-duration", type=float, default=0.48)
    args = parser.parse_args()
    result = render(args)
    print(f"电影感预览渲染完成：{result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
