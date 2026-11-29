"""Complete the PDFium repair: rebuild the remaining redaction-damaged files
from their pre-repair backups and restore the June 2018 solved paper's base
streams from the repaired QP.

Damage model (proven by scripts/pdfium_word_gate.py):
  - PyMuPDF apply_redactions rewrites every touched page content stream.
    The rewritten streams paint in MuPDF and poppler, but PDFium (Chrome,
    Edge, Android) refuses to paint parts of the text. Word-level gate
    counts: wph01-2014-jan-solved 28 words, wph02-2014-jan 21, wph02-2015-jan
    207, wph02-2015-june 87, wph02-2016-jan 38, wph02-2019-june 405.
  - The wph02-2018-june-solved build likewise rewrote its base streams when
    it appended ink layers (398 words flagged; p1 was already repaired).
  - Raw pre-repair sources flag 0 (2019-june: 10 inherent thin-glyph
    quirks), so repairs must return each file to its raw-source flag count.

Repair:
  1. REBUILD files with backups from work/backup/ by deleting the stamp
     operator span from the original streams (fix_pdfium_p1_surgery logic).
  2. RESTORE wph02-2018-june-solved.pdf: base stream of every page := the
     repaired QP page stream; the ink streams (already separate /Contents
     entries) are kept; /R44 alias added to page resources where the
     original stream calls it and the solved file renamed the object to
     /Im1.
  3. Refresh all stale download mirrors.

Proofs per repaired file: word streams identical, pixel diffs confined to
stamp rects, zero stamp signature, word-level PDFium gate <= expected,
pdfium/mupdf ink ratio >= 0.85, atomic save, chmod 644.
"""

import hashlib
import os
import re
import shutil
import sys

import fitz
import numpy as np
import pypdfium2 as pdfium

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_pdfium_p1_surgery import (  # noqa: E402
    fix_from_backup,
    pdfium_min_ratio,
    stamp_clusters,
    wkey,
)
from pdfium_word_gate import check as word_gate  # noqa: E402

ROOT = '/home/z/my-project'

# target, backup, max allowed word-gate flags (inherent quirks in raw source)
REBUILD = [
    ('public/papers/wph01-2014-jan-solved.pdf', 'work/backup/wph01-2014-jan-solved.pdf', 0),
    ('work/qp-archive/wph02/wph02-2014-jan.pdf', 'work/backup/wph02-2014-jan.pdf', 0),
    ('work/qp-archive/wph02/wph02-2015-jan.pdf', 'work/backup/wph02-2015-jan.pdf', 0),
    ('work/qp-archive/wph02/wph02-2015-june.pdf', 'work/backup/wph02-2015-june.pdf', 0),
    ('work/qp-archive/wph02/wph02-2016-jan.pdf', 'work/backup/wph02-2016-jan.pdf', 0),
    ('work/qp-archive/wph02/wph02-2019-june.pdf', 'work/backup/wph02-2019-june.pdf', 10),
]

MIRRORS = [
    ('download/wph01-2014-jan-solved.pdf', 'public/papers/wph01-2014-jan-solved.pdf'),
    ('download/wph02-2018-jan-solved.pdf', 'public/papers/wph02-2018-jan-solved.pdf'),
    ('download/wph02-2018-june-solved.pdf', 'public/papers/wph02-2018-june-solved.pdf'),
    ('download/wph02-qp-archive/wph02-2014-jan.pdf', 'work/qp-archive/wph02/wph02-2014-jan.pdf'),
    ('download/wph02-qp-archive/wph02-2015-jan.pdf', 'work/qp-archive/wph02/wph02-2015-jan.pdf'),
    ('download/wph02-qp-archive/wph02-2015-june.pdf', 'work/qp-archive/wph02/wph02-2015-june.pdf'),
    ('download/wph02-qp-archive/wph02-2016-jan.pdf', 'work/qp-archive/wph02/wph02-2016-jan.pdf'),
    ('download/wph02-qp-archive/wph02-2018-jan.pdf', 'work/qp-archive/wph02/wph02-2018-jan.pdf'),
    ('download/wph02-qp-archive/wph02-2018-june.pdf', 'work/qp-archive/wph02/wph02-2018-june.pdf'),
    ('download/wph02-qp-archive/wph02-2019-june.pdf', 'work/qp-archive/wph02/wph02-2019-june.pdf'),
]

