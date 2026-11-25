"""Precise geometry for the June 2017 (P48421A) ink placement.

A  MCQ checkbox squares + option text (pages 2-7, 0-idx 1-6)
B  dotted answer rows on Section B pages (0-idx 7-22)
C  tail labels ('... = ' lines) via search_for
D  Q11(a) graph axes (page 8, 0-idx 7)
E  Q16(a) graph paper (page 16, 0-idx 15)
F  Q16(b)(i) free-body dot + arrows (page 17, 0-idx 16)
G  Q17(b)(i) printed 'yield point' / 'tensile strength' lines (page 19, 0-idx 18)
H  Q15(b) printed graphs (page 15, 0-idx 14) context only
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2017-june-qp.pdf'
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

print('\n--- A2: option text near boxes ---')
for pno in range(1, 7):
    sp = spans_of(pno)
    print(f'page {pno+1}:')
    for s in sp:
        t = s['text'].strip()
        if t and s['origin'][1] > 100 and s['bbox'][0] < 480:
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:70]!r}")

print('\n--- B: dotted rows (text dots) ---')
for pno in range(7, 23):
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
for pno in range(7, 23):
    sp = spans_of(pno)
    print(f'page {pno+1}:')
    for s in sp:
        t = s['text'].strip()
        if t and (t[0].isdigit() or t.startswith('(') or 'Total for' in t or t in ('*(b)', '*(b)', '(a)', '(b)', '(c)', '(i)', '(ii)')):
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:60]!r}")

print('\n--- C: tail labels ---')
LABELS = [
    'Extension',
    'Magnitude of resultant force',
    'Direction of resultant force to the horizontal',
    'Normal contact force',
    'Length of tube',
    'Average acceleration',
    'Average horizontal distance',
    'Percentage of energy',
]
for pno in range(7, 23):
    for lab in LABELS:
        for r in doc[pno].search_for(lab):
            if r.x0 < 500:
                print(f'page {pno+1} {lab!r} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})')

print('\n--- D: Q11(a) graph (page 8, 0-idx 7) full text ---')
for s in spans_of(7):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
print('  long drawings:')
for dr in doc[7].get_drawings():
    r = dr['rect']
    if (r.width > 80 and r.height < 3) or (r.height > 80 and r.width < 3):
        print(f"   type={dr['type']} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")

print('\n--- E: Q16(a) graph paper (page 16, 0-idx 15) ---')
for s in spans_of(15):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
n_grid = sum(1 for dr in doc[15].get_drawings()
             if 8 < dr['rect'].width < 14 and 8 < dr['rect'].height < 14)
print(f'  small grid squares: {n_grid}')
grid = [dr['rect'] for dr in doc[15].get_drawings() if 8 < dr['rect'].width < 14 and 8 < dr['rect'].height < 14]
if grid:
    print(f'  grid extent x {round(min(r.x0 for r in grid),1)}-{round(max(r.x1 for r in grid),1)} y {round(min(r.y0 for r in grid),1)}-{round(max(r.y1 for r in grid),1)}')

print('\n--- F: Q16(b)(i) free-body dot (page 17, 0-idx 16) ---')
for s in spans_of(16):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")
for dr in doc[16].get_drawings():
    r = dr['rect']
    if r.width < 4 and r.height < 4:
        print(f"   dot at ({round(r.x0,1)},{round(r.y0,1)})")
    if (r.width > 30 and r.height < 3) or (r.height > 30 and r.width < 3):
        print(f"   long drawing type={dr['type']} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")

print('\n--- G: Q17(b)(i) yield/tensile lines (page 19, 0-idx 18) ---')
for s in spans_of(18):
    t = s['text'].strip()
    if t and ('yield' in t.lower() or 'tensile' in t.lower() or 'Length of tube' in t):
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:60]!r}")

print('\n--- H: Q15(b) graphs (page 15, 0-idx 14) ---')
for s in spans_of(14):
    t = s['text'].strip()
    if t and (t in ('velocity', 'vacuum', 'oil', 'time') or t.startswith('Explain')):
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:40]!r}")
