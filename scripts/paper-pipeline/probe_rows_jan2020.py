"""Probe the WPH11 Jan 2020 QP: all dotted rows, tails, and printed text near rows."""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'
doc = fitz.open(SRC)

def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

for pno in [7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]:
    pg = doc[pno]
    rows = []
    others = []
    for blk in pg.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                y = sp['origin'][1]
                if is_dots(sp['text']):
                    rows.append(round(y, 2))
                elif sp['text'].strip():
                    others.append((round(y, 1), round(sp['bbox'][0], 0), sp['text'][:60]))
    rows = sorted(set(rows))
    print('=== page %d (0-based %d) ===' % (pno + 1, pno))
    print('  rows:', rows)
    below = [o for o in others if rows and o[0] > max(rows) - 5]
    print('  text below last row:', below[:6])
    # printed text between first and last row (to spot blocked gaps)
    if rows:
        lo, hi = min(rows), max(rows)
        mid = sorted(set(o for o in others if lo < o[0] < hi))
        print('  text between rows:')
        for o in mid[:20]:
            print('    y=%s x=%s %r' % o)
