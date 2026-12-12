"""
Extract exact printed geometry from the Jan 2020 QP for the ink generator.
  1. page 8   Q11 blank axes (arrow line endpoints)
  2. page 10  Q13(b) R-x axes (lines + tick positions)
  3. page 18  Q17 graph (plot frame + best-fit line endpoints)
  4. page 22  Q19(a) FBD dot
  5. MCQ pages 2-7: where the printed content ends on the right inside each
     question block (to place side notes), plus box rect verification
  6. tail rows: x of the '=' span for each printed tail
"""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')

def spans(pno):
    out = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                out.append(sp)
    return out

print('--- 1. page 8 drawings (axes arrows) ---')
def pt2(v):
    return (round(v.x, 1), round(v.y, 1))
for dr in doc[7].get_drawings():
    r = dr['rect']
    if r.width > 100 or r.height > 100:      # long lines only
        print('  rect=%s items=%d' % ([round(v,1) for v in r], len(dr['items'])))
        for it in dr['items'][:6]:
            if it[0] == 'l':
                print('    line', pt2(it[1]), '->', pt2(it[2]))
            else:
                print('    ', it[0], it[1])

print('--- 2. page 10 drawings (R-x axes) ---')
for dr in doc[9].get_drawings():
    r = dr['rect']
    if r.width > 60 or r.height > 60:
        print('  rect=%s items=%d' % ([round(v,1) for v in r], len(dr['items'])))
        for it in dr['items'][:8]:
            if it[0] == 'l':
                print('    line', [round(v,1) for v in it[1]], '->', [round(v,1) for v in it[2]])
            else:
                print('    ', it[0], it[1])

print('--- 3. page 18 graph frame + line ---')
for dr in doc[17].get_drawings():
    r = dr['rect']
    if r.width > 150 and r.height > 150:
        print('  BIG rect=%s items=%d' % ([round(v,1) for v in r], len(dr['items'])))
    elif r.width > 80 or r.height > 80:
        pts = []
        for it in dr['items']:
            if it[0] == 'l':
                pts.append(([round(v,1) for v in it[1]], [round(v,1) for v in it[2]]))
        print('  rect=%s n_items=%d lines=%s' % ([round(v,1) for v in r], len(dr['items']), pts[:4]))

print('--- 4. page 22 small drawings (FBD dot) ---')
for dr in doc[21].get_drawings():
    r = dr['rect']
    if 5 <= r.width <= 20 and 5 <= r.height <= 20:
        print('  rect=%s type=%s fill=%s' % ([round(v,1) for v in r], dr['type'], dr.get('fill')))

print('--- 5. MCQ right-edge scan (x>405) per block ---')
BLOCKS = [
    (1, 0, 190, 290), (1, 1, 355, 450),           # page index, q, y0, y1
    (2, 2, 340, 440),
    (3, 3, 115, 210), (3, 4, 450, 545),
    (4, 5, 140, 300), (4, 6, 450, 545),
    (5, 7, 115, 280), (5, 8, 560, 655),
    (6, 9, 245, 340),
]
for pno, q, y0, y1 in BLOCKS:
    mx = 0
    for sp in spans(pno):
        bb = sp['bbox']
        if bb[1] >= y0 - 2 and bb[3] <= y1 + 2 and bb[0] > 405:
            mx = max(mx, bb[2])
    # also vector content
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if r.y0 >= y0 - 2 and r.y1 <= y1 + 2 and r.x0 > 405:
            mx = max(mx, r.x1)
    print('  Q%-2d page %d block y %d-%d: max right edge of x>405 content = %.1f' % (q+1, pno+1, y0, y1, mx))

print('--- 6. tail = spans ---')
TAILS = [(13, [616.17, 644.35]), (15, [539.61]), (16, [253.72, 691.56]), (18, [362.23]),
         (19, [522.14]), (20, [372.04]), (22, [529.68])]
for pno, ys in TAILS:
    for ty in ys:
        found = []
        for sp in spans(pno):
            if sp['text'].strip() == '=' and ty - 16 < sp['origin'][1] < ty + 6:
                found.append(round(sp['bbox'][2], 1))
        print('  page %d tail %.1f: = spans end at %s' % (pno + 1, ty, found))
