"""Full health sweep: every page of every shipped paper + archive QP.

Flags per page:
  - word_count below threshold (blank / erased page, the over-redaction failure mode)
  - ink fraction (non-white pixels) below threshold
  - watermark token remnants (xtremepapers / pmt / physicsandmathstutor / savemyexams etc.)
  - document metadata suspicious strings

Usage: python3 scripts/health_sweep_full.py [root ...]
"""
import sys
import re
from pathlib import Path

import fitz
import numpy as np

TOKENS = [
    "xtremepapers", "xpapers", "papers.xtreme", ".com/papers",
    "physicsandmathstutor", "mathsmadeeasy", "pmt.education",
    "savemyexams", "exam-mate", "freeexampapers", "exam-mate.com",
]
WORD_RE = re.compile(r"[A-Za-z]{2,}")

def ink_fraction(page, dpi=40):
    pix = page.get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72), alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8)
    return float((arr < 200).mean())

def scan(path: Path):
    doc = fitz.open(path)
    flags = []
    meta = {k: v for k, v in (doc.metadata or {}).items() if v}
    for k, v in meta.items():
        for t in TOKENS:
            if t in str(v).lower():
                flags.append(f"meta[{k}]~{t}")
    try:
        xmp = doc.get_xml_metadata() or ""
    except Exception:
        xmp = ""
    for t in TOKENS:
        if t in xmp.lower():
            flags.append(f"xmp~{t}")
    for pno in range(doc.page_count):
        page = doc[pno]
        text = page.get_text("text")
        words = WORD_RE.findall(text)
        nwords = len(words)
        ink = ink_fraction(page)
        tag = None
        if nwords < 30 and ink < 0.004:
            tag = f"p{pno + 1} BLANK(words={nwords},ink={ink:.4f})"
        elif pno == 0 and nwords < 60:
            tag = f"p1 thin(words={nwords},ink={ink:.4f})"
        low = text.lower()
        for t in TOKENS:
            if t in low:
                flags.append(f"p{pno + 1}token~{t}")
        if tag:
            flags.append(tag)
    n_pages = doc.page_count
    doc.close()
    return n_pages, flags

roots = sys.argv[1:] or [
    "/home/z/my-project/public/papers",
    "/home/z/my-project/work/qp-archive/wph02",
    "/home/z/my-project/work/sources",
]
problems = 0
for root in roots:
    for f in sorted(Path(root).glob("*.pdf")):
        n_pages, flags = scan(f)
        status = "OK " if not flags else "!! "
        if flags:
            problems += 1
        print(f"{status}{Path(f).resolve().relative_to('/home/z/my-project')} pages={n_pages} flags={flags if flags else 'none'}")
print(f"\n=== files with flags: {problems} ===")
