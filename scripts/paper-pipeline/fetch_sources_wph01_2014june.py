"""Fetch WPH01/01 June 2014 (IAL) QP, MS and examiner report.

QP and MS come from PMT (Physics & Maths Tutor) first, per instruction.
PMT stamps every page with a small italic PMT in the top right corner.
Anatomy, proven in code below before anything is accepted: one shared
86-byte Form XObject whose whole stream is the (PMT)Tj text operation,
referenced from an /Artifact header block on every page.  Cleaning
zeroes that form stream only, never apply_redactions, and blanks the
artifact /Contents (PMT) string in the page streams byte-for-byte at
the same length so no stamp token survives embedded either.

Proofs for each cleaned file:
- word diff against the raw file drops exactly the PMT tokens and
  adds nothing;
- stamp-token scan of the cleaned text layer and of every stream;
- pixel diff raw vs cleaned confined to the top-right stamp corner
  (x > 560, y < 25 on the QP; x > 575, y < 25 on the MS) on every page;
- a visual montage (raw top-right corners beside cleaned corners, and
  full-page contact sheets) written to work/wph01-2014june/ for the
  mandatory visual inspection of every page.

The examiner report is the official Pearson file
Examiner-reports-Unit-1-(WPH01)-June-2014.pdf (publications code
IA039733) from qualifications.pearson.com.

Sources land in work/sources/ (gitignored).  Raw PMT downloads are kept
in work/wph01-2014june/raw/ for the watermark proof.
"""
import hashlib
import os
import re
import time
from collections import Counter

import fitz
import requests
from PIL import Image, ImageDraw

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
DEST = "/home/z/my-project/work/sources"
RAW = "/home/z/my-project/work/wph01-2014june/raw"
WORK = "/home/z/my-project/work/wph01-2014june"

QP_URL = ("https://pmt.physicsandmathstutor.com/download/Physics/A-level/"
          "Past-Papers/Edexcel-IAL/Unit-1/"
          "June%202014%20(IAL)%20QP%20-%20Unit%201%20Edexcel%20"
          "Physics%20A-level.pdf")
MS_URL = ("https://pmt.physicsandmathstutor.com/download/Physics/A-level/"
          "Past-Papers/Edexcel-IAL/Unit-1/"
          "June%202014%20(IAL)%20MS%20-%20Unit%201%20Edexcel%20"
          "Physics%20A-level.pdf")
ER_URL = ("https://qualifications.pearson.com/content/dam/pdf/"
          "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
          "Examiner-reports-Unit-1-(WPH01)-June-2014.pdf")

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


def pixel_diff_confined(raw_path, clean_path, x_min, y_max=25.0):
    """Every differing pixel must sit in the stamp corner."""
    raw = fitz.open(raw_path)
    clean = fitz.open(clean_path)
    assert len(raw) == len(clean)
    zoom = 2.0
    worst = []
    for i in range(len(raw)):
        pr = raw[i].get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        pc = clean[i].get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        assert (pr.width, pr.height, pr.n) == (pc.width, pc.height, pc.n)
        sr, sc = pr.samples, pc.samples
        n = pr.n
        diffs = 0
        for y in range(pr.height):
            base = y * pr.width * n
            for x in range(pr.width):
                o = base + x * n
                if sr[o:o + n] != sc[o:o + n]:
                    diffs += 1
                    px, py = x / zoom, y / zoom
                    assert px > x_min and py < y_max, \
                        (raw_path, i + 1, px, py)
        worst.append(diffs)
    print("pixel diff confined", raw_path, "diff px per page", worst)
    assert all(d > 0 for d in worst), "stamp removal changed no pixels"
    raw.close()
    clean.close()


