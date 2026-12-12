"""Survey October 2020 QP geometry: MCQ boxes, dotted rows, key figures."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-oct-qp.pdf')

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
        print(f'p{pno+1}:', sorted(rows))
