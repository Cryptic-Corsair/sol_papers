"""Remove the PMT corner stamp from the blank question papers in public/qp.

Mirrors the proven remove_pmt_stamp.py recipe that cleaned the same nine
papers' solved counterparts (tight span bbox +/-1px, abort if the stamp sits
outside the top margin, abort if any non-PMT span touches the redact rect,
images and line art preserved). Two extra gates verify the surgery:

  - word diff: the only text lost on any page is the word "PMT"
  - pixel diff: at 100 dpi the only pixels that changed sit inside the
    stamp bbox expanded by 4 px
"""
import os
import re
from pathlib import Path

import fitz
import numpy as np

QPS = Path("/home/z/my-project/public/qp")
PAT = re.compile(r"pmt", re.IGNORECASE)

TARGETS = [
    "wph01-2014-june-qp.pdf",
    "wph01-2015-jan-qp.pdf",
    "wph01-2015-june-qp.pdf",
    "wph01-2016-jan-qp.pdf",
    "wph01-2018-jan-qp.pdf",
    "wph01-2018-june-qp.pdf",
    "wph11-2020-jan-qp.pdf",
    "wph11-2023-oct-qp.pdf",
    "wph12-2020-jan-qp.pdf",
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


def render(page, dpi=100):
    pix = page.get_pixmap(dpi=dpi)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]


def main():
    total = 0
    for name in TARGETS:
        path = QPS / name
        doc = fitz.open(path)
        changed_pages = []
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

            before_words = page.get_text("words")
            before_pix = render(page)
            for r in rects:
                page.add_redact_annot(r)
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_NONE,
                graphics=fitz.PDF_REDACT_LINE_ART_NONE,
            )

            # Word diff: only "pmt" words may disappear.
            after_words = page.get_text("words")
            def wordset(words):
                return [(round(w[0]), round(w[1]), w[4]) for w in words]
            lost = [w for w in wordset(before_words) if w not in wordset(after_words)]
            gained = [w for w in wordset(after_words) if w not in wordset(before_words)]
            if gained or any(w[2].strip().lower() != "pmt" for w in lost):
                raise SystemExit(
                    f"{name} p{pno+1}: unexpected text change lost={lost} gained={gained}, abort"
                )

            # Pixel diff: changes must stay inside the stamp neighbourhood.
            after_pix = render(page)
            diff = np.any(before_pix != after_pix, axis=2)
            ys, xs = np.nonzero(diff)
            if ys.size:
                stamp_zone = np.zeros_like(diff)
                for r in rects:
                    sx0, sy0, sx1, sy1 = r.x0 * 100 / 72, r.y0 * 100 / 72, r.x1 * 100 / 72, r.y1 * 100 / 72
                    stamp_zone[
                        max(0, int(sy0) - 4) : int(sy1) + 4,
                        max(0, int(sx0) - 4) : int(sx1) + 4,
                    ] = True
                outside = int(np.count_nonzero(diff & ~stamp_zone))
                if outside:
                    raise SystemExit(
                        f"{name} p{pno+1}: {outside} pixels changed outside stamp zone, abort"
                    )
            changed_pages.append(pno + 1)
        tmp = path.with_suffix(".tmp.pdf")
        doc.save(tmp, garbage=4, deflate=True)
        doc.close()
        os.replace(tmp, path)
        print(f"{name}: removed {len(changed_pages)} stamps (pages {changed_pages[0]}..{changed_pages[-1]})")
        total += len(changed_pages)
    print(f"total removed: {total}")


if __name__ == "__main__":
    main()
