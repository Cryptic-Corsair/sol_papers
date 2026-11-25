"""Precise geometry for the October 2017 (P50791A) ink placement.

A  MCQ checkbox squares + option text (pages 2-7, 0-idx 1-6)
B  dotted answer rows on Section B pages (0-idx 7-23)
C  tail labels ('... = ' lines) via search_for
D  Q12(b) diagram (page 9, 0-idx 8) - ball bearing + cylinder for flow lines
E  Q14 graph axes + printed loading curve (page 11, 0-idx 10)
F  Q15 displacement-time graph (page 13, 0-idx 12) - curve for the tangent
G  Q10 table (page 7, 0-idx 6) context
H  Q19(b) force diagram (page 23, 0-idx 22) context
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2017-oct-qp.pdf'
doc = fitz.open(QP)
print('pages', len(doc), 'page size', doc[0].rect)


def spans_of(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                out.append(s)
    return out


print('--- A: MCQ boxes (small square drawings) ---')
for pno in range(1, 7):
    squares = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 5.0 <= r.width <= 9.0 and 5.0 <= r.height <= 9.0:
            squares.append((round(r.x0, 1), round(r.y0, 1)))
    squares.sort(key=lambda s: (s[1], s[0]))
    print(f'page {pno+1}: {len(squares)} squares')
    print('  ', squares)

print('\n--- A2: option text near boxes (pages 2-7) ---')
for pno in range(1, 7):
    sp = spans_of(pno)
    print(f'page {pno+1}:')
    for s in sp:
        t = s['text'].strip()
        if t and s['origin'][1] > 100 and s['bbox'][0] < 480:
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:70]!r}")

print('\n--- B: dotted rows (text dots) ---')
for pno in range(7, 24):
    rows = []
    for s in spans_of(pno):
        t = s['text']
        if t and set(t.strip()) <= {'.'} and len(t.strip()) >= 30:
            rows.append((round(s['origin'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1), len(t.strip())))
    rows.sort()
    if rows:
        print(f'page {pno+1}: {len(rows)} rows')
        for r in rows:
            print('   ', r)

print('\n--- B2: question stems / part labels on Section B pages ---')
for pno in range(7, 24):
    sp = spans_of(pno)
    print(f'page {pno+1}:')
    for s in sp:
        t = s['text'].strip()
        if t and (t[0].isdigit() or t.startswith('(') or 'Total for' in t or t.startswith('*')):
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:60]!r}")

print('\n--- C: tail labels ---')
LABELS = [
    'Maximum drag force',
    'Work done',
    'Velocity of the car at 15 s',
    'Horizontal distance jumped',
    'Strain',
    'Minimum initial vertical acceleration',
    'Minimum power of the pump',
]
for pno in range(7, 24):
    for lab in LABELS:
        for r in doc[pno].search_for(lab):
            if r.x0 < 500:
                print(f'page {pno+1} {lab!r} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})')
# the h = tail on page 17 (single letter)
for r in doc[16].search_for('h ='):
    print(f'page 17 h= rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})')

print('\n--- D: Q12 page 9 (0-idx 8) all text + drawings ---')
for s in spans_of(8):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
print('  drawings:')
for dr in doc[8].get_drawings():
    r = dr['rect']
    kinds = set(i[0] for i in dr['items'])
    if r.width > 20 or r.height > 20:
        print(f"   kinds={kinds} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")

print('\n--- E: Q14 page 11 (0-idx 10) text + drawings ---')
for s in spans_of(10):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
print('  drawings (non-dotted rows):')
for dr in doc[10].get_drawings():
    r = dr['rect']
    if r.width > 20 or r.height > 20:
        kinds = set(i[0] for i in dr['items'])
        print(f"   kinds={kinds} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")

print('\n--- F: Q15 page 13 (0-idx 12) text + curve path points ---')
for s in spans_of(12):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
for dr in doc[12].get_drawings():
    r = dr['rect']
    kinds = set(i[0] for i in dr['items'])
    if r.width > 30 or r.height > 30:
        print(f"   kinds={kinds} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)}) n_items={len(dr['items'])}")
        pts = []
        for it in dr['items']:
            if it[0] == 'l':
                pts.append((round(it[1].x, 1), round(it[1].y, 1)))
                pts.append((round(it[2].x, 1), round(it[2].y, 1)))
        if len(pts) < 60:
            print('     line pts:', pts)
        else:
            print('     first 30 line pts:', pts[:30], '... last:', pts[-6:])

print('\n--- G: Q10 page 7 (0-idx 6) table text ---')
for s in spans_of(6):
    t = s['text'].strip()
    if t and 60 < s['origin'][1] < 780:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")

print('\n--- H: Q19(b) page 23 (0-idx 22) text ---')
for s in spans_of(22):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
