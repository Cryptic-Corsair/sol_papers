"""Stamp scan for the downloaded new-spec mark schemes — the playbook
rule that no third-party mark survives in a shipped PDF. Checks per page:
text spans that look like URLs/domains, image banners in the top band,
and the light-grey vector outline stamp class from the PDFium incident
(many small path items in a low strip)."""
import re
import sys

import fitz

FILES = [
    "work/ms-archive/wph11-2023-oct.pdf",
    "work/ms-archive/wph11-2023-june.pdf",
    "work/ms-archive/wph11-2022-jan.pdf",
    "work/ms-archive/wph11-2020-june.pdf",
    "work/ms-archive/wph11-2020-jan.pdf",
    "work/ms-archive/wph12-2021-jun.pdf",
    "work/ms-archive/wph12-2021-jan.pdf",
    "work/ms-archive/wph12-2020-june.pdf",
    "work/ms-archive/wph12-2020-jan.pdf",
]

URLISH = re.compile(r"(www\.|https?://|\.com|\.rs\b|\.net\b|\.org\b|downloaded\s+from|pmt\b)", re.I)

bad = 0
for path in FILES:
    doc = fitz.open(path)
    hits = []
    for pno, page in enumerate(doc):
        # text stamps
        for x0, y0, x1, y1, text, *_ in page.get_text("blocks"):
            if URLISH.search(text or ""):
                hits.append(f"p{pno+1} text {text.strip()[:60]!r}")
        # image banners near the top/bottom edges
        for img in page.get_images(full=True):
            pass  # positions checked via page.get_image_rects below
        for xref in {img[0] for img in page.get_images(full=True)}:
            for r in page.get_image_rects(xref):
                if r.y0 < 55 or r.y1 > page.rect.height - 30:
                    hits.append(f"p{pno+1} image at {r}")
        # vector stamp cluster: many path items inside one low strip
        try:
            draws = page.get_drawings()
        except Exception:
            draws = []
        strip = [d for d in draws if d["rect"].y1 > page.rect.height - 28]
        if len(strip) > 60:
            hits.append(f"p{pno+1} {len(strip)} bottom-band paths (vector stamp class)")
    doc.close()
    if hits:
        bad += 1
        print(f"[STAMP?] {path}")
        for h in hits[:8]:
            print(f"    {h}")
    else:
        print(f"[clean] {path}")
sys.exit(1 if bad else 0)
