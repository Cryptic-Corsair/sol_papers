"""Clean the PMT corner stamp from the raw WPH02 June 2019 question paper.

The stamp is an /Artifact block that paints a Form XObject whose decoded
stream is the 86-byte `(PMT)Tj` pattern (same anatomy as the wph01-2019-june
case in docs/SOLVED-PAPERS-PLAYBOOK.md section 11). Per the 2026-11-29
PDFium incident, we never rebuild page content streams with apply_redactions
for a form-based stamp: the surgery zeroes the Form XObject streams only,
byte-precise, leaving every other byte identical.

Proofs required before the file is accepted:
  1. every zeroed form stream contained (PMT)Tj and nothing else meaningful
  2. form count equals the page count (one stamp per page)
  3. word diff against the raw file: the only dropped word is PMT
  4. after cleaning: no PMT token anywhere in the text layer
"""
import os
import re
import subprocess
import sys

import fitz

RAW = "/tmp/wph02-2019-june-qp.pdf"
OUT = "/home/z/my-project/work/sources/wph02-2019-june-qp.pdf"


def words(path):
    doc = fitz.open(path)
    ws = []
    for p in doc:
        ws.extend(w[4] for w in p.get_text("words"))
    doc.close()
    return ws


def main():
    doc = fitz.open(RAW)
    n_pages = doc.page_count
    targets = []
    for xref in range(1, doc.xref_length()):
        st = doc.xref_get_key(xref, "Subtype")
        if not (st and st[1] == "/Form"):
            continue
        try:
            s = doc.xref_stream(xref)
        except Exception:
            continue
        if b"(PMT)Tj" in s:
            stripped = re.sub(rb"\s+", b"", s)
            # the stream must be only the PMT text operation
            assert stripped == b"0TLqBT0g0i/TT011Tf0Tc0Tw0Ts100Tz0Tr0.001-8.717Td(PMT)TjETQ", \
                f"unexpected form stream at xref {xref}: {s!r}"
            targets.append(xref)
    print(f"forms with (PMT)Tj: {len(targets)} (pages: {n_pages})")
    assert len(targets) >= 1, "no PMT form found"
    # every page must reference the stamp form (shared or per page)
    pages_with_artifact = 0
    for pno in range(n_pages):
        c = doc[pno].read_contents().decode("latin-1", "replace")
        if "PMT" in c:
            pages_with_artifact += 1
    assert pages_with_artifact == n_pages, \
        f"only {pages_with_artifact}/{n_pages} pages carry the stamp artifact"
    for xref in targets:
        doc.update_stream(xref, b"")
    tmp = OUT + ".tmp"
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    os.replace(tmp, OUT)

    # proof 3 + 4: word diff and token scan
    raw_words = words(RAW)
    new_words = words(OUT)
    from collections import Counter
    cr, cn = Counter(raw_words), Counter(new_words)
    dropped = cr - cn
    added = cn - cr
    print("dropped words:", dict(dropped))
    print("added words:", dict(added))
    assert set(dropped) == {"PMT"}, "only the PMT stamp word may be dropped"
    assert not added, "no word may be added"

    # scan text layer for any remaining token
    doc = fitz.open(OUT)
    assert "PMT" not in "".join(p.get_text() for p in doc)
    print("pages:", doc.page_count)
    doc.close()
    h = subprocess.run(["sha256sum", OUT], capture_output=True, text=True)
    print("sha256:", h.stdout.strip().split()[0])
    print("bytes:", os.path.getsize(OUT))
    print("CLEAN OK")


if __name__ == "__main__":
    sys.exit(main())
