"""Remove orphaned dynamicpapers stamp fragments (www / com) from the
WPH02 2016 June solved PDF.

The original QP stamp was a single span "www.dynamicpapers.com". A prior
cleanup removed only the middle fragment, leaving "www" and "com" spans
on every page. This script redacts exactly those spans (top band only,
y0 < 50) with image and line-art redaction disabled so Pearson figures,
margin strips and box borders stay untouched. Saves atomically.
"""
import os
import sys

import fitz

PATH = "public/papers/wph02-2016-june-solved.pdf"
BAK = "work/wph02-2016-june-solved.bak.pdf"


def stamp_spans(page):
    """Return bboxes of stamp fragment spans in the top band."""
    rects = []
    d = page.get_text("dict")
    for block in d.get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                t = span["text"].strip().lower()
                if not t:
                    continue
                if span["bbox"][1] < 50 and t in {
                    "www", "com", ".com", "dynamicpapers",
                    "www.dynamicpapers.com", "www . dynamicpapers . com",
                }:
                    rects.append(fitz.Rect(span["bbox"]))
    return rects


def main(path):
    doc = fitz.open(path)
    removed = 0
    for pno in range(doc.page_count):
        page = doc[pno]
        rects = stamp_spans(page)
        for r in rects:
            pad = fitz.Rect(r.x0 - 1.5, r.y0 - 1.5, r.x1 + 1.5, r.y1 + 1.5)
            page.add_redact_annot(pad)
        if rects:
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_NONE,
                graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                text=fitz.PDF_REDACT_TEXT_REMOVE,
            )
            removed += len(rects)
            print(f"page {pno+1}: removed {len(rects)} stamp span(s)")
    print(f"total spans removed: {removed}")

    os.makedirs("work", exist_ok=True)
    tmp = path + ".tmp"
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    os.replace(tmp, path)
    print(f"saved: {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else PATH)
