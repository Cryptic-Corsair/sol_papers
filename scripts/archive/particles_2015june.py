"""Fit the Q12(a) sine curve phase/wavelength to the printed particle rows.

Extracts the two dot rows (before / as wave passes), computes the local
spacing profile of the 'as wave passes' row, finds compression and
rarefaction centres, and reports the dominant wavelength and phase so the
drawn displacement curve can be aligned with the printed particle diagram.
"""
import fitz
import numpy as np

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2015-june.pdf'
doc = fitz.open(SRC)
page = doc[7]  # page 8, Q12

rows = {}
for dr in page.get_drawings():
    r = dr['rect']
    n = len(dr.get('items', []))
    kinds = ''.join(it[0] for it in dr.get('items', []))
    # dots are drawn as 4 bezier curves, ~3.8 x 3.8
    if n == 4 and kinds == 'cccc' and r.width < 5 and r.height < 5:
        cy = round((r.y0 + r.y1) / 2, 1)
        rows.setdefault(cy, []).append((r.x0 + r.x1) / 2)

for cy, xs in sorted(rows.items()):
    xs = sorted(xs)
    print(f'row y={cy}: {len(xs)} dots')
    print('  centers:', [round(x, 1) for x in xs])
    d = np.diff(xs)
    print('  spacings:', [round(v, 2) for v in d])
    print('  mean spacing %.2f  min %.2f  max %.2f' % (d.mean(), d.min(), d.max()))

# axes
for dr in page.get_drawings():
    r = dr['rect']
    if r.y0 > 240 and r.y1 < 360 and r.width > 300 and r.height < 2:
        print('x-axis drawing:', dr['rect'], [it[0] for it in dr['items']][:4],
              [(round(it[1].x,1), round(it[1].y,1), round(it[2].x,1), round(it[2].y,1))
               for it in dr['items'] if it[0] == 'l'])
    if r.x0 > 60 and r.x1 < 80 and r.height > 80:
        print('y-axis drawing:', dr['rect'], [(round(it[1].x,1), round(it[1].y,1), round(it[2].x,1), round(it[2].y,1))
               for it in dr['items'] if it[0] == 'l'])
doc.close()
