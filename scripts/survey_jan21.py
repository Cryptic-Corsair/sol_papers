"""Survey January 2021 QP geometry: MCQ boxes, dotted rows, key figures."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2021-jan-qp.pdf')

# ---- 1. MCQ option boxes (pages 2-6, 0-idx 1-5) ----
for pno in range(1, 6):
    page = d[pno]
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if dr['type'] == 's' and 6 < r.width < 12 and 6 < r.height < 12:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    print(f'page {pno+1} MCQ boxes:', sorted(set(boxes)))

# ---- 2. dotted rows everywhere ----
print('\n--- dotted rows ---')
for pno in range(len(d)):
    rows = []
    for b in d[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    rows.append((round(s['origin'][1], 1), round(s['bbox'][0], 1)))
    if rows:
        ys = sorted(set(r[0] for r in rows))
        print(f'p{pno+1}: {len(rows)} rows, y = {[round(y,1) for y in ys]}')

# ---- 3. where are the tail labels (x = ..., Power input = ...) ----
print('\n--- tail labels ---')
for pno in range(len(d)):
    for b in d[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t.endswith('= ................................') or ('= ...' in t and len(t) > 12):
                    print(f"p{pno+1}: '{t[:60]}' at y={round(s['origin'][1],1)} x0={round(s['bbox'][0],1)}")

# ---- 4. images / figures on answer pages (11a plank, 18a free-body) ----
print('\n--- drawings & images on pages 8, 14, 20, 22 (indices 7,13,19,21) ---')
for pno in (7, 13, 19, 21):
    page = d[pno]
    print(f'--- page {pno+1} ---')
    for dr in page.get_drawings():
        r = dr['rect']
        if r.width > 30 and r.height > 10:
            print('  drawing', dr['type'], [round(v,1) for v in r], 'fill', dr.get('fill'), 'stroke', dr.get('color'), 'w', dr.get('width'))
    for img in page.get_image_info():
        print('  image', [round(v,1) for v in img['bbox']])
