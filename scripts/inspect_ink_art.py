"""List vector drawings whose stroke color matches the answer ink colors.

Usage: python3 scripts/inspect_ink_art.py <pdf>
Prints page, color, stroke width, bbox and item summary for every drawing
that is NOT black/gray printed QP art, so old answer artwork can be audited.
"""
import sys

import fitz

INK = (0.078, 0.161, 0.522)
LIGHT = (0.439, 0.510, 0.741)

def near(c, ref, tol=0.05):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, ref))

doc = fitz.open(sys.argv[1])
for pno, page in enumerate(doc, 1):
    for d in page.get_drawings():
        col = d.get('color')
        fill = d.get('fill')
        if near(col, INK) or near(col, LIGHT) or near(fill, INK) or near(fill, LIGHT):
            kinds = [it[0] for it in d['items']]
            r = d['rect']
            w = d.get('width')
            print(f"p{pno:02d} {'L' if near(col, LIGHT) or near(fill, LIGHT) else 'M'} "
                  f"w={w} rect=({r.x0:.0f},{r.y0:.0f},{r.x1:.0f},{r.y1:.0f}) items={kinds}")
