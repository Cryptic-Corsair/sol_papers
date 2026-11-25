"""Precise geometry for the June 2016 (P46650A) ink placement.

A  MCQ checkbox squares + option text (pages 2-7, 0-idx 1-6)
B  dotted answer rows on Section B pages (0-idx 7-24)
C  tail labels ('... = ' lines) via search_for
D  Q14(a)(ii) graph (page 11, 0-idx 10) - spring force-extension lines
E  Q15(a)(i) free-body diagram dot (page 12, 0-idx 11)
F  Q17(c)(i) diagram (page 17, 0-idx 16) - where the four balls are drawn
G  Q18(b)(i) graph (page 20, 0-idx 19) - force-extension for rowing
H  Q19 apparatus (page 23, 0-idx 22) context
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2016-june-qp-clean.pdf'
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
        if t and s['origin'][1] > 60 and s['bbox'][0] < 480:
            print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:70]!r}")

print('\n--- B: dotted rows (text dots) ---')
for pno in range(7, 25):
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

print('\n--- C: question stems and answer-box tails ---')
for pno in range(7, 25):
    sp = spans_of(pno)
    for s in sp:
        t = s['text'].strip()
        if t and ('=' == t[-1:] or 'Label' in t or t.startswith('(')):
            print(f'p{pno+1} y={round(s["origin"][1],1)} x={round(s["bbox"][0],1)} {t[:80]!r}')

print('\n--- D/G: drawings (axes, graphs) pages 11,16,17,20 ---')
for pno in [10, 15, 16, 19]:
    print(f'page {pno+1} drawings:')
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if r.width > 40 or r.height > 40:
            print('   ', dr['type'], [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)])

print('\n--- E: page 12 (Q15 free body) small drawings/dots ---')
for dr in doc[11].get_drawings():
    r = dr['rect']
    print('   ', dr['type'], [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)], 'w', round(r.width, 1), 'h', round(r.height, 1))
