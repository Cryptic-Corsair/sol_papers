"""Survey the printed geometry of the WPH11 June 2020 QP (P62591A).

Prints, per page: dotted answer rows (origin.y, x0, x1), MCQ option
boxes, and the draw-space offset probe.  Run before writing or changing
make_solved_wph11_2020june_v2.py.  Never copy coordinates from another
paper.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-june-qp.pdf'
doc = fitz.open(SRC)
assert len(doc) == 28

def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

for pno in range(len(doc)):
    rows = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    rows.append((round(sp['origin'][1], 2),
                                 round(sp['bbox'][0], 1),
                                 round(sp['bbox'][2], 1)))
    boxes = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    print('p%d rows=%s' % (pno + 1, rows))
    if boxes:
        print('   boxes=%s' % sorted(boxes, key=lambda b: (b[1], b[0])))

# draw-space offset probe on a scratch copy
probe = fitz.open(SRC)
for pno in (0, 1, 6, 19):
    probe[pno].insert_text((50, 50), 'PROBEXYZ', fontsize=12)
    for blk in probe[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if 'PROBEXYZ' in sp['text']:
                    print('probe p%d origin=%s DX=%.4f DY=%.4f'
                          % (pno + 1, sp['origin'],
                             50 - sp['origin'][0], 50 - sp['origin'][1]))
