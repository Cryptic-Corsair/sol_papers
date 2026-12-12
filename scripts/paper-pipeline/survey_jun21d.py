"""Locate best-fit line + data points on Q18 graph; R1/R2 label coords on p18."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2021-june-qp.pdf')

print('--- p22 all drawings (type, rect, nitems) ---')
for d in doc[21].get_drawings():
    r = d['rect']
    kinds = {}
    for it in d['items']:
        kinds[it[0]] = kinds.get(it[0], 0) + 1
    if r.y1 < 410 and r.x1 > 130:
        print(f'  rect=({r.x0:.0f},{r.y0:.0f},{r.x1:.0f},{r.y1:.0f}) type={d["type"]} items={kinds}')

print('--- p22 curve/line endpoints inside plot ---')
for d in doc[21].get_drawings():
    r = d['rect']
    if r.x0 < 130 or r.y1 > 405:
        continue
    pts = []
    for it in d['items']:
        if it[0] == 'l':
            pts.append((it[1], it[2]))
        elif it[0] == 'c':
            pts.append((it[1], it[4]))
        elif it[0] == 're':
            q = it[1]
            pts.append((q.tl, q.br))
    if pts and r.width > 30:
        flat = []
        for a, b in pts:
            flat.append((round(a.x, 1), round(a.y, 1)))
            if hasattr(b, 'x'):
                flat.append((round(b.x, 1), round(b.y, 1)))
        print('  ', flat[:10])

print('--- p18 text positions (labels R1 R2 axle CG etc) ---')
for b in doc[17].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and s['bbox'][1] < 320:
                print(f'  ({round(s["bbox"][0])},{round(s["bbox"][1])})-({round(s["bbox"][2])},{round(s["bbox"][3])}) {t[:26]!r}')

print('--- p20 text positions (Force F, rope, load) ---')
for b in doc[19].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and s['bbox'][1] < 320:
                print(f'  ({round(s["bbox"][0])},{round(s["bbox"][1])})-({round(s["bbox"][2])},{round(s["bbox"][3])}) {t[:26]!r}')

print('--- p14 text positions (25 m/s, 30 m, 2.9 m, 10 deg) ---')
for b in doc[13].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and s['bbox'][1] < 300:
                print(f'  ({round(s["bbox"][0])},{round(s["bbox"][1])})-({round(s["bbox"][2])},{round(s["bbox"][3])}) {t[:26]!r}')

print('--- p10 text positions (A B C trolley, distances) ---')
for b in doc[9].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and s['bbox'][1] < 230:
                print(f'  ({round(s["bbox"][0])},{round(s["bbox"][1])})-({round(s["bbox"][2])},{round(s["bbox"][3])}) {t[:26]!r}')
