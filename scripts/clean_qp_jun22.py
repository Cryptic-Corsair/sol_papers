"""Cover the reseller corner stamps on the June 2022 PMT copy of the QP,
leaving the clean Pearson print (P70968A) as the base layer.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-june-qp-pmt.pdf'
OUT = '/home/z/my-project/work/sources/wph11-2022-june-qp.pdf'

doc = fitz.open(SRC)
n = 0
for page in doc:
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip() == 'PMT':
                    r = fitz.Rect(s['bbox'])
                    page.draw_rect(fitz.Rect(r.x0 - 3, r.y0 - 2, r.x1 + 2, r.y1 + 2),
                                   color=None, fill=(1, 1, 1))
                    n += 1
doc.save(OUT, garbage=3, deflate=True)
print('covered', n, 'stamps ->', OUT)
