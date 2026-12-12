"""Precise geometry for the January 2017 ink placement.

A  MCQ checkbox squares + option text (pages 2-6, 0-idx 1-5)
B  dotted answer rows on Section B pages (dots are printed text)
C  tail labels ('... = ' lines) via search_for
D  Q13 graph paper (0-idx 7): axis labels + grid lines
E  Q15 graph axes (0-idx 9) and Q17 graph axes (0-idx 16)
F  Q16(a)(ii) Difference / Similarity inline labels (0-idx 11)
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2017-jan-qp.pdf'
doc = fitz.open(QP)


def spans_of(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                out.append(s)
    return out


print('--- A: MCQ boxes (small square drawings) ---')
for pno in range(1, 6):
    squares = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 5.0 <= r.width <= 9.0 and 5.0 <= r.height <= 9.0:
            squares.append((round(r.x0, 1), round(r.y0, 1)))
    squares.sort(key=lambda s: (s[1], s[0]))
    print(f'page {pno+1}: {len(squares)} squares')
    print('  ', squares)

print('\n--- A2: option text near boxes ---')
for pno in range(1, 6):
    sp = spans_of(pno)
    print(f'page {pno+1}:')
    for s in sp:
        t = s['text'].strip()
        if t and s['origin'][1] > 100 and s['bbox'][0] < 480:
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:60]!r}")

print('\n--- B: dotted rows (text dots) ---')
for pno in list(range(6, 14)) + [15, 16, 17, 18, 19]:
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

print('\n--- C: tail labels ---')
LABELS = [
    'Mass of air per second turning the turbine',
    'Frictional force between the box and the ground',
    'Frictional force between the ground and the man',
    'Young modulus',
    'Angle of ski jumper to horizontal before landing',
    'Total points scored for the jump',
    'Difference',
    'Similarity',
]
for pno in range(6, 20):
    for lab in LABELS:
        for r in doc[pno].search_for(lab):
            if r.x0 < 500:
                print(f'page {pno+1} {lab!r} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})')

print('\n--- D: Q13 graph (page 8, 0-idx 7) ---')
page = doc[7]
for s in spans_of(7):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:40]!r}")
print('  grid/axis drawings (long):')
for dr in page.get_drawings():
    r = dr['rect']
    if (r.width > 100 and r.height < 3) or (r.height > 100 and r.width < 3):
        print(f"   type={dr['type']} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")

print('\n--- E1: Q15 graph (page 10, 0-idx 9) ---')
page = doc[9]
for s in spans_of(9):
    t = s['text'].strip()
    if t and (t[0].isdigit() or '/' in t or t in ('0',)) or 'velocity' in t.lower() or 'time' in t.lower():
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:40]!r}")
print('  long drawings:')
for dr in page.get_drawings():
    r = dr['rect']
    if (r.width > 80 and r.height < 3) or (r.height > 80 and r.width < 3):
        print(f"   type={dr['type']} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")

print('\n--- E2: Q17 graph (page 17, 0-idx 16) ---')
page = doc[16]
for s in spans_of(16):
    t = s['text'].strip()
    if t:
        print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:40]!r}")
print('  long drawings:')
for dr in page.get_drawings():
    r = dr['rect']
    if (r.width > 80 and r.height < 3) or (r.height > 80 and r.width < 3):
        print(f"   type={dr['type']} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)})")
