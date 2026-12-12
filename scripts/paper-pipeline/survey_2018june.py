"""Survey June 2018 WPH01 QP geometry:
- dotted answer rows (text spans made of dots) per page
- printed MCQ option boxes with the option letter to their right
- figure geometry: v-t graph grid (p9), sketch axes (p16), flow diagrams (p18),
  free-body dot (p12), path lines (p12)
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2018-june-qp.pdf'
doc = fitz.open(QP)


def dot_rows(pno):
    """Rows of dotted answer lines: spans whose text is only dots, grouped by y."""
    page = doc[pno]
    rows = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if len(t) >= 6 and set(t) <= {'.'}:
                    rows.append((round(s['bbox'][1], 1), round(s['bbox'][3], 1),
                                 round(s['bbox'][0], 1), round(s['bbox'][2], 1), len(t)))
    # merge spans on same baseline
    rows.sort()
    merged = []
    for y0, y1, x0, x1, n in rows:
        if merged and abs(merged[-1][0] - y0) < 2.5:
            m = merged[-1]
            merged[-1] = (m[0], max(m[1], y1), min(m[2], x0), max(m[3], x1), m[4] + n)
        else:
            merged.append((y0, y1, x0, x1, n))
    return merged


def tail_rows(pno):
    """Rows like 'v = ....... ' (label then dots): find dotted span + preceding label."""
    page = doc[pno]
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    out = []
    for s in spans:
        t = s['text'].strip()
        if len(t) >= 4 and set(t) <= {'.'}:
            # look left for a label ending with '='
            lefts = [u for u in spans if u['bbox'][1] <= s['bbox'][3] and u['bbox'][3] >= s['bbox'][1]
                     and 0 < s['bbox'][0] - u['bbox'][2] < 25 and u is not s]
            lefts.sort(key=lambda u: -u['bbox'][2])
            lab = lefts[0]['text'].strip() if lefts else ''
            out.append((round(s['bbox'][1], 1), lab, round(s['bbox'][0], 1)))
    return out


for pno in range(1, 23):
    rows = dot_rows(pno)
    if not rows:
        continue
    print(f'== page {pno+1}')
    for y0, y1, x0, x1, n in rows:
        print(f'   dotrow y_top={y0:7.1f} y_bot={y1:7.1f} x {x0:6.1f}-{x1:6.1f} ({n} dots)')
    for y, lab, x in tail_rows(pno):
        print(f'   tail at y_top={y}  label={lab!r} dots_x0={x}')
