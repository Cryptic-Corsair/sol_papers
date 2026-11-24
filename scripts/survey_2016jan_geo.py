"""Precise geometry for the January 2016 ink placement.

A  MCQ option text extents (pages 2-6, 0-idx 1-5)
B  page 6 (0-idx 5) bottom area (TOTAL FOR SECTION A)
C  page 13 (0-idx 12) velocity-time axes: tick spans + long drawn lines
D  page 18 (0-idx 17) Modification / Reason printed labels
E  page 21 (0-idx 20) Wparallel / Wperpendicular / theta printed labels
F  tail '=' spans near the known tail rows
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2016-jan-qp.pdf'
doc = fitz.open(QP)

BOXSETS = {
    1: [(61.5, [267.8, 291.8, 315.8, 339.8]), (61.5, [591.9, 615.9, 639.9, 663.9])],
    2: [(65.9, [123.9, 147.9, 171.9, 195.9]), (65.9, [327.9, 351.9, 375.9, 399.9]),
        (65.9, [543.9, 567.9, 591.9, 615.9])],
    3: [(61.5, [267.8, 303.8, 339.8, 375.8]), (61.5, [627.9, 651.9, 675.9, 699.9])],
    4: [(65.9, [423.9, 447.9, 471.9, 495.9]), (65.9, [579.9, 603.9, 627.9, 652.0])],
    5: [(191.1, [267.8, 435.9]), (392.7, [267.8, 435.9])],
}

print('--- A: option text right edges ---')
for pno, sets in BOXSETS.items():
    spans = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                spans.append(s)
    for bx, ys in sets:
        print(f'page {pno+1} boxes x={bx} ys={ys}')
        for y in ys:
            row = [s for s in spans if y - 4 <= s['origin'][1] <= y + 16 and s['bbox'][0] > bx + 2]
            row.sort(key=lambda s: s['bbox'][0])
            txt = ' | '.join(f"{s['text']!r}@x{round(s['bbox'][0])}-{round(s['bbox'][2])}" for s in row[:8])
            print(f'   y={y}: {txt[:220]}')

print('\n--- B: page 6 bottom ---')
for b in doc[5].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if s['origin'][1] > 500:
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0])}-{round(s['bbox'][2])} {s['text']!r}")

print('\n--- C: page 13 axes ---')
page = doc[12]
for b in page.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if s['origin'][1] < 620 and (s['text'].strip() or s['bbox'][0] < 80):
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {s['text']!r}")
print('  long drawn lines:')
for dr in page.get_drawings():
    r = dr['rect']
    if r.width > 60 or r.height > 60:
        print(f"   type={dr['type']} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)}) w={round(r.width,1)} h={round(r.height,1)}")

print('\n--- D: page 18 Modification/Reason ---')
for b in doc[17].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if 600 < s['origin'][1] < 760:
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {s['text'][:60]!r}")

print('\n--- E: page 21 W labels ---')
for b in doc[20].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if 400 < s['origin'][1] < 730:
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {s['text'][:70]!r}")

print('\n--- F: tail = spans ---')
TAILY = {6: [704.5], 10: [607.3], 12: [784.9], 13: [277.7, 474.8], 18: [568.9], 20: [708.1]}
for pno, ys in TAILY.items():
    spans = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                spans.append(s)
    for y in ys:
        row = [s for s in spans if y - 14 <= s['origin'][1] <= y + 4]
        row.sort(key=lambda s: s['bbox'][0])
        txt = ' | '.join(f"{s['text'][:40]!r}@x{round(s['bbox'][0])}-{round(s['bbox'][2])}" for s in row[:6])
        print(f'   page {pno+1} tail y={y}: {txt}')
