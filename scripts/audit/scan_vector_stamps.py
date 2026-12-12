"""Detect URL stamps drawn as vector outlines (the class that text and
image scans cannot see).

Incident (2026-11-29). Files sourced from papers.xtremepape.rs carried
https://xtremepape.rs/ on every page as light grey stroked outlines near
the bottom left corner. No text layer, no image object, so
scan_watermark_remnants.py and audit_library_stamps.py both passed while
the stamp stayed visible in every rendered page. Found by eye, swept with
this signature, removed by scripts/fix_xtreme_vector_stamp.py.

Signature. In the top 55 pt or bottom 45 pt band of any page, a drawing
is flagged when either holds:

  a. its stroke is uniform light grey (every channel between 0.72 and
     0.88, channel spread at most 0.03). Original Pearson band content is
     black or dark grey strokes, never this light grey.
  b. it has 60 or more path items inside a rect smaller than 300 x 25 pt.
     Known original band content stays under 60 items per cluster (the
     outlined Pearson wordmark footer peaks at 32, outlined header
     letterforms peak at 23 per letter).

Any flag is a failure. Zero findings is the pass state.

Usage:
    python3 scripts/scan_vector_stamps.py                 # default sweep
    python3 scripts/scan_vector_stamps.py FILE [FILE ...]
"""

import fitz
import glob
import os
import sys

ROOT = '/home/z/my-project'

BAND_TOP = 55.0
BAND_BOTTOM = 45.0
GREY_LO, GREY_HI = 0.72, 0.88
GREY_SPREAD = 0.03
MANY_ITEMS = 60
SMALL_W, SMALL_H = 300.0, 25.0


def default_targets():
    t = sorted(glob.glob(os.path.join(ROOT, 'public/papers/*.pdf')))
    t += sorted(glob.glob(os.path.join(ROOT, 'work/qp-archive/*/*.pdf')))
    t += sorted(glob.glob(os.path.join(ROOT, 'download/*-solved.pdf')))
    t += sorted(glob.glob(os.path.join(ROOT, 'download/*-qp-archive/*.pdf')))
    return sorted(set(t))


def flags(path):
    out = []
    doc = fitz.open(path)
    for pno, page in enumerate(doc):
        h = page.rect.height
        for d in page.get_drawings():
            r = d['rect']
            near = r.y0 < BAND_TOP or r.y1 > h - BAND_BOTTOM
            if not near:
                continue
            col = d.get('color')
            grey = (col is not None
                    and all(GREY_LO <= c <= GREY_HI for c in col)
                    and (max(col) - min(col)) <= GREY_SPREAD)
            many = len(d['items']) >= MANY_ITEMS and (r.x1 - r.x0) < SMALL_W \
                and (r.y1 - r.y0) < SMALL_H
            if grey or many:
                out.append((pno + 1, f"({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f})",
                            len(d['items']),
                            'grey' if grey else 'many-items',
                            None if col is None else f"{col[0]:.2f}"))
    doc.close()
    return out


def main():
    files = sys.argv[1:] or [os.path.relpath(f, ROOT) for f in default_targets()]
    total = 0
    for f in files:
        path = f if os.path.isabs(f) else os.path.join(ROOT, f)
        if not os.path.exists(path):
            print(f"MISSING {f}")
            total += 1
            continue
        fl = flags(path)
        if fl:
            total += len(fl)
            print(f"STAMP FLAGS {f}")
            for x in fl[:8]:
                print(f"   p{x[0]} rect={x[1]} items={x[2]} why={x[3]} colour={x[4]}")
    print(f"scanned {len(files)} files, {total} vector stamp findings")
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
