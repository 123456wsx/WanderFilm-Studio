import json
import sys
from pathlib import Path

p = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json')
if not p.exists():
    print(f"manifest not found: {p}", file=sys.stderr)
    sys.exit(1)

d = json.load(open(p, encoding='utf-8'))
photos = []
videos = []
for a in d['assets']:
    if a['kind'] == 'photo':
        photos.append(a)
    else:
        videos.append(a)

print(f"总素材: {len(d['assets'])}，照片: {len(photos)}，视频: {len(videos)}")

# 按亮度排序，找出最暗的照片
photos_with_brightness = []
for a in photos:
    h = a.get('assessment', {}).get('technical_hints', {})
    b = h.get('brightness_mean')
    m = h.get('megapixels')
    photos_with_brightness.append((a, b, m))

# 找出 brightness None 或极低的照片
low_bright = [(a, b, m) for a, b, m in photos_with_brightness if b is None or b < 30]
print(f"\n亮度为 None 或 <30 的照片: {len(low_bright)} 张")
for a, b, m in low_bright[:30]:
    print(f"  {a['id']} {a['filename']} brightness={b} mp={m}")

# 找出最暗的 20 张
print("\n最暗的 20 张照片:")
for a, b, m in sorted(photos_with_brightness, key=lambda x: (x[1] is None, x[1] or 999))[:20]:
    print(f"  {a['id']} {a['filename']} brightness={b} mp={m}")

# 找出最亮的 20 张（可能过曝）
print("\n最亮的 20 张照片:")
for a, b, m in sorted(photos_with_brightness, key=lambda x: (x[1] or 0), reverse=True)[:20]:
    print(f"  {a['id']} {a['filename']} brightness={b} mp={m}")

# 分辨率分布
res_counts = {}
for a, b, m in photos_with_brightness:
    md = a.get('metadata', {})
    res = f"{md.get('width', '?')}x{md.get('height', '?')}"
    res_counts[res] = res_counts.get(res, 0) + 1
print(f"\n分辨率分布: {res_counts}")
