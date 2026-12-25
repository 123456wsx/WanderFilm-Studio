from pathlib import Path

from travel_vlog.scanner import media_kind, scan_media


def test_scan_media_filters_and_sorts(tmp_path: Path) -> None:
    (tmp_path / "b.MP4").write_bytes(b"video")
    (tmp_path / "a.jpg").write_bytes(b"photo")
    (tmp_path / "ignore.txt").write_text("x")
    found = scan_media(tmp_path)
    assert [p.name for p in found] == ["a.jpg", "b.MP4"]
    assert media_kind(found[0]) == "photo"
    assert media_kind(found[1]) == "video"
