import json
import subprocess
from pathlib import Path

# Verify outputs
out_mp4 = Path(r'D:\Picture\Shakers\2026-12\川西\WanderFilm-Output\08_Final\WanderFilm-01.mp4')
print(f"检查输出文件: {out_mp4}")
print(f"文件存在: {out_mp4.exists()}")
if out_mp4.exists():
    print(f"文件大小: {out_mp4.stat().st_size} 字节")

# Check ffprobe
r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1', str(out_mp4)], capture_output=True, text=True)
print(f"ffprobe 输出: {r.stdout}{r.stderr}")

# Check timeline
timeline = Path(r'D:\Picture\Shakers\2026-12\川西\WanderFilm-Output\06_Timeline\timeline.json')
d = json.load(open(timeline, encoding='utf-8'))
print(f"timeline clips: {len(d['clips'])}")
print(f"timeline planned_duration: {d.get('planned_duration_seconds')}")

# Check manifest selection counts
manifest = Path(r'D:\Picture\Shakers\2026-12\川西\Analysis\manifest.json')
d2 = json.load(open(manifest, encoding='utf-8'))
sel = [a for a in d2['assets'] if a.get('selected')]
print(f"manifest selected: {len(sel)}")
print(f"  - photos: {sum(1 for a in sel if a['kind']=='photo')}")
print(f"  - videos: {sum(1 for a in sel if a['kind']=='video')}")
