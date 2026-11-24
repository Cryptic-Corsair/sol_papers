"""Measure MCQ note space: option text extents, Total lines, tables, diagrams."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph01-2015-jan-qp.pdf')

for p in range(1, 6):
    page = doc[p]
    print(f'== page {p+1} ==')
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                y = round(s['origin'][1], 1)
                x0, x1 = round(s['bbox'][0], 1), round(s['bbox'][2], 1)
                if 'Total for Question' in t:
                    print(f'  TOTAL y={y} x0={x0} {t[:40]!r}')
                elif t and y < 780 and s['origin'][0] > 95 and y > 120:
                    # option body text (right of letters)
                    print(f'  txt y={y} x0={x0} x1={x1} {t[:52]!r}')