SOLVED = 'public/papers/wph02-2018-june-solved.pdf'
QP = 'work/qp-archive/wph02/wph02-2018-june.pdf'

NAME_PATTERNS = [
    re.compile(r'/(\w+) gs\b'),
    re.compile(r'/(\w+) Do\b'),
    re.compile(r'/(\w+) [-+\d.]+ Tf\b'),
    re.compile(r'/(\w+) (?:cs|CS|scn|SCN|sc|SC)\b'),
    re.compile(r'/(\w+) BDC\b'),
]


def referenced_names(stream):
    names = set()
    text = stream.decode('latin-1')
    for pat in NAME_PATTERNS:
        names.update(pat.findall(text))
    return names


def resource_names(doc, page):
    names = set()
    res = doc.xref_object(page.xref)
    m = re.search(r'/Font\s*<<(.*?)>>', res, re.S)
    if m:
        names.update(re.findall(r'/(\w+)', m.group(1)))
    for key in ('ExtGState', 'XObject', 'ColorSpace', 'Properties'):
        m = re.search(r'/' + key + r'\s*<<(.*?)>>', res, re.S)
        if m:
            names.update(re.findall(r'/(\w+)', m.group(1)))
        else:
            m = re.search(r'/' + key + r'\s+(\d+)\s+0\s+R', res)
            if m:
                names.update(re.findall(r'/(\w+)', doc.xref_object(int(m.group(1)))))
    return names


def resolve_object_xref(sdoc, qdoc, q_xref):
    """Find the solved-doc xref holding the same object as qdoc:q_xref.

    Matches on stream bytes (md5) plus Subtype/Width/Height when present.
    Returns None when no match exists.
    """
    try:
        q_stream = qdoc.xref_stream(q_xref)
    except Exception:
        q_stream = None
    q_obj = qdoc.xref_object(q_xref, compressed=True)
    q_sig = {k: v for k, v in re.findall(r'/(Subtype|Width|Height|BitsPerComponent)\s+([^\s/]+)', q_obj)}
    for x in range(1, sdoc.xref_length()):
        if q_stream is not None:
            try:
                if hashlib.md5(sdoc.xref_stream(x)).hexdigest() != hashlib.md5(q_stream).hexdigest():
                    continue
            except Exception:
                continue
        s_sig = {k: v for k, v in re.findall(
            r'/(Subtype|Width|Height|BitsPerComponent)\s+([^\s/]+)', sdoc.xref_object(x, compressed=True))}
        if q_sig != s_sig:
            continue
        return x
    return None


def alias_missing_resources(sdoc, qdoc, spage, qpage, needed, have):
    """Alias QP resource names missing in the solved page to their objects."""
    missing = needed - have
    if not missing:
        return set(), set()
    qres = qdoc.xref_object(qpage.xref)

    def qp_dict_xref(key):
        m = re.search(r'/' + key + r'\s*<<(.*?)>>', qres, re.S)
        if m:
            return None  # inline dict, resolve name -> xref via text
        m = re.search(r'/' + key + r'\s+(\d+)\s+0\s+R', qres)
        return int(m.group(1)) if m else None

    aliased, unresolved = set(), set()
    for name in sorted(missing):
        # xobject names: resolve through the QP XObject dict
        xd = qp_dict_xref('XObject')
        target = None
        if xd is not None:
            qdict = qdoc.xref_object(xd)
            m = re.search(r'/' + re.escape(name) + r'\s+(\d+)\s+0\s+R', qdict)
            if m:
                target = resolve_object_xref(sdoc, qdoc, int(m.group(1)))
        if target is None:
            unresolved.add(name)
            continue
        sdoc.xref_set_key(spage.xref, f'Resources/XObject/{name}', f'{target} 0 R')
        aliased.add(name)
    return aliased, unresolved


