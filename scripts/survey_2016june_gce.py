"""Precise geometry for the GCE 6PH01 June 2016 (P46646A) ink placement.

Uses the official Pearson QP uploaded by the user. Applies the same
CropBox/BleedBox normalisation the generator uses, so every number printed
here is directly usable in make_solved_2016june_gce.py.

A  MCQ checkbox squares + option text (pages 2-6, 0-idx 1-5)
B  dotted answer rows on Section B pages (0-idx 5-20)
C  tails ('Label = ......' lines) via spans
D  drawings inventory on diagram pages (p8,9,11,15,16,17,18,19)
"""
import fitz

QP = '/home/z/my-project/work/sources/6ph01-2016-june-qp.pdf'
doc = fitz.open(QP)

# ---------- same normalisation as the generator ----------
for _pg in doc:
    _x = _pg.xref
    doc.xref_set_key(_x, 'CropBox', '[28.3467 28.3466 623.622 870.236]')
    doc.xref_set_key(_x, 'BleedBox', '[28.3467 28.3466 623.622 870.236]')

print('pages', doc.page_count, 'page0 rect', doc[0].rect)


def spans_of(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                out.append(s)
    return out


print('\n--- A: MCQ boxes (small square drawings) pages 2-6 ---')
for pno in range(1, 6):
    squares = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 5.0 <= r.width <= 9.0 and 5.0 <= r.height <= 9.0:
            squares.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)))
    squares.sort(key=lambda s: (s[1], s[0]))
    print(f'page {pno+1}: {len(squares)} squares')
    print('  ', squares)

print('\n--- A2: option text near boxes (pages 2-6) ---')
for pno in range(1, 6):
    sp = spans_of(pno)
    print(f'page {pno+1}:')
    for s in sp:
        t = s['text'].strip()
        if t and s['origin'][1] > 60 and s['bbox'][0] < 500 and 'DO NOT' not in t:
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} sz={round(s['size'],1)} {t[:60]!r}")

print('\n--- B: dotted rows (text dots) pages 6-22 ---')
for pno in range(5, 22):
    rows = []
    for s in spans_of(pno):
        t = s['text']
        if t and set(t.strip()) <= {'.'} and len(t.strip()) >= 20:
            rows.append((round(s['origin'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1), len(t.strip())))
    rows.sort()
    if rows:
        print(f'page {pno+1}: {len(rows)} rows')
        for r in rows:
            print('   ', r)

print('\n--- C: tails and stems with = or Error/labels ---')
for pno in range(5, 22):
    sp = spans_of(pno)
    for s in sp:
        t = s['text'].strip()
        if t and ('=' in t and '.' in t or t.startswith('Error') or t.startswith('Air resistance')
                  or t.startswith('Upwards force') or t.endswith('=') or 'of resultant' in t
                  or t.startswith('Direction of')):
            print(f'p{pno+1} y={round(s["origin"][1],1)} x={round(s["bbox"][0],1)}-{round(s["bbox"][2],1)} {t[:95]!r}')

print('\n--- D: drawings inventory on diagram pages ---')
for pno in [7, 8, 10, 14, 15, 16, 17, 18]:
    print(f'page {pno+1} drawings:')
    seen = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if r.width > 25 or r.height > 25 or (3 < r.width < 25 and 3 < r.height < 25):
            seen.append((dr['type'], round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1),
                         round(r.width, 1), round(r.height, 1)))
    for v in seen:
        print('   ', v)
