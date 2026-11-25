"""Dump June 2018 MCQ option boxes: rect, option letter, option text extent."""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2018-june-qp.pdf'
doc = fitz.open(QP)


def boxes_and_letters(page):
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    out = []
    for d in page.get_drawings():
        r = d['rect']
        if not (5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5):
            continue
        cy = (r.y0 + r.y1) / 2
        cand = [s for s in spans if s['bbox'][1] <= cy <= s['bbox'][3] and s['bbox'][0] > r.x1 - 1]
        cand.sort(key=lambda s: s['bbox'][0])
        if not cand:
            continue
        letter = cand[0]['text'].strip()
        # extent of printed text on this row (option text), excluding DO NOT WRITE
        row = [s for s in spans if s['bbox'][1] <= cy + 3 and s['bbox'][3] >= cy - 3
               and s['bbox'][0] > r.x0 and 'DO NOT' not in s['text']]
        row.sort(key=lambda s: s['bbox'][0])
        txt = ''.join(s['text'] for s in row[:6])[:60]
        x1 = max((s['bbox'][2] for s in row[:6]), default=0)
        out.append((fitz.Rect(r), letter, round(x1, 1), txt))
    return sorted(out, key=lambda t: t[0].y0)


for pno in range(1, 6):
    print(f'-- page {pno+1}')
    for r, letter, x1, txt in boxes_and_letters(doc[pno]):
        print(f'   box x0={r.x0:6.1f} y0={r.y0:6.1f} centre=({(r.x0+r.x1)/2:.2f},{(r.y0+r.y1)/2:.2f}) '
              f'letter={letter!r:5s} row_text_end={x1:6.1f} {txt!r}')
