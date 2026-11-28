"""Dump all text spans on MCQ pages 2-5 for note placement planning."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph12-2020-jan-qp.pdf')
for pno in range(1, 5):
    print('===== PAGE %d =====' % (pno + 1))
    items = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                if t:
                    items.append((sp['bbox'][1], sp['bbox'][0], sp['bbox'][2], sp['bbox'][3], t))
    for y0, x0, x1, y1, t in sorted(items):
        print('  y%6.1f-%6.1f x%6.1f..%6.1f  %r' % (y0, y1, x0, x1, t[:64]))
