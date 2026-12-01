"""Dump text span layout of MCQ pages (2-6) for note placement planning."""
import fitz

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2015-june.pdf'
doc = fitz.open(SRC)
for pno in (1, 2, 3, 4, 5):
    page = doc[pno]
    print(f'===== page {pno+1} (idx {pno}) =====')
    lines = {}
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                if not t:
                    continue
                y = round(sp['origin'][1], 1)
                lines.setdefault(y, []).append((round(sp['bbox'][0], 1),
                                                round(sp['bbox'][2], 1), t[:40]))
    for y in sorted(lines):
        segs = sorted(lines[y])
        left = segs[0][0]
        right = max(s[1] for s in segs)
        txt = ' | '.join(f'{s[0]}-{s[1]}:{s[2]}' for s in segs[:6])
        print(f'  y={y:7.1f} x[{left:6.1f}..{right:6.1f}]  {txt[:150]}')
doc.close()
