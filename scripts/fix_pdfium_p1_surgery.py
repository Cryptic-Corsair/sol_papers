"""Repair the PDFium front-page breakage introduced by the 2026-11-29 vector
stamp redaction.

Incident. fix_xtreme_vector_stamp.py removed the XtremePapers vector URL
stamp with add_redact_annot + apply_redactions, which makes PyMuPDF rebuild
every touched page content stream. The rebuilt page-1 stream paints text in
MuPDF and poppler but PDFium (the engine in Chrome, Edge, Android and the
source of most real-world readers) refuses to paint the page-1 text at all,
so the cover looked "blank and erased". Ratio sweep at the time of writing:
exactly 8 files affected, page 1 only, pdfium/mupdf ink ratio 0.28 versus
1.06-1.08 for every healthy page.

Root cause, isolated by experiment: swapping ONLY the page-1 content stream
of a broken file for the pre-repair backup stream bytes restores PDFium
(ratio 1.07). Fonts, xrefs and every other object are innocent; the fault is
inside the redaction-rebuilt stream. Re-saving the backup with garbage=3
does not break PDFium, so the save step is innocent too.

Fix. Never touch the redaction-rebuilt streams. Rebuild from the pre-repair
backups in work/backup/ (PDFium-healthy, stamp present) and delete the stamp
operator span surgically from the raw stream bytes:

    /Rxx gs  10 w  10 M  0.800781 G  <252 subpath outlines>  S

The span starts at the ExtGState setting the stamp graphics state and ends
at the stroke paint op. q/Q nesting is balanced before and after (the
enclosing q/Q pair stays). Every other byte of every stream is identical to
the backup. For wph02-2018-june-solved.pdf, which has no backup (built after
the redaction), the page-1 base stream is replaced with the fixed backup QP
page-1 stream; the rest of its pages are PDFium-healthy and stay untouched.

Proofs per touched page (hard asserts):
  1. word stream before == after, coordinates within 0.1 pt
  2. zero stamp-signature drawing clusters after removal
  3. pixel render diff confined to the padded stamp rect
  4. q/Q operator balance unchanged
  5. pdfium ink ratio >= 0.85 on every page with real ink
Then atomic save (garbage=0, deflate), chmod 644, mirrors byte-copied.

Usage: python3 scripts/fix_pdfium_p1_surgery.py
"""

import hashlib
import os
import re
import shutil
import sys

import fitz
import numpy as np
import pypdfium2 as pdfium

ROOT = '/home/z/my-project'
ZOOM = 1.4
PAD = 2.0

# target <- source to rebuild from (pre-repair backup, stamp present)
REBUILD = [
    ('work/qp-archive/wph02/wph02-2018-june.pdf', 'work/backup/wph02-2018-june.pdf'),
    ('work/qp-archive/wph02/wph02-2018-jan.pdf', 'work/backup/wph02-2018-jan.pdf'),
    ('public/papers/wph02-2018-jan-solved.pdf', 'work/backup/wph02-2018-jan-solved.pdf'),
]
# target gets its page-1 base stream replaced by the fixed backup QP stream
SWAP_P1 = [
    ('public/papers/wph02-2018-june-solved.pdf', 'work/backup/wph02-2018-june.pdf'),
]
# byte-exact mirrors, refreshed after their source is fixed
MIRRORS = [
    ('download/wph02-qp-archive/wph02-2018-jan.pdf', 'work/qp-archive/wph02/wph02-2018-jan.pdf'),
    ('download/wph02-qp-archive/wph02-2018-june.pdf', 'work/qp-archive/wph02/wph02-2018-june.pdf'),
    ('download/wph02-2018-jan-solved.pdf', 'public/papers/wph02-2018-jan-solved.pdf'),
    ('download/wph02-2018-june-solved.pdf', 'public/papers/wph02-2018-june-solved.pdf'),
]

