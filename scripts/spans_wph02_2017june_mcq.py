"""Print text span extents on MCQ pages of WPH02 June 2017 QP to place notes."""
import fitz

SRC = 'work/sources/wph02-2017-june-qp.pdf'
doc = fitz.open(SRC)
for pno in (1, 2, 3, 4, 5):
    page = doc[pno]
    print('=' * 66)
    print('PAGE', pno + 1)
    spans = []
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                if not t:
                    continue
                b = sp['bbox']
                spans.append((round(b[1], 1), round(b[0], 1), round(b[2], 1),
                              round(b[3], 1), t[:58]))
    spans.sort()
    for y0, x0, x1, y1, t in spans:
        print('  y %6.1f-%6.1f  x %5.1f-%5.1f  %s' % (y0, y1, x0, x1, t))
doc.close()
