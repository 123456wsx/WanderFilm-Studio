from pathlib import Path

import pytest
from PIL import Image

from travel_vlog.pipeline import analyze_media


def test_analyze_photo_creates_manifest_and_thumbnail(tmp_path: Path) -> None:
    source = tmp_path / "originals"
    source.mkdir()
    Image.new("RGB", (80, 60), "navy").save(source / "trip.jpg")
    output = tmp_path / "analysis"
    result = analyze_media(source, output)
    assert len(result["assets"]) == 1
    assert (output / "manifest.json").is_file()
    assert (output / result["assets"][0]["thumbnail"]).is_file()
    assert (source / "trip.jpg").is_file()


def test_output_inside_source_is_rejected(tmp_path: Path) -> None:
    source = tmp_path / "originals"
    source.mkdir()
    with pytest.raises(ValueError):
        analyze_media(source, source / "analysis")