ANCHOR_RE = re.compile(r'/R\d+ gs\s+10 w\s+10 M\s+0\.800781 G')
TOKEN_RE = re.compile(
    r"""(?P<hex><[0-9A-Fa-f\s]*>)
      | (?P<str>\((?:\\.|[^\\()])*\))
      | (?P<name>/[^\s/<>\[\](){}]*)
      | (?P<num>[-+]?[\d.]+)
      | (?P<op>[A-Za-z'"*]+)
      | (?P<delim>[\[\]<>{}/])
    """,
    re.X,
)
PATH_OPS = {'m', 'l', 'c', 'v', 'y', 'h', 're'}
STROKE_PAINT_OPS = {'S', 's'}


def is_stamp(d, page_h):
    r = d['rect']
    col = d.get('color')
    if col is None:
        return False
    if any(abs(col[i] - 0.8007) > 0.02 for i in range(3)):
        return False
    if len(d['items']) < 200:
        return False
    if (r.x1 - r.x0) >= 200 or (r.y1 - r.y0) >= 20:
        return False
    if r.y1 < page_h - 60:
        return False
    return True


def stamp_clusters(page):
    h = page.rect.height
    return [d['rect'] for d in page.get_drawings() if is_stamp(d, h)]


def find_spans(stream):
    """Byte spans (start, end) of every stamp operator run in one stream.

    The stamp is a light grey stroked outline run (the URL letterforms).
    It always paints with a grey stroke colour 0.800781 G but the state ops
    before it vary between pages (10 w 10 M present or absent, optional
    /Rxx gs). So anchor on the stroke colour token, include the immediately
    preceding state ops, walk the path ops forward to the stroke paint op
    and require the stamp signature (>=200 segments, >=20 subpaths). The
    caller cross-validates span count against get_drawings stamp clusters.
    """
    text = stream.decode('latin-1')
    spans = []
    for m in re.finditer(r'([0-9.]+) G(?![A-Za-z])', text):
        if abs(float(m.group(1)) - 0.8007) > 0.02:
            continue
        end_of_colour = m.end()
        pos = end_of_colour
        mcount = 0
        segcount = 0
        paint_end = None
        while pos < len(text):
            tm = TOKEN_RE.match(text, pos)
            if tm is None:
                if text[pos].isspace():
                    pos += 1
                    continue
                raise AssertionError(f'unparseable byte {text[pos]!r} at {pos}')
            kind, val = tm.lastgroup, tm.group()
            if kind == 'num':
                pos = tm.end()
                continue
            if kind == 'op' and val in PATH_OPS:
                if val == 'm':
                    mcount += 1
                segcount += 1
                pos = tm.end()
                continue
            if kind == 'op' and val in STROKE_PAINT_OPS:
                paint_end = tm.end()
                break
            raise AssertionError(
                f'illegal token {val!r} ({kind}) at {pos} inside stamp path'
            )
        assert paint_end is not None, 'no stroke paint op after grey stroke colour'
        assert segcount >= 200, f'only {mcount} subpaths / {segcount} segs after grey G at {m.start()}'
        assert mcount >= 20, f'only {mcount} subpaths after grey G at {m.start()}'
        assert text.count('q', m.start(), paint_end) == 0, 'q inside stamp span'
        # include immediately preceding state ops (gs / w / M) in the span
        start = m.start()
        while True:
            back = re.search(r'((?:/\w+ gs|[\d.]+ w|[\d.]+ M)\s*)$', text[:start])
            if not back:
                break
            start = back.start()
        spans.append((start, paint_end))
    return spans


def q_q_balance(stream):
    text = stream.decode('latin-1')
    bal = 0
    for tm in TOKEN_RE.finditer(text):
        if tm.lastgroup == 'op':
            v = tm.group()
            if v == 'q':
                bal += 1
            elif v == 'Q':
                bal -= 1
                assert bal >= 0, 'Q underflow'
    return bal


def wkey(page):
    return [(w[4], w[0], w[1], w[2], w[3]) for w in page.get_text('words')]


def render_gray(page):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), colorspace=fitz.csGRAY, alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)


def pdfium_ink(path):
    pdoc = pdfium.PdfDocument(path)
    try:
        worst = (1.0, None)
        for pno in range(len(pdoc)):
            img = pdoc[pno].render(scale=0.8).to_pil().convert('L')
            p_ink = float((np.asarray(img) < 200).mean())
            worst = min(worst, (p_ink, pno))
        return worst
    finally:
        pdoc.close()