def restore_solved_base_streams():
    print(f'== {SOLVED}: restore base streams from repaired {QP} ==')
    solved_path = os.path.join(ROOT, SOLVED)
    qp_path = os.path.join(ROOT, QP)

    qdoc = fitz.open(qp_path)
    sdoc = fitz.open(solved_path)
    assert qdoc.page_count == sdoc.page_count, 'page count mismatch'

    before_words = [wkey(p) for p in sdoc]

    for pno in range(sdoc.page_count):
        qpage = qdoc[pno]
        spage = sdoc[pno]
        xrefs = spage.get_contents()
        assert len(xrefs) >= 1
        ink_xrefs = xrefs[1:]
        qstream = qdoc.xref_stream(qpage.get_contents()[0])

        # every name the original stream references must exist in solved resources
        needed = referenced_names(qstream)
        have = resource_names(sdoc, spage)
        missing = needed - have
        if missing:
            aliased, unresolved = alias_missing_resources(sdoc, qdoc, spage, qpage, needed, have)
            assert not unresolved, f'p{pno+1}: unresolved resource names {unresolved}'
            if aliased:
                print(f'   p{pno+1}: aliased {sorted(aliased)} -> existing solved objects')

        sdoc.update_stream(xrefs[0], qstream)
        assert spage.get_contents()[1:] == ink_xrefs, 'ink stream order changed'

    # save and prove
    tmp = solved_path + '.tmp'
    sdoc.save(tmp, garbage=0, deflate=True)
    sdoc.close()
    qdoc.close()

    checkdoc = fitz.open(tmp)
    ok_words = True
    max_shift = 0.0
    for pno in range(checkdoc.page_count):
        b, a = before_words[pno], wkey(checkdoc[pno])
        if len(b) != len(a) or [w[0] for w in b] != [w[0] for w in a]:
            print(f'   p{pno+1}: WORDS CHANGED ({len(b)} -> {len(a)})')
            ok_words = False
            continue
        for (tb, *cb), (ta, *ca) in zip(b, a):
            max_shift = max(max_shift, max(abs(x - y) for x, y in zip(cb, ca)))
    print(f'   words identical on all pages: {ok_words}, max coord drift {max_shift:.3f} pt')
    assert ok_words and max_shift <= 0.1

    stamp_total = sum(len(stamp_clusters(checkdoc[p])) for p in range(checkdoc.page_count))
    print(f'   stamp signature clusters: {stamp_total}')
    assert stamp_total == 0
    checkdoc.close()

    os.replace(tmp, solved_path)
    os.chmod(solved_path, 0o644)

    bad = word_gate(solved_path)
    print(f'   word-level pdfium gate: {len(bad)} flagged words')
    for p, t, m, q in bad[:8]:
        print(f'     p{p} {t!r} mu={m} pdf={q}')
    assert len(bad) == 0, 'pdfium word gate still flags words'

    ratio = pdfium_min_ratio(solved_path)
    print(f'   min pdfium/mupdf ink ratio: {ratio:.2f}')
    assert ratio >= 0.85


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    for target, backup, max_flags in REBUILD:
        fix_from_backup(target, backup)
        bad = word_gate(os.path.join(ROOT, target))
        pages = {}
        for p, t, m, q in bad:
            pages.setdefault(p, []).append(t)
        print(f'   word-level pdfium gate: {len(bad)} flagged words {({k: v[:4] for k, v in pages.items()})}')
        assert len(bad) <= max_flags, f'gate flags {len(bad)} > allowed {max_flags}'
    restore_solved_base_streams()
    print('== mirrors ==')
    for m, s in MIRRORS:
        src = os.path.join(ROOT, s)
        dst = os.path.join(ROOT, m)
        shutil.copyfile(src, dst)
        os.chmod(dst, 0o644)
        assert sha256(dst) == sha256(src)
        print(f'   {m}  <-  {s}  ({os.path.getsize(dst)} bytes)')
    print()
    print('all repairs complete')


if __name__ == '__main__':
    main()
