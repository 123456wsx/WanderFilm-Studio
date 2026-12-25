import json
import random
from pathlib import Path

p = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json')
out = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\selection_plan.json')

d = json.load(open(p, encoding='utf-8'))
photos = [a for a in d['assets'] if a['kind'] == 'photo']

# 1. 排除 .trashed- 前缀
candidates = [a for a in photos if not a['filename'].startswith('.trashed-')]

# 2. 排除亮度异常（过暗 < 60 或 过亮 > 210）
def brightness(a):
    h = a.get('assessment', {}).get('technical_hints', {})
    return h.get('brightness_mean')

candidates = [a for a in candidates if brightness(a) is not None and 60 <= brightness(a) <= 210]

print(f"照片总数: {len(photos)}")
print(f"排除 .trashed- 后: {len(candidates)}")
print(f"排除亮度异常后: {len(candidates)}")

# 3. 按时间排序，均匀采样约 100 张
candidates.sort(key=lambda a: a.get('modified_at', ''))
target = 100
if len(candidates) > target:
    # 均匀采样
    step = len(candidates) / target
    selected_idx = [int(i * step) for i in range(target)]
    selected = [candidates[i] for i in selected_idx]
else:
    selected = candidates

print(f"\n推荐保留照片: {len(selected)} 张")

# 生成推荐计划 JSON
plan = {
    "strategy": "exclude_trashed + exclude_brightness_extreme + uniform_sample",
    "source": str(p),
    "target_count": target,
    "excluded_trashed_count": len([a for a in photos if a['filename'].startswith('.trashed-')]),
    "excluded_brightness_count": len(photos) - len([a for a in photos if not a['filename'].startswith('.trashed-')]),
    "selected_ids": [a['id'] for a in selected],
    "selected_details": [
        {
            "id": a['id'],
            "filename": a['filename'],
            "brightness": brightness(a),
            "modified_at": a.get('modified_at')
        } for a in selected
    ]
}

out.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"\n保存筛选计划到: {out}")
print(f"选中资产 ID: {[a['id'] for a in selected[:10]]} ... {[a['id'] for a in selected[-10:]]}")
