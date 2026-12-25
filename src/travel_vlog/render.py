from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


def resolve_ffmpeg(explicit: str | None = None) -> str:
    candidate = explicit or os.getenv("TRAVEL_VLOG_FFMPEG") or shutil.which("ffmpeg")
    if not candidate:
        raise RuntimeError("未找到 FFmpeg；请配置 TRAVEL_VLOG_FFMPEG 或将 ffmpeg 加入 PATH。")
    path = Path(candidate).expanduser()
    if path.parent != Path(".") and not path.is_file():
        raise FileNotFoundError(f"FFmpeg 可执行文件不存在：{path}")
    return str(path) if path.parent != Path(".") else candidate


def _safe_output(path: Path) -> Path:
    output = path.expanduser().resolve()
    if output.exists():
        raise FileExistsError(f"输出文件已存在，为避免覆盖请更换路径：{output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


def _run(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip()[-4000:] or "FFmpeg 渲染失败")


def render_timeline(
    timeline_path: Path,
    output_path: Path,
    *,
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
    music_path: Path | None = None,
    subtitle_path: Path | None = None,
    title: str | None = None,
    ffmpeg_path: str | None = None,
) -> Path:
    """Render a reviewed timeline to MP4; source media is only read."""
    if width < 320 or height < 320 or fps < 1 or fps > 120:
        raise ValueError("导出参数无效：宽高至少 320，帧率范围为 1–120。")
    timeline_file = timeline_path.expanduser().resolve()
    payload: dict[str, Any] = json.loads(timeline_file.read_text(encoding="utf-8"))
    clips = payload.get("clips")
    if not isinstance(clips, list) or not clips:
        raise ValueError("时间线没有可渲染镜头")
    ffmpeg = resolve_ffmpeg(ffmpeg_path)
    music = music_path.expanduser().resolve() if music_path else None
    subtitles = subtitle_path.expanduser().resolve() if subtitle_path else None
    if music and not music.is_file():
        raise FileNotFoundError(f"背景音乐不存在：{music}")
    if subtitles and not subtitles.is_file():
        raise FileNotFoundError(f"字幕文件不存在：{subtitles}")
    output = _safe_output(output_path)
    work = Path(tempfile.mkdtemp(prefix="travel-vlog-render-", dir=output.parent))
    segments: list[Path] = []
    succeeded = False
    try:
        for index, clip in enumerate(clips):
            source = Path(clip["source_path"]).expanduser().resolve()
            if not source.is_file():
                raise FileNotFoundError(f"时间线素材不存在：{source}")
            start = max(0.0, float(clip.get("source_in", 0)))
            end = float(clip.get("source_out") or 0)
            duration = end - start
            if duration <= 0:
                duration = float(clip.get("duration_seconds") or 5.0)
            duration = max(0.5, duration)
            segment = work / f"segment-{index:04d}.mp4"
            common = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
            if clip.get("kind") == "photo":
                frames = max(1, round(duration * fps))
                # Preserve the complete source photo. Use a softly blurred, cover-scaled
                # duplicate as the background and fit the original image in the foreground.
                # This avoids cropping people or important details out of portrait/4:3 photos.
                vf = (
                    f"split[bg][fg];"
                    f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,"
                    f"crop={width}:{height},gblur=sigma=24[bg];"
                    f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease[fg];"
                    f"[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,format=yuv420p,"
                    f"fade=in:nb_frames=7:alpha=1"
                )
                command = common + ["-loop", "1", "-i", str(source), "-filter_complex", vf, "-frames:v", str(frames), "-an"]
            else:
                # Smooth fade-in/out (0.25s each) for silky transitions between clips.
                fade_out_start = max(0.0, duration - 0.25)
                vf = (
                    f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                    f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,"
                    f"fps={fps},format=yuv420p,"
                    f"fade=t=in:st=0:d=0.25,"
                    f"fade=t=out:st={fade_out_start:.3f}:d=0.25"
                )
                command = common + ["-stream_loop", "-1", "-ss", str(start), "-i", str(source), "-t", str(duration), "-vf", vf, "-an"]
            command += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(fps), str(segment)]
            _run(command)
            segments.append(segment)

        concat_file = work / "concat.txt"
        concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in segments), encoding="utf-8")
        joined = work / "joined.mp4"
        _run([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(joined)])

        command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(joined)]
        if music:
            command += ["-stream_loop", "-1", "-i", str(music)]
        filters: list[str] = []
        if title:
            title_file = work / "title.txt"
            title_file.write_text(title, encoding="utf-8")
            title_path = title_file.as_posix().replace(":", r"\:").replace("'", r"\'")
            filters.append(f"drawtext=textfile='{title_path}':fontcolor=white:fontsize=48:borderw=2:x=(w-text_w)/2:y=h*0.12:enable='lt(t,5)'")
        if subtitles:
            escaped = subtitles.as_posix().replace(":", r"\:").replace("'", r"\'")
            filters.append(f"subtitles='{escaped}'")
        if filters:
            command += ["-vf", ",".join(filters)]
        if music:
            command += ["-map", "0:v:0", "-map", "1:a:0", "-shortest", "-c:a", "aac", "-b:a", "192k"]
        else:
            command += ["-map", "0:v:0", "-an"]
        command += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
        _run(command)
        succeeded = True
        return output
    finally:
        shutil.rmtree(work, ignore_errors=True)
        if not succeeded:
            output.unlink(missing_ok=True)
