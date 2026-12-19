"""Fetch WPH01/01 January 2014 (IAL, not GCE) QP, MS and examiner report.

QP and MS come from the user-directed exact PMT URLs.  PMT stamps every
page with a small italic PMT in the top right corner.  Anatomy, proven
in code below before anything is accepted: one shared 86-byte Form
XObject whose whole stream is the (PMT)Tj text operation, referenced
from an /Artifact header block on every page.  Cleaning follows the
playbook PMT method (same as clean_wph02_2019june_pmt.py): zero that
form stream only, never apply_redactions, and blank the artifact
/Contents (PMT) string in the page streams byte-for-byte at the same
length so no stamp token survives embedded either.  Proofs: word diff
against the raw file drops exactly the PMT tokens and adds nothing,
stamp-token scan of the cleaned text layer is zero, identity strings
asserted.  If the form anatomy is anything else the script stops.

The examiner report is the official Pearson file
WPH01_01_pef_20140306.pdf from qualifications.pearson.com.

Sources land in work/sources/ (gitignored).  Raw PMT downloads are kept
in work/wph01-2014jan/raw/ for the watermark proof.
"""
import hashlib
import os
import re
import time
from collections import Counter

import fitz
import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
DEST = "/home/z/my-project/work/sources"
RAW = "/home/z/my-project/work/wph01-2014jan/raw"

QP_URL = ("https://pmt.physicsandmathstutor.com/download/Physics/A-level/"
          "Past-Papers/Edexcel-IAL/Unit-1/"
          "January%202014%20(IAL)%20QP%20-%20Unit%201%20Edexcel%20"
          "Physics%20A-level.pdf")
MS_URL = ("https://pmt.physicsandmathstutor.com/download/Physics/A-level/"
          "Past-Papers/Edexcel-IAL/Unit-1/"
          "January%202014%20(IAL)%20MS%20-%20Unit%201%20Edexcel%20"
          "Physics%20A-level.pdf")
ER_URL = ("https://qualifications.pearson.com/content/dam/pdf/"
          "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
          "WPH01_01_pef_20140306.pdf")

PMT_FORM = (b"0 TL\nq\nBT\n0 g\n0 i \n/TT0 11 Tf\n"
            b"0 Tc 0 Tw 0 Ts 100 Tz 0 Tr 0.001 -8.717 Td\n(PMT)Tj\nET\nQ\n")


def fetch(url):
    r = requests.get(url, headers=UA, timeout=60)
    assert r.status_code == 200 and r.content[:4] == b"%PDF", \
        (url, r.status_code)
    return r.content


def save(path, data):
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)
    print("saved", path, len(data), hashlib.sha256(data).hexdigest())


def words_of(doc):
    out = []
    for p in doc:
        out.extend(w[4] for w in p.get_text("words"))
    return out


def clean_pmt(raw_path, out_path, expect_pages):
    """Zero the shared (PMT)Tj form; prove only PMT words drop."""
    doc = fitz.open(raw_path)
    assert len(doc) == expect_pages, (raw_path, len(doc))
    raw_words = words_of(doc)
    targets = []
    for xref in range(1, doc.xref_length()):
        if doc.xref_get_key(xref, "Subtype")[1] != "/Form":
            continue
        s = doc.xref_stream(xref) or b""
        if b"(PMT)Tj" in s:
            assert s == PMT_FORM, (xref, s)
            targets.append(xref)
    print(raw_path, "PMT forms", targets, "pages", len(doc))
    assert len(targets) == 1, "expected one shared PMT form"
    # every page carries the artifact header block
    for p in doc:
        assert b"/Contents (PMT)" in p.read_contents(), p.number
    for xref in targets:
        doc.update_stream(xref, b"")
    # blank the embedded artifact contents string, same byte length,
    # so no PMT token survives anywhere in the cleaned file streams
    for p in doc:
        for xref in p.get_contents():
            s = doc.xref_stream(xref)
            if b"/Contents (PMT)" in s:
                doc.update_stream(
                    xref, s.replace(b"/Contents (PMT)", b"/Contents (   )"))
    doc.set_metadata({})
    tmp = out_path + ".tmp"
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    os.replace(tmp, out_path)

    doc = fitz.open(out_path)
    assert len(doc) == expect_pages
    dropped = Counter(raw_words) - Counter(words_of(doc))
    added = Counter(words_of(doc)) - Counter(raw_words)
    print("word diff dropped", dict(dropped), "added", dict(added))
    assert dict(dropped) == {"PMT": expect_pages}, dropped
    assert not added, added
    text = "".join(p.get_text() for p in doc)
    for tok in ("PMT", "physicsandmath", "Physics & Maths Tutor"):
        assert tok.lower() not in text.lower(), tok
    # no stamp token left in any stream either
    for xref in range(1, doc.xref_length()):
        s = doc.xref_stream(xref) or b""
        assert b"(PMT)" not in s and b"physicsandmath" not in s.lower(), xref
    print("clean OK", out_path, os.path.getsize(out_path),
          hashlib.sha256(open(out_path, "rb").read()).hexdigest())
    return doc


def main():
    os.makedirs(DEST, exist_ok=True)
    os.makedirs(RAW, exist_ok=True)
    save(os.path.join(RAW, "qp-pmt.pdf"), fetch(QP_URL))
    time.sleep(2)
    save(os.path.join(RAW, "ms-pmt.pdf"), fetch(MS_URL))
    time.sleep(2)
    save(os.path.join(RAW, "er-pearson.pdf"), fetch(ER_URL))

    qp = clean_pmt(os.path.join(RAW, "qp-pmt.pdf"),
                   os.path.join(DEST, "wph01-2014-jan-qp.pdf"), 27)
    t = re.sub(r"\s+", " ", "".join(p.get_text() for p in qp))
    for s in ("WPH01/01", "Physics on the Go",
              "Wednesday 15 January 2014", "P43112A",
              "total mark for this paper is 80",
              "TOTAL FOR SECTION A = 10 MARKS",
              "TOTAL FOR SECTION B = 70 MARKS", "Write your name here"):
        assert s in t, s
    qp.close()

    ms = clean_pmt(os.path.join(RAW, "ms-pmt.pdf"),
                   os.path.join(DEST, "wph01-2014-jan-ms.pdf"), 16)
    t = re.sub(r"\s+", " ", "".join(p.get_text() for p in ms))
    for s in ("Mark Scheme (Results)", "January 2014", "WPH01/01",
              "Physics on the Go", "IA037830"):
        assert s in t, s
    ms.close()

    er_path = os.path.join(DEST, "wph01-2014-jan-er.pdf")
    save(er_path, open(os.path.join(RAW, "er-pearson.pdf"), "rb").read())
    er = fitz.open(er_path)
    t = re.sub(r"\s+", " ", "".join(p.get_text() for p in er))
    assert len(er) == 11
    for s in ("Principal Examiner Feedback", "January 2014", "WPH01",
              "IA037828"):
        assert s in t, s
    assert "PMT" not in t
    er.close()
    print("ALL SOURCES OK")


if __name__ == "__main__":
    main()
