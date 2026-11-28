"""Dump text span bboxes for MCQ pages to place notes safely."""
import fitz

QP = '/home/z/my-project/work/sources/wph02-2016-june-qp.pdf'
doc = fitz.open(QP)

for pno in (1, 2, 3, 4):
    print(f'===== page {pno+1} (idx {pno}) =====')
    spans = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                if not t:
                    continue
                x0, y0, x1, y1 = sp['bbox']
                spans.append((round(y0, 1), round(x0, 1), round(x1, 1), t[:64]))
    for y0, x0, x1, t in sorted(spans):
        print(f'  y{y0:>6} x{x0:>6}-{x1:>6}  {t}')
