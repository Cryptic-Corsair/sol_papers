"""Exhaustive watermark scan: text spans, images, and line-art clusters.

Flags any text matching site/domain markers in the full page, plus any
image or vector drawing cluster inside header/footer bands where site
URL stamps usually live. Prints a per-page report.
"""
import json
import re
import sys

import fitz

MARKERS = re.compile(
    r"(www|\.com|\.net|\.org|dynamic|paper|physicsandmaths|physics\s*and\s*maths|pmt|"
    r"xtremepapers|pastpapers|exam.?solutions|savemyexams|bestexamhelp|"
    r"online.?exam|free.?exam|downloaded|download\s*from|visit|site)",
    re.IGNORECASE,
)

# standalone stamp fragments (exact span text after strip)
STAMP_TOKENS = {"www", "com", ".com", "net", "org", "dynamicpapers",
                "www.dynamicpapers.com", "pmt", "physicsandmathstutor",
                "physics & maths tutor", "physicsandmaths"}

BAND_TOP = 110   # header band (pt) for A4 portrait
BAND_BOT = 770   # footer band (pt)


def scan_page(page, pno):
    findings = []

    # 1) text spans anywhere on the page
    d = page.get_text("dict")
    for block in d.get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                t = span.get("text", "")
                if not t or not t.strip():
                    continue
                stripped = t.strip()
                if stripped.lower() in STAMP_TOKENS or MARKERS.search(t):
                    findings.append({
                        "kind": "text",
                        "page": pno,
                        "bbox": [round(v, 1) for v in span["bbox"]],
                        "text": t,
                        "font": span.get("font"),
                        "size": round(span.get("size", 0), 1),
                    })

    # 2) images inside header/footer bands
    for info in page.get_image_info(xrefs=True):
        x0, y0, x1, y1 = info["bbox"]
        h = y1 - y0
        w = x1 - x0
        in_band = (y0 < BAND_TOP or y1 > BAND_BOT)
        if in_band and w > 30:
            findings.append({
                "kind": "image",
                "page": pno,
                "bbox": [round(v, 1) for v in info["bbox"]],
                "size_px": f'{info["width"]}x{info["height"]}',
                "xref": info.get("xref"),
            })

    # 3) drawings inside header/footer bands (line-art stamps)
    try:
        drawings = page.get_drawings()
    except Exception:
        drawings = []
    hits = []
    for dr in drawings:
        r = dr["rect"]
        if r.y0 < BAND_TOP or r.y1 > BAND_BOT:
            # ignore tiny decorative rules that span full width (page borders)
            if (r.x1 - r.x0) > 400 and (r.y1 - r.y0) < 6:
                continue
            if (r.x1 - r.x0) > 500 and (r.y1 - r.y0) > 700:
                continue
            hits.append(dr)
    if hits:
        for dr in hits[:8]:
            r = dr["rect"]
            findings.append({
                "kind": "lineart",
                "page": pno,
                "bbox": [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)],
                "items": len(dr.get("items", [])),
            })
    return findings


def main(path):
    doc = fitz.open(path)
    import os
    print(f"file={path} pages={doc.page_count} size={os.path.getsize(path)}")
    meta = doc.metadata
    print("metadata:", json.dumps({k: v for k, v in meta.items() if v}))
    total = 0
    for pno in range(doc.page_count):
        page = doc[pno]
        f = scan_page(page, pno + 1)
        for item in f:
            total += 1
            print(json.dumps(item, ensure_ascii=False))
    print(f"TOTAL FINDINGS: {total}")
    doc.close()


if __name__ == "__main__":
    main(sys.argv[1])
