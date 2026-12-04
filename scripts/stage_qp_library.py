"""Stage the blank question-paper library for the solved/unsolved toggle.

Resolves a blank QP for every solved paper, applies the needed treatment on a
COPY (never the frozen solved file, never the raw source), verifies each file
with the full battery, and writes results to work/qp-staging/.

Treatments
  stamp-surgery : delete the hidden XtremePapers vector stamp operator spans
                  from raw stream bytes (technique proven in
                  fix_pdfium_p1_surgery.py, PDFium-safe, byte-precise).
  pmt-forms     : empty the tiny Form XObjects that paint the PMT logo text
                  ((PMT)Tj, 86 bytes each). Object-level replacement, no page
                  stream rebuild, PDFium-safe.
  ink-strip     : derive the blank QP from the solved paper by dropping the
                  ink layer streams (/wkM / /wkR fonts or the ink blue colour)
                  from each page Contents array. Base streams stay untouched.

Verification battery per staged file
  1 page count equals the solved paper
  2 zero stamp tokens in text / metadata / XMP
  3 zero vector-stamp signature clusters
  4 pdfium/mupdf min ink ratio >= 0.85
  5 page 1 renders with real ink (not blank)
  6 treatment-specific word-diff and pixel-diff proofs

Usage: python3 scripts/stage_qp_library.py
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys

import fitz
import numpy as np

ROOT = '/home/z/my-project'
STAGING = os.path.join(ROOT, 'work', 'qp-staging')

spec = importlib.util.spec_from_file_location(
    'surgery', os.path.join(ROOT, 'scripts', 'fix_pdfium_p1_surgery.py'))
surgery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(surgery)

sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import importlib
svs_spec = importlib.util.spec_from_file_location(
    'svs', os.path.join(ROOT, 'scripts', 'scan_vector_stamps.py'))
svs = importlib.util.module_from_spec(svs_spec)
svs_spec.loader.exec_module(svs)

TOKENS = [
    'xtremepapers', 'xpapers', 'papers.xtreme', '.com/papers',
    'physicsandmathstutor', 'mathsmadeeasy', 'pmt.education',
    'savemyexams', 'exam-mate', 'freeexampapers',
]
INK_SIGNS = (b'/wkM', b'/wkR', b'.078 .161 .522')

# solved filename (in public/papers) -> (source path, treatment)
SOURCES = {
    '6ph01-2016-june-solved.pdf': ('work/sources/6ph01-2016-june-qp.pdf', 'as-is'),
    'wph01-2014-jan-solved.pdf': ('work/sources/wph01-2014-jan-qp.pdf', 'stamp-surgery'),
    'wph01-2014-june-solved.pdf': ('work/sources/wph01-2014-june-qp.pdf', 'as-is'),
    'wph01-2015-jan-solved.pdf': ('work/sources/wph01-2015-jan-qp.pdf', 'as-is'),
    'wph01-2015-june-solved.pdf': ('work/sources/wph01-2015-june-qp.pdf', 'as-is'),
    'wph01-2016-jan-solved.pdf': ('work/sources/wph01-2016-jan-qp.pdf', 'as-is'),
    'wph01-2016-june-solved.pdf': ('work/sources/wph01-2016-june-qp.pdf', 'as-is'),
    'wph01-2017-jan-solved.pdf': ('work/sources/wph01-2017-jan-qp.pdf', 'as-is'),
    'wph01-2017-june-solved.pdf': ('work/sources/wph01-2017-june-qp.pdf', 'as-is'),
    'wph01-2017-oct-solved.pdf': ('work/sources/wph01-2017-oct-qp.pdf', 'as-is'),
    'wph01-2018-jan-solved.pdf': ('work/sources/wph01-2018-jan-qp.pdf', 'as-is'),
    'wph01-2018-june-solved.pdf': ('work/sources/wph01-2018-june-qp.pdf', 'as-is'),
    'wph01-2018-oct-solved.pdf': ('work/sources/wph01-2018-oct-qp.pdf', 'as-is'),
    'wph01-2019-jan-solved.pdf': ('work/sources/wph01-2019-jan-qp.pdf', 'as-is'),
    'wph01-2019-june-solved.pdf': ('work/june2019/qp.pdf', 'pmt-forms'),
    'wph02-2015-june-solved.pdf': ('work/qp-archive/wph02/wph02-2015-june.pdf', 'as-is'),
    'wph02-2019-june-solved.pdf': ('work/sources/wph02-2019-june-qp.pdf', 'as-is'),
    'wph02-2016-jan-solved.pdf': ('work/qp-archive/wph02/wph02-2016-jan.pdf', 'as-is'),
    'wph02-2016-june-solved.pdf': ('work/qp-archive/wph02/wph02-2016-june.pdf', 'as-is'),
    'wph02-2017-jan-solved.pdf': ('work/qp-archive/wph02/wph02-2017-jan.pdf', 'as-is'),
    'wph02-2017-june-solved.pdf': ('work/qp-archive/wph02/wph02-2017-june.pdf', 'as-is'),
    'wph02-2018-jan-solved.pdf': ('work/qp-archive/wph02/wph02-2018-jan.pdf', 'as-is'),
    'wph02-2018-june-solved.pdf': ('work/qp-archive/wph02/wph02-2018-june.pdf', 'as-is'),
    'wph11-2020-jan-solved.pdf': ('work/sources/wph11-2020-jan-qp.pdf', 'as-is'),
    'wph11-2020-june-solved.pdf': ('work/sources/wph11-2020-june-qp.pdf', 'as-is'),
    'wph11-2023-june-solved.pdf': ('public/papers/wph11-2023-june-solved.pdf', 'ink-strip'),
    'wph11-2023-oct-solved.pdf': ('work/sources/wph11-2023-oct-qp.pdf', 'as-is'),
    'wph12-2020-jan-solved.pdf': ('work/sources/wph12-2020-jan-qp.pdf', 'as-is'),
    'wph12-2020-june-solved.pdf': ('work/sources/wph12-2020-june-qp.pdf', 'as-is'),
    'wph12-2021-jan-solved.pdf': ('work/sources/wph12-2021-jan-qp.pdf', 'as-is'),
}

PMTCOUNT = 0
report = []


def words(page):
    return [(w[4], w[0], w[1], w[2], w[3]) for w in page.get_text('words')]


def token_flags(doc):
    out = []
    for k, v in (doc.metadata or {}).items():
        low = str(v).lower()
        for t in TOKENS:
            if t in low:
                out.append(f'meta[{k}]~{t}')
    try:
        xmp = doc.get_xml_metadata() or ''
    except Exception:
        xmp = ''
    for t in TOKENS:
        if t in xmp.lower():
            out.append(f'xmp~{t}')
    for pno, page in enumerate(doc):
        low = page.get_text('text').lower()
        for t in TOKENS:
            if t in low:
                out.append(f'p{pno + 1}~{t}')
    return out


def ink_fraction_page(page, dpi=40):
    pix = page.get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72), alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8)
    return float((arr < 200).mean())


def pdfium_min_ratio(path):
    import pypdfium2 as pdfium
    mdoc = fitz.open(path)
    pdoc = pdfium.PdfDocument(path)
    try:
        worst = 10.0
        for pno in range(mdoc.page_count):
            pix = mdoc[pno].get_pixmap(matrix=fitz.Matrix(0.8, 0.8),
                                       colorspace=fitz.csGRAY, alpha=False)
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


def treat_stamp_surgery(src, dst):
    """Delete XtremePapers vector stamp spans from raw stream bytes."""
    doc = fitz.open(src)
    before_words = [words(p) for p in doc]
    before_pix = {}
    before_clusters = {}
    plan = []
    for pno, page in enumerate(doc):
        clusters = surgery.stamp_clusters(page)
        if clusters:
            before_pix[pno] = surgery.render_gray(page)
            before_clusters[pno] = clusters
        page_spans = 0
        for xref in page.get_contents():
            stream = doc.xref_stream(xref)
            new_stream, n = surgery.surgical_fix_stream(stream)
            if n:
                page_spans += n
                plan.append((xref, new_stream))
        assert page_spans == len(clusters), (
            f'p{pno + 1}: {len(clusters)} clusters vs {page_spans} spans')
    assert plan, 'no stamp found, aborting'
    for xref, new_stream in plan:
        doc.update_stream(xref, new_stream)

    for pno in range(doc.page_count):
        b, a = before_words[pno], words(doc[pno])
        assert b == a, f'p{pno + 1} words changed'
    left = sum(len(surgery.stamp_clusters(doc[p])) for p in range(doc.page_count))
    assert left == 0, f'{left} stamp clusters remain'
    for pno, rects in before_clusters.items():
        after = surgery.render_gray(doc[pno])
        ys, xs = np.where(before_pix[pno] != after)
        x0 = min(r.x0 for r in rects) - 2
        x1 = max(r.x1 for r in rects) + 2
        y0 = min(r.y0 for r in rects) - 2
        y1 = max(r.y1 for r in rects) + 2
        Z = surgery.ZOOM
        assert (xs.min() >= x0 * Z - 2 and xs.max() <= x1 * Z + 2
                and ys.min() >= y0 * Z - 2 and ys.max() <= y1 * Z + 2), (
            f'p{pno + 1} pixel diff escaped stamp rect')
    tmp = dst + '.tmp'
    doc.save(tmp, garbage=0, deflate=True)
    doc.close()
    os.replace(tmp, dst)
    return {'spans_deleted': len(plan), 'pages': sorted(before_clusters)}


def corner_strip(page, clip=fitz.Rect(540, 0, 595, 32), zoom=4.0):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
    return (np.frombuffer(pix.samples, dtype=np.uint8)
            .reshape(pix.height, pix.width, pix.n).copy())


def treat_pmt_forms(src, dst):
    """Empty every Form XObject whose only content is the PMT logo text."""
    global PMTCOUNT
    doc = fitz.open(src)
    before_words = [words(p) for p in doc]
    before_pix = {}
    forms = []
    for x in range(1, doc.xref_length()):
        try:
            s = doc.xref_stream(x)
        except Exception:
            continue
        if s and b'(PMT)Tj' in s:
            obj = doc.xref_object(x, compressed=True)
            assert '/Form' in obj or '/BBox' in obj, f'xref {x} is not a form'
            forms.append(x)
    assert forms, 'no PMT form xobjects found'
    logo_left_pt, zoom = 570.0, 4.0
    for pno, page in enumerate(doc):
        low = page.get_text('text').lower()
        if 'pmt' in low:
            before_pix[pno] = corner_strip(page)
    for x in forms:
        doc.update_stream(x, b'')
    for pno in range(doc.page_count):
        b, a = before_words[pno], words(doc[pno])
        diff_b = [w for w in b if w[0] not in ('PMT', 'pmt')]
        assert a == diff_b, f'p{pno + 1}: unexpected word change {set(w[0] for w in a) ^ set(w[0] for w in diff_b)}'
    # corner strips: logo pixels gone, and every changed pixel sits right of
    # the logo's left edge (570 pt) inside the strip
    for pno, before in before_pix.items():
        after = corner_strip(doc[pno])
        assert before.shape == after.shape, f'p{pno + 1}: strip shape changed'
        ys, xs = np.where((before != after).any(axis=2))
        assert ys.size > 0, f'p{pno + 1}: logo did not change'
        col_min_pt = 540 + xs.min() / zoom
        assert col_min_pt >= logo_left_pt - 2, (
            f'p{pno + 1}: change starts at {col_min_pt:.1f} pt, left of logo')
    tmp = dst + '.tmp'
    doc.save(tmp, garbage=0, deflate=True)
    doc.close()
    os.replace(tmp, dst)
    return {'forms_emptied': len(forms)}


def treat_ink_strip(src, dst):
    """Derive the blank QP from a solved paper by dropping ink streams."""
    doc = fitz.open(src)

    def text_spans(d):
        out = []
        for pno, page in enumerate(d):
            for blk in page.get_text('dict')['blocks']:
                if blk['type'] != 0:
                    continue
                for ln in blk.get('lines', []):
                    for sp in ln['spans']:
                        out.append((pno, sp['text'],
                                    tuple(round(v, 1) for v in sp['bbox']),
                                    sp['font']))
        return out

    solved_spans = text_spans(doc)
    expected_spans = [s for s in solved_spans
                      if not (s[3] in ('wkM', 'wkR') or 'LXGW' in s[3] or 'wk' in s[3])]

    total_dropped = 0
    dropped_ok, kept_clean = 0, 0
    for pno, page in enumerate(doc):
        xrefs = page.get_contents()
        keep, drop = [], []
        for x in xrefs:
            s = doc.xref_stream(x)
            (drop if any(sig in s for sig in INK_SIGNS) else keep).append(x)
        assert keep, f'p{pno + 1}: every stream looked like ink'
        total_dropped += len(drop)
        dropped_ok += sum(
            1 for x in drop if b'/wk' in doc.xref_stream(x)
            or b'.078 .161 .522' in doc.xref_stream(x))
        kept_clean += sum(
            1 for x in keep if b'/wk' not in doc.xref_stream(x)
            and b'.078 .161 .522' not in doc.xref_stream(x))
        if drop:
            arr = ' '.join(f'{x} 0 R' for x in keep)
            doc.xref_set_key(page.xref, 'Contents', f'[ {arr} ]')
    # all-and-only proof: every dropped stream carries an ink signature and
    # every kept stream carries none
    assert dropped_ok == total_dropped, (
        f'{total_dropped - dropped_ok} dropped streams without ink signature')
    assert kept_clean == sum(len(doc[p].get_contents()) for p in range(doc.page_count)), (
        'some kept stream still carries an ink signature')

    # word-diff proof: derived painted text == solved text minus ink spans
    derived_spans = text_spans(doc)
    assert len(derived_spans) == len(expected_spans), (
        f'derived {len(derived_spans)} spans vs expected {len(expected_spans)}')
    for (p1, t1, b1, f1), (p2, t2, b2, f2) in zip(derived_spans, expected_spans):
        assert (p1, t1, f1) == (p2, t2, f2), f'p{p1 + 1} span {t1!r} mismatched {t2!r}'
        assert max(abs(a - b) for a, b in zip(b1, b2)) <= 0.35, (
            f'p{p1 + 1} span {t1!r} moved')
    tmp = dst + '.tmp'
    doc.save(tmp, garbage=0, deflate=True)
    doc.close()
    os.replace(tmp, dst)
    return {'ink_streams_dropped': total_dropped}


def battery(path, solved_path):
    doc = fitz.open(path)
    sdoc = fitz.open(solved_path)
    flags = []
    if doc.page_count != sdoc.page_count:
        flags.append(f'pages {doc.page_count} != solved {sdoc.page_count}')
    flags += token_flags(doc)
    doc.close()
    sdoc.close()
    vflags = svs.flags(path)
    if vflags:
        flags.append(f'vector-stamp x{len(vflags)}')
    ratio = pdfium_min_ratio(path)
    if ratio < 0.85:
        flags.append(f'pdfium ratio {ratio:.2f}')
    d = fitz.open(path)
    ink1 = ink_fraction_page(d[0])
    d.close()
    if ink1 < 0.02:
        flags.append(f'p1 ink {ink1:.4f} (blank?)')
    return flags, ratio


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else None
    items = {k: v for k, v in sorted(SOURCES.items())
             if flt is None or flt in k}
    os.makedirs(STAGING, exist_ok=True)
    for solved_name, (src_rel, treatment) in items.items():
        src = os.path.join(ROOT, src_rel)
        assert os.path.exists(src), f'missing source {src_rel}'
        qp_name = solved_name.replace('-solved.pdf', '-qp.pdf')
        dst = os.path.join(STAGING, qp_name)
        solved_path = os.path.join(ROOT, 'public', 'papers', solved_name)
        entry = {'solved': solved_name, 'source': src_rel, 'treatment': treatment,
                 'qp': qp_name}
        if treatment == 'as-is':
            shutil.copyfile(src, dst)
            entry['treated'] = 'copied'
        elif treatment == 'stamp-surgery':
            entry['treated'] = treat_stamp_surgery(src, dst)
        elif treatment == 'pmt-forms':
            entry['treated'] = treat_pmt_forms(src, dst)
        elif treatment == 'ink-strip':
            entry['treated'] = treat_ink_strip(src, dst)
        else:
            raise ValueError(treatment)
        flags, ratio = battery(dst, solved_path)
        entry['flags'] = flags
        entry['pdfium_ratio'] = round(ratio, 3)
        entry['bytes'] = os.path.getsize(dst)
        entry['sha256'] = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
        os.chmod(dst, 0o644)
        status = 'OK ' if not flags else '!! '
        print(f"{status}{qp_name}  <- {src_rel} [{treatment}] ratio={ratio:.2f} flags={flags or 'none'}")
        report.append(entry)
    with open(os.path.join(STAGING, 'stage-report.json'), 'w') as f:
        json.dump(report, f, indent=2)
    bad = [r for r in report if r['flags']]
    print(f"\nstaged {len(items)} QPs, {len(bad)} with flags")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
