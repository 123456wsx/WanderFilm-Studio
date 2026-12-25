import json
from pathlib import Path

manifest_path = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json')
plan_path = Path(r'D:\Picture\Shakers\2026-12-川西\Analysis\selection_plan.json')

d = json.load(open(manifest_path, encoding='utf-8'))
plan = json.load(open(plan_path, encoding='utf-8'))

selected_ids = set(plan['selected_ids'])
for a in d['assets']:
    if a['kind'] == 'photo' and a['id'] not in selected_ids:
        a['selected'] = False
        a['assessment']['review_status'] = 'rejected'
        a['review_status'] = 'rejected'
    elif a['kind'] == 'photo' and a['id'] in selected_ids:
        a['selected'] = True
        a['assessment']['review_status'] = 'selected'
        a['review_status'] = 'selected'

# 保存 manifest（覆盖原文件——因为是本次筛选的结果）
manifest_path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print(f"已标记 {len(selected_ids)} 张照片为 selected，其余 {len(d['assets']) - len(selected_ids)} 张为 rejected")
