"""Surgical removal of the XtremePapers vector URL stamp.

Incident (found 2026-11-29). The files that came from papers.xtremepape.rs
carry the URL https://xtremepape.rs/ drawn on every page as light grey
vector outlines near the bottom left corner. The stamp has NO text layer
(the letters are paths, not glyphs) and NO image object, so every text
and image scan in the QA chain passed while the stamp stayed visible on
rendered pages. Found by eye on wph02-2018-jan-solved.pdf page 1, then
swept library wide with a vector item count signature.

Stamp signature (all conditions must hold, else the path cluster is not
the stamp):

  - stroke colour within 0.02 of grey (0.8007, 0.8008, 0.8007)
  - 200 or more path items in one drawing
  - rect width < 200 pt and height < 20 pt
  - rect in the bottom 60 pt of the page

Removal. One redaction annotation per affected page over the union of the
matching rects, padded 1.5 pt, applied with

    text=fitz.PDF_REDACT_TEXT_NONE
    images=fitz.PDF_REDACT_IMAGE_NONE
    graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED
    fill=False

no glyph can be deleted and no image can be deleted by construction, and
nothing is painted over the area. REMOVE_IF_TOUCHED is required because
REMOVE_IF_COVERED does not fire on this stamp (its coverage test never
sees the 252 stroked subpaths as covered, measured on PyMuPDF 1.26.7).
Before touching a page the script asserts that the ONLY vector drawings
intersecting the padded rect are the stamp clusters themselves, so no
original Pearson path can be caught by the touched rule. The original
Pearson corner crop marks and the footer text sit outside the rect and
survive.

Proof, per file, printed at the end:

  1. word stream before == word stream after, matched word by word in
     reading order, same count, same text tokens, every coordinate delta
     within 0.1 pt. PyMuPDF rewrites glyph positions with a rounding
     drift of about 0.01 pt when it regenerates a content stream, which
     is invisible on render and must not fail the proof, but any real
     drop, add or move of a word does fail it.
  2. number of stamp clusters removed per page, zero signature hits after
  3. pixel proof: the page renders before and after differ only inside
     the padded stamp rects (numpy bounding box of changed pixels must
     fall inside the union rect on every page that had the stamp)
  4. atomic save: <file>.tmp then os.replace, backup kept in work/backup/

Usage:
    python3 scripts/fix_xtreme_vector_stamp.py            # fixed file list
    python3 scripts/fix_xtreme_vector_stamp.py FILE ...   # explicit files
"""

import fitz
import numpy as np
import os
import shutil
import sys

ROOT = '/home/z/my-project'

DEFAULT_FILES = [
    'public/papers/wph01-2014-jan-solved.pdf',
    'public/papers/wph02-2018-jan-solved.pdf',
    'work/qp-archive/wph02/wph02-2014-jan.pdf',
    'work/qp-archive/wph02/wph02-2015-jan.pdf',
    'work/qp-archive/wph02/wph02-2015-june.pdf',
    'work/qp-archive/wph02/wph02-2016-jan.pdf',
    'work/qp-archive/wph02/wph02-2017-oct.pdf',
    'work/qp-archive/wph02/wph02-2018-jan.pdf',
    'work/qp-archive/wph02/wph02-2018-june.pdf',
    'work/qp-archive/wph02/wph02-2019-june.pdf',
    'download/wph01-2014-jan-solved.pdf',
    'download/wph02-2018-jan-solved.pdf',
    'download/wph02-qp-archive/wph02-2014-jan.pdf',
    'download/wph02-qp-archive/wph02-2015-jan.pdf',
    'download/wph02-qp-archive/wph02-2015-june.pdf',
    'download/wph02-qp-archive/wph02-2016-jan.pdf',
    'download/wph02-qp-archive/wph02-2017-oct.pdf',
    'download/wph02-qp-archive/wph02-2018-jan.pdf',
    'download/wph02-qp-archive/wph02-2018-june.pdf',
    'download/wph02-qp-archive/wph02-2019-june.pdf',
]

PAD = 1.5
GREY = (0.800701916217804, 0.8008087277412415, 0.800671398639679)
MIN_ITEMS = 200
ZOOM = 1.4


def is_stamp(d, page_h):
    r = d['rect']
    col = d.get('color')
    if col is None:
        return False
    if any(abs(col[i] - GREY[i]) > 0.02 for i in range(3)):
        return False
    if len(d['items']) < MIN_ITEMS:
        return False
    if (r.x1 - r.x0) >= 200 or (r.y1 - r.y0) >= 20:
        return False
    if r.y1 < page_h - 60:
        return False
    return True