def montage(raw_path, clean_path, out_path, corner_w=90):
    """Top-right corner of every page, raw above cleaned, labelled."""
    raw = fitz.open(raw_path)
    clean = fitz.open(clean_path)
    zoom = 2.0
    tiles = []
    for i in range(len(raw)):
        for doc, tag in ((raw, "raw"), (clean, "clean")):
            r = doc[i].rect
            clip = fitz.Rect(r.width - corner_w, 0, r.width, 42)
            pix = doc[i].get_pixmap(matrix=fitz.Matrix(zoom, zoom),
                                    clip=clip)
            img = Image.frombytes("RGB", (pix.width, pix.height),
                                  pix.samples)
            tiles.append((i + 1, tag, img))
    cols = 4
    tw = max(t[2].width for t in tiles) + 8
    th = max(t[2].height for t in tiles) + 22
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), "white")
    dr = ImageDraw.Draw(sheet)
    for k, (pno, tag, img) in enumerate(tiles):
        x, y = (k % cols) * tw, (k // cols) * th
        dr.text((x + 4, y + 4), "p%d %s" % (pno, tag), fill="black")
        sheet.paste(img, (x + 4, y + 20))
        dr.rectangle([x + 3, y + 19, x + 4 + img.width,
                      y + 20 + img.height], outline="grey")
    sheet.save(out_path)
    print("montage", out_path, sheet.size)
    raw.close()
    clean.close()


def contact_sheet(path, out_path, cols=4):
    """Every page at low resolution for the visual gate."""
    doc = fitz.open(path)
    zoom = 0.55
    imgs = []
    for i in range(len(doc)):
        pix = doc[i].get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        imgs.append(Image.frombytes("RGB", (pix.width, pix.height),
                                    pix.samples))
    tw = max(im.width for im in imgs) + 8
    th = max(im.height for im in imgs) + 22
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), "white")
    dr = ImageDraw.Draw(sheet)
    for k, img in enumerate(imgs):
        x, y = (k % cols) * tw, (k // cols) * th
        dr.text((x + 4, y + 4), "page %d" % (k + 1), fill="black")
        sheet.paste(img, (x + 4, y + 20))
    sheet.save(out_path)
    print("contact sheet", out_path, sheet.size)
    doc.close()


def clean_pmt(raw_path, out_path, expect_pages, x_min):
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
    for p in doc:
        assert b"/Contents (PMT)" in p.read_contents(), p.number
        pmt = [w for w in p.get_text("words") if w[4] == "PMT"]
        assert len(pmt) == 1 and pmt[0][0] > x_min and pmt[0][3] < 25, \
            (p.number + 1, pmt)
    for xref in targets:
        doc.update_stream(xref, b"")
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
    for xref in range(1, doc.xref_length()):
        s = doc.xref_stream(xref) or b""
        assert b"(PMT)" not in s and b"physicsandmath" not in s.lower(), xref
    print("clean OK", out_path, os.path.getsize(out_path),
          hashlib.sha256(open(out_path, "rb").read()).hexdigest())
    pixel_diff_confined(raw_path, out_path, x_min)
    stem = os.path.basename(out_path).replace(".pdf", "")
    montage(raw_path, out_path,
            os.path.join(WORK, stem + "-corner-montage.png"))
    contact_sheet(raw_path, os.path.join(WORK, stem + "-raw-contact.png"))
    contact_sheet(out_path,
                  os.path.join(WORK, stem + "-clean-contact.png"))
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
                   os.path.join(DEST, "wph01-2014-june-qp.pdf"), 28, 560)
    t = re.sub(r"\s+", " ", "".join(p.get_text() for p in qp))
    for s in ("WPH01/01", "Physics on the Go",
              "Tuesday 20 May 2014", "P42926XA",
              "total mark for this paper is 80",
              "TOTAL FOR SECTION A = 10 MARKS",
              "TOTAL FOR SECTION B = 70 MARKS", "Write your name here"):
        assert s in t, s
    qp.close()

    ms = clean_pmt(os.path.join(RAW, "ms-pmt.pdf"),
                   os.path.join(DEST, "wph01-2014-june-ms.pdf"), 16, 575)
    t = re.sub(r"\s+", " ", "".join(p.get_text() for p in ms))
    for s in ("Mark Scheme (Results)", "Summer 2014", "WPH01",
              "Physics on the Go", "IA039735"):
        assert s in t, s
    ms.close()

    er_path = os.path.join(DEST, "wph01-2014-june-er.pdf")
    save(er_path, open(os.path.join(RAW, "er-pearson.pdf"), "rb").read())
    er = fitz.open(er_path)
    t = re.sub(r"\s+", " ", "".join(p.get_text() for p in er))
    assert len(er) == 64, len(er)
    for s in ("Examiners", "June 2014", "WPH01", "IA039733"):
        assert s in t, s
    assert "PMT" not in [w[4] for p in er for w in p.get_text("words")]
    er.close()
    print("ALL SOURCES OK")


if __name__ == "__main__":
    main()
