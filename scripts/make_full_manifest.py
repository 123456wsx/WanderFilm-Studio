import json
from pathlib import Path

p = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json')
d = json.load(open(p, encoding='utf-8'))

# 复制所有资产，全部标记为 selected
full = {
    "schema_version": d.get("schema_version", "1.0"),
    "generated_at": d.get("generated_at", ""),
    "source_dir": d.get("source_dir", ""),
    "assets": []
}

for a in d['assets']:
    b = json.loads(json.dumps(a))
    b['selected'] = True
    if b.get('kind') == 'photo':
        b.setdefault('assessment', {})['review_status'] = 'selected'
    else:
        b.setdefault('assessment', {})['review_status'] = 'needs_clip_review'
    b['review_status'] = b['assessment']['review_status']
    full['assets'].append(b)

out = p.parent / 'manifest_full.json'
out.write_text(json.dumps(full, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f"已生成完整素材库: {out}")
print(f"素材总数: {len(full['assets'])}")
print(f"照片数: {sum(1 for a in full['assets'] if a['kind']=='photo')}")
print(f"视频数: {sum(1 for a in full['assets'] if a['kind']=='video')}")
