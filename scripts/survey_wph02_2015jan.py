#!/usr/bin/env python3
"""Survey WPH02/01 January 2015 (P45036A) QP geometry for ink placement.

Dumps, per page: dotted answer-row y positions, MCQ tick-box squares,
printed '=' tail spans, and question labels.
"""
import fitz
import sys

SRC = '/home/z/my-project/work/sources/wph02-2015-jan-qp.pdf'
doc = fitz.open(SRC)

def rows_of(page):
    rows, tails = [], []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    rows.append(round(s['origin'][1], 1))
                if ('=' in t and len(t) < 60 and s['bbox'][0] > 250
                        and ('= .' in t or t.strip().endswith('='))):
                    tails.append((round(s['origin'][1], 1), round(s['bbox'][2], 1), t[:40]))
    return sorted(rows), sorted(tails)

def boxes_of(page):
    out = []
    for d in page.get_drawings():
        r = d['rect']
        w, h = r.width, r.height
        if 7 <= w <= 14 and 7 <= h <= 14 and abs(w - h) < 2.5:
            out.append((round(r.x0, 1), round(r.y0, 1)))
    return sorted(out, key=lambda t: (t[0], t[1]))

def labels_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t and (t[:2] in ('11', '12', '13', '14', '15', '16', '17',
                                    '18', '19')
                          or t.startswith('(a') or t.startswith('(b')
                          or t.startswith('(c') or t.startswith('(i')
                          or t.startswith('(ii') or t.startswith('(iii')
                          or t.startswith('(iv') or t.startswith('(v')
                          or 'Total for Question' in t
                          or t in ('SECTION B', 'SECTION A', 'BLANK PAGE')):
                    out.append((round(s['origin'][1], 1), t[:60]))
    return sorted(out)

pages = [int(p) - 1 for p in sys.argv[1:]] if len(sys.argv) > 1 else range(len(doc))
for p in pages:
    page = doc[p]
    rows, tails = rows_of(page)
    bx = boxes_of(page)
    lab = labels_of(page)
    print(f'===== page {p+1} =====')
    if lab:
        print(' labels:', lab[:16])
    if rows:
        print(' rows  :', rows)
    if tails:
        print(' tails :', tails)
    if bx:
        print(' boxes :', bx)