def mupdf_ink_all(path):
    doc = fitz.open(path)
    try:
        worst = (1.0, None)
        for pno in range(doc.page_count):
            pix = doc[pno].get_pixmap(matrix=fitz.Matrix(0.8, 0.8), colorspace=fitz.csGRAY, alpha=False)
            m_ink = float((np.frombuffer(pix.samples, dtype=np.uint8) < 200).mean())
            if m_ink < 0.02:
                continue
            worst = min(worst, (m_ink, pno))
        return worst
    finally:
        doc.close()


def pdfium_min_ratio(path):
    """Min over pages of pdfium ink / mupdf ink (pages with mupdf ink >= 0.02)."""
    mdoc = fitz.open(path)
    pdoc = pdfium.PdfDocument(path)
    try:
        worst = 10.0
        for pno in range(mdoc.page_count):
            pix = mdoc[pno].get_pixmap(matrix=fitz.Matrix(0.8, 0.8), colorspace=fitz.csGRAY, alpha=False)
            m_ink = float((np.frombuffer(pix.samples, dtype=np.uint8) < 200).mean())
            if m_ink < 0.02:
                continue
            img = pdoc[pno].render(scale=0.8).to_pil().convert('L')
            p_ink = float((np.asarray(img) < 200).mean())
            worst = min(worst, p_ink / m_ink)
        return worst
    finally:
        mdoc.close()
        pdoc.close()


def surgical_fix_stream(stream):
    """Delete stamp spans from one content stream. Returns (new_stream, n_spans)."""
    spans = find_spans(stream)
    if not spans:
        return stream, 0
    bal_before = q_q_balance(stream)
    out = stream
    for start, end in sorted(spans, reverse=True):
        out = out[:start] + out[end:]
    assert q_q_balance(out) == bal_before, 'q/Q balance changed'
    return out, len(spans)


def fix_from_backup(target_rel, backup_rel):
    target = os.path.join(ROOT, target_rel)
    backup = os.path.join(ROOT, backup_rel)
    print(f'== {target_rel}  <-  {backup_rel} ==')
    doc = fitz.open(backup)

    before_words = [wkey(p) for p in doc]
    before_pix = {}
    before_clusters = {}
    plan = []  # (pno, xref, new_bytes)
    for pno, page in enumerate(doc):
        clusters = stamp_clusters(page)
        if clusters:
            before_pix[pno] = render_gray(page)
            before_clusters[pno] = clusters
        page_spans = 0
        for xref in page.get_contents():
            stream = doc.xref_stream(xref)
            new_stream, n_spans = surgical_fix_stream(stream)
            if n_spans:
                page_spans += n_spans
                plan.append((pno, xref, new_stream))
        # cross-validate: every stamp cluster must map to exactly one span
        assert page_spans == len(clusters), (
            f'p{pno+1}: {len(clusters)} stamp clusters but {page_spans} stream spans found'
        )
    assert plan, 'no stamp found in backup, aborting'
    print(f'   stamp spans to delete: {len(plan)} across {len(before_clusters)} pages')

    for pno, xref, new_stream in plan:
        doc.update_stream(xref, new_stream)

    # proof 1: words identical
    for pno in range(doc.page_count):
        b, a = before_words[pno], wkey(doc[pno])
        assert len(b) == len(a) and [w[0] for w in b] == [w[0] for w in a], f'p{pno+1} words changed'
        for (tb, *cb), (ta, *ca) in zip(b, a):
            assert max(abs(x - y) for x, y in zip(cb, ca)) <= 0.1, f'p{pno+1} word {tb!r} moved'
    print('   words identical on all pages: True')

    # proof 2: zero stamp clusters on EVERY page
    left_total = 0
    for pno in range(doc.page_count):
        left_total += len(stamp_clusters(doc[pno]))
    assert left_total == 0, f'{left_total} stamp clusters remain after surgery'
    print('   stamp clusters after: 0 on all pages')

    # proof 3: pixel diff confined to the padded stamp rects, on every page
    # that carried clusters
    for pno, rects in before_clusters.items():
        after = render_gray(doc[pno])
        diff = before_pix[pno] != after
        ys, xs = np.where(diff)
        assert len(ys) > 0, f'p{pno+1}: no pixel change (stamp was not rendered?)'
        x0 = min(r.x0 for r in rects) - PAD
        x1 = max(r.x1 for r in rects) + PAD
        y0 = min(r.y0 for r in rects) - PAD
        y1 = max(r.y1 for r in rects) + PAD
        x0, x1, y0, y1 = x0 * ZOOM, x1 * ZOOM, y0 * ZOOM, y1 * ZOOM
        assert xs.min() >= x0 - 2 and xs.max() <= x1 + 2 and ys.min() >= y0 - 2 and ys.max() <= y1 + 2, (
            f'p{pno+1}: pixel diff escaped stamp rect'
        )
    print(f'   pixel diffs confined to stamp rects on {len(before_clusters)} pages')

    tmp = target + '.tmp'
    doc.save(tmp, garbage=0, deflate=True)
    doc.close()
    os.replace(tmp, target)
    os.chmod(target, 0o644)

    ratio = pdfium_min_ratio(target)
    backup_ratio = pdfium_min_ratio(backup)
    print(f'   saved atomically, min pdfium/mupdf ink ratio: {ratio:.2f} (backup reference {backup_ratio:.2f})')
    assert ratio >= backup_ratio - 0.02, f'pdfium ratio {ratio:.2f} worse than backup {backup_ratio:.2f}'
    return True


