"""Map each printed MCQ box on the MCQ pages of a WPH01 QP to the option letter
printed to its right; then check the Jan 2018 script crosses against the MS answers."""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2018-jan-qp.pdf'
SCRIPT_MCQ = [
    (1, 60.4, 290.4), (1, 60.4, 602.5),
    (2, 64.7, 218.5), (2, 64.7, 434.5), (2, 64.7, 578.5),
    (3, 60.4, 350.4), (3, 60.4, 614.5),
    (4, 64.7, 242.5), (4, 64.7, 470.5),
    (5, 60.4, 578.5),
]
ANSWERS = {1: 'D', 2: 'C', 3: 'D', 4: 'C', 5: 'A', 6: 'C', 7: 'B', 8: 'B', 9: 'C', 10: 'B'}

doc = fitz.open(QP)


def boxes_letters(page):
    """Return [(rect, letter, text_after)] for each small square box on the page."""
    out = []
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    for d in page.get_drawings():
        r = d['rect']
        if not (5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5):
            continue
        cy = (r.y0 + r.y1) / 2
        # nearest span vertically overlapping the box row, to the right of the box
        cand = [s for s in spans if s['bbox'][1] <= cy <= s['bbox'][3] and s['bbox'][0] > r.x1 - 1]
        cand.sort(key=lambda s: s['bbox'][0])
        letter = cand[0]['text'].strip() if cand else '?'
        txt = ''.join(s['text'] for s in cand[:4])[:45]
        out.append((fitz.Rect(r), letter, txt))
    return sorted(out, key=lambda t: t[0].y0)


print('=== all boxes per MCQ page (Jan 2018) ===')
for pno in range(1, 6):
    print(f'-- page {pno+1}')
    for r, letter, txt in boxes_letters(doc[pno]):
        print(f'   y0={r.y0:6.1f} letter={letter!r:6s} text={txt!r}')

print('\n=== script crosses vs option letters ===')
for pno, bx, by in SCRIPT_MCQ:
    cx, cy = bx + 3.15, by + 3.15
    for r, letter, txt in boxes_letters(doc[pno]):
        if r.x0 - 2 <= cx <= r.x1 + 2 and r.y0 - 2 <= cy <= r.y1 + 2:
            print(f'cross page {pno+1} y={by} -> box letter {letter!r} text {txt!r}')
