"""WPH02 June 2016 - check every ink line sits on a printed dotted row.

A printed dotted row is a printed text span made only of '.' characters
(the leader dots). An ink line is 'anchored' if its baseline (origin y)
is within 3 pt of some dotted-row baseline. Notes written between rows
are allowed but reported for review.
"""
import fitz

PDF = '/home/z/my-project/public/papers/wph02-2016-june-solved.pdf'
INK_FONT = 'LXGWWenKai'

doc = fitz.open(PDF)
for pg in doc:
    d = pg.get_text('dict')
    rows = []          # printed dotted-row baselines (x0, x1, y)
    ink_lines = {}     # y-origin -> concatenated ink text
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for ln in blk.get('lines', []):
            spans = ln['spans']
            if not spans:
                continue
            txt = ''.join(s['text'] for s in spans)
            fonts = {s.get('font', '') for s in spans}
            is_ink = any(INK_FONT in f for f in fonts)
            y = round(spans[0]['origin'][1], 1)
            x0 = min(s['bbox'][0] for s in spans)
            x1 = max(s['bbox'][2] for s in spans)
            if is_ink:
                ink_lines.setdefault(y, []).append((x0, txt))
            elif set(txt.strip()) == {'.'} and len(txt.strip()) >= 8:
                rows.append((x0, x1, y))
    if not ink_lines:
        continue
    print('--- page', pg.number + 1, ': dotted rows', len(rows))
    for y in sorted(ink_lines):
        parts = ink_lines[y]
        txt = ' '.join(p[1] for p in sorted(parts))[0:58]
        # nearest row
        best = min(rows, key=lambda r: abs(r[2] - y)) if rows else None
        if best is None:
            print('    y=%7.1f  NO ROWS ON PAGE  | %s' % (y, txt))
            continue
        dy = y - best[2]
        tag = 'OK ' if abs(dy) <= 3.0 else 'OFF'
        print('    y=%7.1f  %s dy=%+5.1f row_y=%7.1f | %s' % (y, tag, dy, best[2], txt))