def swap_p1_stream(target_rel, backup_rel):
    target = os.path.join(ROOT, target_rel)
    backup = os.path.join(ROOT, backup_rel)
    print(f'== {target_rel}  <-  fixed p1 stream from {backup_rel} ==')

    # build the fixed page-1 stream bytes from the backup
    bdoc = fitz.open(backup)
    bstream, n = surgical_fix_stream(bdoc.xref_stream(bdoc[0].get_contents()[0]))
    bdoc.close()
    assert n == 1, f'backup p1: {n} spans'

    # current p1 stream must be the redaction-rebuilt one (already stamp-free)
    doc = fitz.open(target)
    xrefs = doc[0].get_contents()
    assert len(xrefs) == 1, f'{target_rel} p1 has {len(xrefs)} streams, expected 1'
    cur = doc.xref_stream(xrefs[0])
    assert b'xtremepape' not in cur[:2000]
    before_words = wkey(doc[0])
    before_pix = render_gray(doc[0])
    assert not stamp_clusters(doc[0]), 'target p1 already has stamp clusters?'

    doc.update_stream(xrefs[0], bstream)

    # proofs
    assert wkey(doc[0]) == before_words, 'p1 words changed in swap'
    after = render_gray(doc[0])
    delta = float(np.mean(before_pix != after))
    print(f'   p1 words identical: True; mupdf pixel change fraction: {delta:.5f}')
    assert delta < 0.002, f'mupdf render changed by {delta:.4f} on swap'
    assert not stamp_clusters(doc[0]), 'stamp clusters appeared after swap'
    tmp = target + '.tmp'
    doc.save(tmp, garbage=0, deflate=True)
    doc.close()
    os.replace(tmp, target)
    os.chmod(target, 0o644)

    ratio = pdfium_min_ratio(target)
    print(f'   saved atomically, min pdfium/mupdf ink ratio over all pages: {ratio:.2f}')
    assert ratio >= 0.85, f'pdfium ratio {ratio:.2f} still broken'
    return True


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    for t, b in REBUILD:
        fix_from_backup(t, b)
    # NOTE: the wph02-2018-june-solved.pdf page-1 swap that used to run here
    # is superseded by fix_pdfium_restore_streams.py, which restores every
    # base stream of that file from the repaired QP (the build had rewritten
    # all of them, not just page 1).
    print('== mirrors ==')
    for m, s in MIRRORS:
        src = os.path.join(ROOT, s)
        dst = os.path.join(ROOT, m)
        shutil.copyfile(src, dst)
        os.chmod(dst, 0o644)
        assert sha256(dst) == sha256(src)
        print(f'   {m}  <-  {s}  ({os.path.getsize(dst)} bytes, sha256 match)')
    print()
    print('all repairs complete')


if __name__ == '__main__':
    main()
