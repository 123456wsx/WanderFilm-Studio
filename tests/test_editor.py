import json
from pathlib import Path

import pytest

from travel_vlog.editor import create_edit_plan


def test_create_edit_plan(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"assets": [{"id": "a1", "path": "x.jpg", "kind": "photo", "relative_path": "x.jpg", "metadata": {}}]}), encoding="utf-8")
    output = tmp_path / "plan"
    plan = create_edit_plan(manifest, output, 180)
    assert plan["clips"][0]["asset_id"] == "a1"
    assert (output / "timeline.json").is_file()
    with pytest.raises(FileExistsError):
        create_edit_plan(manifest, output, 180)

def test_plan_uses_only_selected_assets_when_any_are_selected(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"assets": [
        {"id": "keep", "path": "keep.jpg", "kind": "photo", "relative_path": "keep.jpg", "selected": True, "metadata": {}},
        {"id": "skip", "path": "skip.jpg", "kind": "photo", "relative_path": "skip.jpg", "selected": False, "metadata": {}},
    ]}), encoding="utf-8")
    plan = create_edit_plan(manifest, tmp_path / "selected-plan", 180)
    assert [clip["asset_id"] for clip in plan["clips"]] == ["keep"]
    assert plan["planned_duration_seconds"] == 180

