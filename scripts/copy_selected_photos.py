import json
import shutil
from pathlib import Path

manifest_path = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json')
src_root = Path(r'D:\Picture\Shakers\2026-12-川西')
dst_root = Path(r'D:\Picture\Shakers\2026-12-川西\Selected_Photos')

d = json.load(open(manifest_path, encoding='utf-8'))
selected = [a for a in d['assets'] if a.get('selected') == True and a.get('kind') == 'photo']

print(f"Selected photos: {len(selected)}")

dst_root.mkdir(parents=True, exist_ok=True)

copied = 0
for a in selected:
    src = Path(a['path'])
    if not src.exists():
        print(f"WARNING: source not found: {src}")
        continue
    dst = dst_root / src.name
    shutil.copy2(src, dst)
    copied += 1

print(f"Copied {copied} photos to: {dst_root}")
