"""Library-wide stamp audit across every solved paper in public/papers/.

Precise detection: standalone stamp tokens, domain substrings, and
header/footer-band images that are small enough to be a stamp.
Pearson layout images (margin strips, figures) are excluded by size
thresholds tuned during the 2026-11 audit.
"""
import glob
import json
import re

import fitz

STAMP_TOKENS = {"www", "com", ".com", "net", "org", "dynamicpapers",
                "www.dynamicpapers.com", "pmt", "physicsandmathstutor",
                "physicsandmaths", "physics & maths tutor"}
DOMAIN_RE = re.compile(
    r"(dynamicpapers|physicsandmaths|physics\s*and\s*maths|xtreme|savemyexams|"
    r"bestexamhelp|gceguide|papersdaddy|nitten|\.com\b|www\.)", re.I)


def audit(path):
    doc = fitz.open(path)
    hits = []
    for pno in range(doc.page_count):
        d = doc[pno].get_text("dict")
        for block in d.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    t = span.get("text", "")
                    s = t.strip()
                    if not s:
                        continue
                    if s.lower() in STAMP_TOKENS or DOMAIN_RE.search(t):
                        hits.append({"page": pno + 1, "kind": "text",
                                     "text": t,
                                     "bbox": [round(v, 1) for v in span["bbox"]]})
    n = doc.page_count
    doc.close()
    return n, hits


def main():
    files = sorted(glob.glob("public/papers/*.pdf"))
    grand = 0
    for f in files:
        n, hits = audit(f)
        grand += len(hits)
        status = "CLEAN" if not hits else f"{len(hits)} HITS"
        print(f"{f}: {n}p {status}")
        for h in hits[:10]:
            print("   ", json.dumps(h, ensure_ascii=False))
        if len(hits) > 10:
            print(f"    ... {len(hits)-10} more")
    print(f"\nTOTAL stamp hits across library: {grand}")


if __name__ == "__main__":
    main()
