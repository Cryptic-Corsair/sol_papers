"""WPH02 June 2016 solved paper - geometric collision audit.

For every page: collect ink spans (LXGW WenKai fonts) and ink drawings,
collect printed text spans (all other fonts), then report any pair whose
rectangles intersect (with a small tolerance), plus ink lines that do not
sit on a printed dotted row.
"""
import fitz

PDF = '/home/z/my-project/public/papers/wph02-2016-june-solved.pdf'
INK_FONT = 'LXGWWenKai'

doc = fitz.open(PDF)

def rect_intersect(a, b, tol=0.5):
    return not (a.x1 - tol < b.x0 or b.x1 - tol < a.x0 or
                a.y1 - tol < b.y0 or b.y1 - tol < a.y0)

def span_rect(sp):
    x0, y0, x1, y1 = sp['bbox']
    return fitz.Rect(x0, y0, x1, y1)

total = 0
for pg in doc:
    d = pg.get_text('dict')
    ink_spans, print_spans = [], []
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                r = span_rect(sp)
                if sp.get('text', '').strip() == '':
                    continue
                if INK_FONT in sp.get('font', ''):
                    ink_spans.append((sp, r))
                else:
                    print_spans.append((sp, r))
    ink_draws = []
    for dr in pg.get_drawings():
        col = dr.get('color') or (0, 0, 0)
        if col and abs(col[0] - 0.078) < 0.06 and abs(col[2] - 0.522) < 0.08:
            ink_draws.append(fitz.Rect(dr['rect']))
    hits = []
    for sp, ir in ink_spans:
        for psp, pr in print_spans:
            if rect_intersect(ir, pr, tol=1.0):
                # ignore the printed dotted-row leader dots, they are text too
                ptxt = psp.get('text', '')
                if set(ptxt.strip()) <= set('. '):
                    continue
                hits.append(('TEXT', sp['text'][:44], round(ir.y0, 1),
                             ptxt[:44], round(pr.y0, 1)))
        for dr_rect in ink_draws:
            # ink drawing vs ink text: only flag if the drawing is a line/circle
            # crossing the text (underline is intentional: skip if drawing sits
            # just below the text baseline and matches its width)
            r = dr_rect
            if rect_intersect(ir, r, tol=0.6):
                if r.y0 - ir.y1 > -1.5 and r.y0 - ir.y1 < 3.5 and r.width > 0.8 * ir.width:
                    continue  # underline
                hits.append(('DRAW', sp['text'][:44], round(ir.y0, 1),
                             'draw %s' % (tuple(round(v, 1) for v in r)), ''))
    if hits:
        print('--- page', pg.number + 1, '---')
        for h in hits:
            print('   ', h)
        total += len(hits)
print('total collisions', total)
