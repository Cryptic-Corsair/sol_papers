"""Remove the PMT corner stamp from the affected solved papers.

Surgical redaction: only spans whose text matches the PMT pattern and whose
bbox sits inside the top margin strip are removed. Any other span intersecting
the redaction rect aborts the run so nothing else can ever be deleted.
"""
import os
import re
from pathlib import Path

import fitz

PAPERS = Path("/home/z/my-project/public/papers")
PAT = re.compile(r"pmt", re.IGNORECASE)

TARGETS = [
    "wph01-2014-june-solved.pdf",
    "wph01-2015-jan-solved.pdf",
    "wph01-2015-june-solved.pdf",
    "wph01-2016-jan-solved.pdf",
    "wph01-2018-jan-solved.pdf",
    "wph01-2018-june-solved.pdf",
    "wph11-2020-jan-solved.pdf",
    "wph11-2023-oct-solved.pdf",
    "wph12-2020-jan-solved.pdf",
]


def spans_of(page):
    d = page.get_text("dict")
    out = []
    for block in d.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                out.append(span)
    return out


def main():
    total = 0
    for name in TARGETS:
        path = PAPERS / name
        doc = fitz.open(path)
        removed = 0
        for pno in range(doc.page_count):
            page = doc[pno]
            rects = []
            for span in spans_of(page):
                text = span.get("text", "")
                if not PAT.search(text):
                    continue
                x0, y0, x1, y1 = span["bbox"]
                if y0 > 110:
                    raise SystemExit(f"{name} p{pno+1}: PMT span outside top margin, abort")
                rects.append(fitz.Rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1))
            if not rects:
                continue
            # Safety gate: nothing except the PMT stamp may touch these rects.
            for span in spans_of(page):
                if PAT.search(span.get("text", "")):
                    continue
                sx0, sy0, sx1, sy1 = span["bbox"]
                for r in rects:
                    if fitz.Rect(sx0, sy0, sx1, sy1).intersects(r):
                        raise SystemExit(
                            f"{name} p{pno+1}: non-PMT span {span.get('text')!r} intersects redact rect, abort"
                        )
            for r in rects:
                page.add_redact_annot(r)
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_NONE,
                graphics=fitz.PDF_REDACT_LINE_ART_NONE,
            )
            removed += len(rects)
        tmp = path.with_suffix(".tmp.pdf")
        doc.save(tmp, garbage=4, deflate=True)
        doc.close()
        os.replace(tmp, path)
        print(f"{name}: removed {removed} stamps")
        total += removed
    print(f"total removed: {total}")


if __name__ == "__main__":
    main()
