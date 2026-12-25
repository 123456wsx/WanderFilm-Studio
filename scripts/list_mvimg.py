import json

m = json.load(open(r'D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json', encoding='utf-8'))
sel = [a for a in m['assets'] if a.get('selected') and a['filename'].startswith('MVIMG_')]
print(f"Selected MVIMG count: {len(sel)}")
for a in sel:
    print(f"id={a['id']}  filename={a['filename']}  kind={a['kind']}")
