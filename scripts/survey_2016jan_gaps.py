"""Free-space survey for side-note placement on MCQ pages 3, 4, 5 (1-based)."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph01-2016-jan-qp.pdf')

BANDS = [
    (2, 395, 480),   # page 3, after Q4 table, before/into Q5 text
    (2, 615, 700),   # page 3, below Q5 options
    (3, 255, 310),   # page 4, right of Q6 options A/B rows
    (3, 590, 700),   # page 4, below Q6 options / above Q7
    (4, 495, 580),   # page 5, below Q8 options
    (4, 650, 720),   # page 5, below Q9 options
]
for pno, y0, y1 in BANDS:
    print(f'--- page {pno+1} band y {y0}-{y1} ---')
    items = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if y0 <= s['origin'][1] <= y1:
                    items.append((round(s['origin'][1], 1), round(s['bbox'][0]), round(s['bbox'][2]), s['text'][:52]))
    for it in sorted(items):
        print(f'   y={it[0]} x={it[1]}-{it[2]} {it[3]!r}')
