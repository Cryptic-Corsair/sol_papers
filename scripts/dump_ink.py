"""Dump every LXGW WenKai ink span of a solved paper, grouped per baseline.

Usage: python3 scripts/dump_ink.py <pdf> [--light-only|--main-only]
Prints one record per text run: page, baseline y, start x, size, M/L, text.
M = main ink (#142985 family), L = light ink (#7082bd family).
"""
import sys

import fitz

path = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else ''
doc = fitz.open(path)
MAIN, LIGHT = 0x142985, 0x7082bd
for pno, page in enumerate(doc, 1):
    rows = {}
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                f = s['font'].lower()
                if 'wk' not in f and 'wenkai' not in f:
                    continue
                if mode == '--light-only' and s['color'] != LIGHT:
                    continue
                if mode == '--main-only' and s['color'] != MAIN:
                    continue
                ox, oy = s['origin']
                key = round(oy, 1)
                rows.setdefault(key, []).append((ox, s['text'], s['size'], s['color'], s['font']))
    for oy in sorted(rows):
        spans = sorted(rows[oy])
        x0 = spans[0][0]
        size = spans[0][2]
        col = 'M' if spans[0][3] == MAIN else ('L' if spans[0][3] == LIGHT else str(spans[0][3]))
        nfont = 'R' if 'regular' in spans[0][4].lower() else 'M'
        txt = ''.join(t for _, t, _, _, _ in spans)
        print(f'p{pno:02d} y={oy:6.1f} x={x0:5.1f} sz={size:4.1f} {col}{nfont} | {txt}')
