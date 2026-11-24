"""Survey Jan 2022 WPH11 QP geometry: answer rows, tails, MCQ boxes, diagram anchors."""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2023-jan-qp-pmt.pdf'
doc = fitz.open(SRC)

def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 60 else rows).append(
                        (round(s['origin'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1)))
    return sorted(rows), sorted(tails)

print('#### DOTTED ROWS ####')
for p in range(1, 26):
    r, t = rows_of(p)
    if r or t:
        print(f'--- page idx {p} (paper p{p+1}) ---')
        if r: print('  rows:', r)
        if t: print('  tails:', t)

print()
print('#### MCQ BOX RECTS (pages 1-6) ####')
for p in range(1, 7):
    boxes = []
    for d in doc[p].get_drawings():
        r = d['rect']
        w, h = r.width, r.height
        if 7 <= w <= 12 and 7 <= h <= 12 and d['type'] in ('s', 'f', 'fs'):
            boxes.append((round(r.x0, 1), round(r.y0, 1), round(w, 1), round(h, 1)))
    boxes.sort(key=lambda b: (b[1], b[0]))
    print(f'--- page idx {p} (paper p{p+1}): {len(boxes)} boxes')
    for b in boxes: print('   ', b)

print()
print('#### OPTION LETTER / TABLE SPANS (pages 1-6) ####')
for p in range(1, 7):
    spans = []
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t and len(t) <= 6 and t not in ('.',):
                    spans.append((round(s['origin'][1], 1), round(s['origin'][0], 1), t))
    spans.sort()
    print(f'--- page idx {p} (paper p{p+1}) ---')
    print('  ' + ' | '.join(f'{y}:{x}:{t!r}' for y, x, t in spans))
