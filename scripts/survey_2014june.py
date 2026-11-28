import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph01-2014-june-qp.pdf')

def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 250 else rows).append(
                        (round(s['origin'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1)))
    return sorted(rows), sorted(tails)

for p in range(9, 26):
    pg = doc[p]
    print(f'===== page {p+1} (idx {p}) =====')
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if not t:
                    continue
                x0, y0, x1, y1 = s['bbox']
                # question labels, mark totals, printed tails
                import re
                if (re.match(r'^(\d+ ?[a-z]?|\(a\)|\(b\)|\(c\)|\(i+v*\)|\(ii+\)|\*\w*?)', t) and len(t) < 60) \
                   or '=' in t and '.' in t or t.startswith('Total for') or t.startswith('TOTAL'):
                    print(f'  TXT y={y0:6.1f} x={x0:6.1f} {t[:64]!r}')
    r, tl = rows_of(p)
    print('  ROWS:', [f'{y}(x{x})' for y, x, x2 in r])
    print('  TAILS:', [f'{y}(x{x})' for y, x, x2 in tl])
