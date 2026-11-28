"""Final pass: strip the em dash from wph11-2023-june metadata, then render
every page of every solved paper to prove structural integrity."""
import os
from pathlib import Path

import fitz

PAPERS = Path("/home/z/my-project/public/papers")

# 1. Metadata title fix on the June 2023 paper.
target = PAPERS / "wph11-2023-june-solved.pdf"
doc = fitz.open(target)
meta = dict(doc.metadata or {})
if meta.get("title") and ("\u2014" in meta["title"] or "\u2013" in meta["title"]):
    meta["title"] = meta["title"].replace("\u2014", ",").replace("\u2013", ",")
    meta["title"] = meta["title"].replace(", worked in the paper", ", worked in the paper")
    doc.set_metadata(meta)
try:
    xmp = doc.get_xml_metadata() or ""
    if "\u2014" in xmp or "\u2013" in xmp:
        doc.set_xml_metadata(xmp.replace("\u2014", ",").replace("\u2013", ","))
        print("xmp dash removed")
except Exception as exc:
    print("xmp untouched:", exc)
tmp = target.with_suffix(".tmp.pdf")
doc.save(tmp, deflate=True)
doc.close()
os.replace(tmp, target)
print("metadata title:", fitz.open(target).metadata.get("title"))

# 2. Full render integrity check: every page of every paper must render and
# carry ink (non-white pixels somewhere).
total_pages = 0
blank = []
for f in sorted(PAPERS.glob("*.pdf")):
    doc = fitz.open(f)
    for pno in range(doc.page_count):
        pix = doc[pno].get_pixmap(matrix=fitz.Matrix(0.5, 0.5), alpha=False)
        samples = pix.samples
        ink = False
        # stride through the buffer, enough to prove ink exists
        for i in range(0, len(samples), 997 * 3):
            if samples[i] < 245 or samples[i + 1] < 245 or samples[i + 2] < 245:
                ink = True
                break
        total_pages += 1
        if not ink:
            blank.append(f"{f.name} p{pno+1}")
    doc.close()
print(f"rendered {total_pages} pages across 20 papers")
print("blank pages:", blank or "none")
