import json
from pathlib import Path

p = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json')
d = json.load(open(p, encoding='utf-8'))

# 将 4 个视频标记为 selected
video_ids = ['asset-00651', 'asset-00654', 'asset-00665', 'asset-00667']
count = 0
for a in d['assets']:
    if a['id'] in video_ids:
        a['selected'] = True
        a.setdefault('assessment', {})['review_status'] = 'selected'
        a['review_status'] = 'selected'
        count += 1
        print(f"已标记 {a['id']} {a['filename']} 为 selected")

p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f"\n已标记 {count} 个视频为 selected，保存到 {p}")

# 统计 selected 总数
total_selected = sum(1 for a in d['assets'] if a.get('selected'))
print(f"manifest 中 selected 素材总数: {total_selected}")
