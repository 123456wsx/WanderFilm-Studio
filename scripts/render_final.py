from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TIMELINE = PROJECT_ROOT / "Selected_Photos_EditPlan" / "03_Refined_Edit_Plan" / "timeline.json"
OUTPUT = Path(
    os.environ.get(
        "WANDERFILM_OUTPUT",
        r"D:\Picture\Shakers\2026-12-川西\WanderFilm-Output\08_Final\WanderFilm-01.mp4",
    )
)
FFMPEG = Path(r"E:\Download\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe")
MUSIC_VALUE = os.environ.get("WANDERFILM_MUSIC")
SUBTITLE_VALUE = os.environ.get("WANDERFILM_SUBTITLES")


def main() -> int:
    if not TIMELINE.is_file():
        raise FileNotFoundError(f"时间线不存在：{TIMELINE}")
    if not FFMPEG.is_file():
        raise FileNotFoundError(f"FFmpeg 不存在：{FFMPEG}")
    if not MUSIC_VALUE:
        raise RuntimeError(
            "尚未配置背景音乐。下载并确认授权后，设置环境变量 WANDERFILM_MUSIC 为音乐文件完整路径。"
        )

    music = Path(MUSIC_VALUE).expanduser()
    if not music.is_file():
        raise FileNotFoundError(f"背景音乐文件不存在：{music}")

    command = [
        sys.executable, "-m", "travel_vlog", "render", str(TIMELINE),
        "--output", str(OUTPUT), "--width", "1920", "--height", "1080",
        "--fps", "30", "--title", "借一程风雪，赴一场自由",
        "--ffmpeg", str(FFMPEG), "--music", str(music),
    ]

    if SUBTITLE_VALUE:
        subtitles = Path(SUBTITLE_VALUE).expanduser()
        if not subtitles.is_file():
            raise FileNotFoundError(f"字幕文件不存在：{subtitles}")
        command.extend(["--subtitles", str(subtitles)])

    print("开始渲染川西 Vlog：")
    print(f"时间线：{TIMELINE}")
    print(f"背景音乐：{music}")
    print(f"输出位置：{OUTPUT}")
    result = subprocess.run(command, cwd=PROJECT_ROOT, check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
