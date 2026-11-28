"""Scan every solved paper for PMT branding: text spans, images, line art.

Writes a detailed report to work/pmt_scan.json and prints a compact summary.
"""
import json
import re
from pathlib import Path

import fitz

PAPERS = Path("/home/z/my-project/public/papers")
OUT = Path("/home/z/my-project/work/pmt_scan.json")

# Substring level patterns, case insensitive. Every hit is logged with its
# full span text so false positives can be judged by eye afterwards.
PATTERNS = [
    re.compile(r"pmt", re.IGNORECASE),
    re.compile(r"physicsandmaths", re.IGNORECASE),
    re.compile(r"physics\s*(&|and)\s*maths", re.IGNORECASE),
    re.compile(r"p\s*&\s*m\s*t", re.IGNORECASE),
]


def text_hits(page):
    hits = []
    d = page.get_text("dict")
    for block in d.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                t = span.get("text", "")
                if not t.strip():
                    continue
                for pat in PATTERNS:
                    if pat.search(t):
                        x0, y0, x1, y1 = span["bbox"]
                        hits.append(
                            {
                                "kind": "text",
                                "page_area": "top" if y0 < 110 else ("bottom" if y1 > 770 else "body"),
                                "bbox": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
                                "text": t.strip()[:70],
                                "font": span.get("font", "?"),
                                "size": round(span.get("size", 0), 1),
                            }
                        )
                        break
    return hits


def image_hits(page):
    hits = []
    try:
        infos = page.get_image_info()
    except Exception:
        infos = []
    for info in infos:
        x0, y0, x1, y1 = info["bbox"]
        # Anything sitting in the header strip or footer strip is suspicious.
        # Full page scans are ignored here (they are reported separately).
        if y1 <= 110 or y0 >= 770:
            hits.append(
                {
                    "kind": "image",
                    "page_area": "top" if y1 <= 110 else "bottom",
                    "bbox": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
                    "px": [info.get("width"), info.get("height")],
                }
            )
    return hits


def lineart_hits(page):
    hits = []
    try:
        ds = page.get_drawings()
    except Exception:
        ds = []
    for dr in ds:
        r = dr["rect"]
        x0, y0, x1, y1 = r.x0, r.y0, r.x1, r.y1
        # Small vector clusters confined to the header or footer strip.
        if (y1 <= 110 or y0 >= 770) and (x1 - x0) < 250 and (y1 - y0) < 80:
            hits.append(
                {
                    "kind": "lineart",
                    "page_area": "top" if y1 <= 110 else "bottom",
                    "bbox": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
                    "items": len(dr.get("items", [])),
                    "fill": str(dr.get("fill")),
                    "stroke": str(dr.get("color")),
                }
            )
    return hits


def full_page_scan_images(page):
    """Count images that cover most of the page (scanned pages)."""
    n = 0
    try:
        infos = page.get_image_info()
    except Exception:
        return n
    for info in infos:
        x0, y0, x1, y1 = info["bbox"]
        if (x1 - x0) > 450 and (y1 - y0) > 600:
            n += 1
    return n


def main():
    report = {}
    for pdf in sorted(PAPERS.glob("*.pdf")):
        doc = fitz.open(pdf)
        per_file = {"pages": doc.page_count, "hits": [], "full_page_image_pages": []}
        for pno in range(doc.page_count):
            page = doc[pno]
            hits = text_hits(page) + image_hits(page) + lineart_hits(page)
            for h in hits:
                h["page"] = pno + 1
            per_file["hits"].extend(hits)
            if full_page_scan_images(page) > 0:
                per_file["full_page_image_pages"].append(pno + 1)
        report[pdf.name] = per_file
        doc.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2))

    print(f"{'file':38} {'pages':>5} {'hits':>5}  detail")
    for name, data in report.items():
        kinds = {}
        for h in data["hits"]:
            key = h["kind"] + ":" + h["page_area"]
            kinds[key] = kinds.get(key, 0) + 1
        detail = ", ".join(f"{k}x{v}" for k, v in sorted(kinds.items())) or "-"
        print(f"{name:38} {data['pages']:>5} {len(data['hits']):>5}  {detail}")

    print()
    print("Text hit samples (first 40):")
    shown = 0
    for name, data in report.items():
        for h in data["hits"]:
            if h["kind"] != "text":
                continue
            print(f"  {name} p{h['page']} [{h['page_area']}] {h['text']!r} font={h['font']} size={h['size']} bbox={h['bbox']}")
            shown += 1
            if shown >= 40:
                break
        if shown >= 40:
            break
    print(f"\nFull report written to {OUT}")


if __name__ == "__main__":
    main()
