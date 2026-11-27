"""Measure widest text extents in MCQ option bands on pages 2-5."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph12-2020-jan-qp.pdf')

def spans(pno):
    out = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if sp['text'].strip():
                    out.append((sp['bbox'], sp['text'].strip()[:44]))
    return out

# (page, q, tops)
CASES = [
    (1, 1, [218.4, 254.4, 290.4, 326.4]),
    (1, 2, [410.4, 434.4, 458.4, 482.4]),
    (1, 3, [614.4, 638.4, 662.4, 686.4]),
    (2, 4, [326.4, 350.5, 374.5, 398.5]),
    (2, 5, [542.5, 590.5, 638.5, 686.5]),
    (3, 6, [110.4, 134.4, 170.4, 206.4]),
    (3, 7, [542.4, 566.4, 590.4, 614.4]),
    (4, 8, [110.4, 134.4, 158.4, 182.4]),
    (4, 9, [326.4, 350.5, 374.5, 398.5]),
    (4, 10, [482.5, 506.5, 530.5, 554.5]),
]
for pno, q, tops in CASES:
    band_top = tops[0] - 16
    band_bot = tops[3] + 24
    maxx = 0
    widest = ''
    for bbox, txt in spans(pno):
        x0, y0, x1, y1 = bbox
        if y1 > band_top and y0 < band_bot:
            if x1 > maxx and not txt.startswith('(Total'):
                maxx = x1
                widest = txt
    print('p%d Q%-2d band %.0f..%.0f  max x1 = %.1f  %r' % (pno + 1, q, band_top, band_bot, maxx, widest))
