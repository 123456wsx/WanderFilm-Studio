import json
from pathlib import Path

from travel_vlog import render


def test_render_timeline_builds_photo_and_video_segments(tmp_path: Path, monkeypatch) -> None:
    photo = tmp_path / "still.jpg"
    video = tmp_path / "clip.mp4"
    photo.write_bytes(b"photo")
    video.write_bytes(b"video")
    ffmpeg = tmp_path / "ffmpeg.exe"
    ffmpeg.write_bytes(b"fake executable")
    timeline = tmp_path / "timeline.json"
    timeline.write_text(json.dumps({"clips": [
        {"source_path": str(photo), "kind": "photo", "source_in": 0, "source_out": 2},
        {"source_path": str(video), "kind": "video", "source_in": 0, "source_out": 2},
    ]}), encoding="utf-8")
    commands: list[list[str]] = []

    def fake_run(command: list[str]) -> None:
        commands.append(command)
        Path(command[-1]).write_bytes(b"rendered")

    monkeypatch.setattr(render, "_run", fake_run)
    output = render.render_timeline(timeline, tmp_path / "out.mp4", width=640, height=360, fps=15, ffmpeg_path=str(ffmpeg))
    assert output.is_file()
    photo_command = next(command for command in commands if "-filter_complex" in command)
    photo_filter = photo_command[photo_command.index("-filter_complex") + 1]
    assert "overlay=" in photo_filter
    assert "gblur=" in photo_filter
    assert "zoompan" not in photo_filter
    assert any("-stream_loop" in command for command in commands)
    assert len(commands) == 4


def test_render_refuses_to_overwrite_existing_output(tmp_path: Path) -> None:
    output = tmp_path / "existing.mp4"
    output.write_bytes(b"keep")
    try:
        render._safe_output(output)
    except FileExistsError:
        pass
    else:
        raise AssertionError("existing output should be protected")
    assert output.read_bytes() == b"keep"