def stamp_rects(page):
    h = page.rect.height
    ds = [d for d in page.get_drawings() if is_stamp(d, h)]
    if not ds:
        return []
    rs = [d['rect'] for d in ds]
    u = fitz.Rect(rs[0])
    for r in rs[1:]:
        u |= r
    padded = fitz.Rect(u.x0 - PAD, u.y0 - PAD, u.x1 + PAD, u.y1 + PAD)
    others = [d for d in page.get_drawings()
              if d not in ds and fitz.Rect(d['rect']).intersects(padded)]
    assert not others, f"collateral drawings in redact rect: {others[:3]}"
    return [padded], len(ds)


def render(page):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), colorspace=fitz.csRGB, alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)


def fix(path):
    print(f"== {path} ==")
    path = os.path.join(ROOT, path)
    assert os.path.exists(path), path
    doc = fitz.open(path)

    plan = []  # (pno, rect, n_clusters)
    for pno, page in enumerate(doc):
        got = stamp_rects(page)
        if got:
            rects, n = got
            plan.append((pno, rects[0], n))
    if not plan:
        print("   no stamp found, nothing to do")
        doc.close()
        return True

    def wkey(page):
        return [(w[4], w[0], w[1], w[2], w[3]) for w in page.get_text("words")]

    before_words = [wkey(page) for page in doc]
    before_pix = {pno: render(doc[pno]) for pno, _, _ in plan}

    for pno, rect, n in plan:
        doc[pno].add_redact_annot(rect, fill=False)
        doc[pno].apply_redactions(
            images=fitz.PDF_REDACT_IMAGE_NONE,
            graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
            text=fitz.PDF_REDACT_TEXT_NONE,
        )
        print(f"   p{pno+1}: removed {n} stamp cluster(s), rect {rect}")

    # proof 1: word streams identical, position drift tolerated to 0.1 pt
    after_words = [wkey(page) for page in doc]
    words_same = True
    for p in range(doc.page_count):
        b, a = before_words[p], after_words[p]
        if len(b) != len(a) or [w[0] for w in b] != [w[0] for w in a]:
            print(f"   p{p+1}: WORD CONTENT CHANGED ({len(b)} -> {len(a)} words)")
            words_same = False
            continue
        for (tb, x0b, y0b, x1b, y1b), (ta, x0a, y0a, x1a, y1a) in zip(b, a):
            if max(abs(x0a - x0b), abs(y0a - y0b), abs(x1a - x1b), abs(y1a - y1b)) > 0.1:
                print(f"   p{p+1}: word '{tb}' moved more than 0.1 pt")
                words_same = False
                break
    print(f"   word streams identical: {words_same}")

    # proof 2: no signature left anywhere
    left = 0
    for page in doc:
        h = page.rect.height
        left += sum(1 for d in page.get_drawings() if is_stamp(d, h))
    print(f"   stamp signature hits after: {left}")

    # proof 3: pixels changed only inside the padded rects
    px_ok = True
    for pno, rect, _ in plan:
        after = render(doc[pno])
        diff = np.any(before_pix[pno] != after, axis=2)
        ys, xs = np.where(diff)
        if len(ys) == 0:
            print(f"   p{pno+1}: pixel diff empty (stamp was invisible on render)")
            continue
        x0, x1 = rect.x0 * ZOOM, rect.x1 * ZOOM
        y0, y1 = rect.y0 * ZOOM, rect.y1 * ZOOM
        in_rect = (xs.min() >= x0 - 2 and xs.max() <= x1 + 2
                   and ys.min() >= y0 - 2 and ys.max() <= y1 + 2)
        print(f"   p{pno+1}: changed pixel bbox x[{xs.min()}..{xs.max()}] "
              f"y[{ys.min()}..{ys.max()}] inside rect x[{x0:.0f}..{x1:.0f}] "
              f"y[{y0:.0f}..{y1:.0f}] -> {in_rect}")
        px_ok = px_ok and in_rect

    ok = words_same and left == 0 and px_ok
    if not ok:
        print("   PROOF FAILED, file left untouched")
        doc.close()
        return False

    backup = os.path.join(ROOT, 'work/backup', os.path.basename(path))
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    if not os.path.exists(backup):
        shutil.copy2(path, backup)
    tmp = path + '.tmp'
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    os.replace(tmp, path)
    print("   saved atomically, backup in work/backup/")
    return True


def main():
    files = sys.argv[1:] or DEFAULT_FILES
    bad = [f for f in files if not fix(f)]
    print()
    if bad:
        print("FAILED files:", *bad, sep='\n  ')
        sys.exit(1)
    print(f"all {len(files)} files cleaned and proven")


if __name__ == '__main__':
    main()
