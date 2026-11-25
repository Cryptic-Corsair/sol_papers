"""Dump the printed (non-ink) text of a solved paper, page by page.

Usage: python3 scripts/dump_qp_text.py <pdf>
Prints line-level printed text with y/x so question stems and answer grids
can be located. Wenkai ink spans are excluded.
"""
import sys

import fitz

doc = fitz.open(sys.argv[1])
for pno, page in enumerate(doc, 1):
    items = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans']
                          if 'wenkai' not in s['font'].lower() and 'wk' not in s['font'].lower())
            if txt.strip():
                items.append((round(l['bbox'][1]), round(l['bbox'][0]), txt))
    items.sort()
    print(f'===== PAGE {pno} =====')
    for y, x, t in items:
        print(f'{y:4d} {x:4d} {t}')
