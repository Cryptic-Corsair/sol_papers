"""Clean the 14 raw WPH02 question papers into the final archive.

Handles two stamp classes found during the 2026-11 audit:
  1. text stamps in the top band (PMT / www / com fragments /
     www.dynamicpapers.com), removed with text redaction while images
     and vector art are left untouched;
  2. image stamps in the top corner band (the shawonnotes.com 320x56
     banner on 2014 June), removed with image redaction limited to the
     exact stamp rectangle.

Every processed file is word-diffed against the raw original so the
audit can prove nothing but stamp content disappeared. Cleaned files go
to work/qp-archive/wph02/<key>.pdf with a per-file manifest entry.
"""
import glob
import hashlib
import json
import os
import re

import fitz

RAW = "work/qp-archive/wph02/raw"
OUT = "work/qp-archive/wph02"

STAMP_TOKENS = {"www", "com", ".com", "net", "org", "dynamicpapers",
                "www.dynamicpapers.com", "pmt", "physicsandmathstutor",
                "physicsandmaths", "physics & maths tutor", "shawonnotes",
                "downloaded from", "downloadedfrom"}
DOMAIN_RE = re.compile(
    r"(dynamicpapers|physicsandmaths|physics\s*and\s*maths|xtremepapers|"
    r"savemyexams|bestexamhelp|gceguide|papersdaddy|pastpaperhub|shawonnotes|"
    r"www\.|\.com\b|\.net\b|\.org\b)", re.I)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_text_stamps(page):
    rects = []
    for block in page.get_text("dict").get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                t = span.get("text", "")
                s = t.strip()
                if not s:
                    continue
                if span["bbox"][1] < 50 and (s.lower() in STAMP_TOKENS
                                             or DOMAIN_RE.search(t)):
                    rects.append(fitz.Rect(span["bbox"]))
    return rects


def find_image_stamps(page):
    rects = []
    for info in page.get_image_info(xrefs=True):
        x0, y0, x1, y1 = info["bbox"]
        w, h = x1 - x0, y1 - y0
        # corner banner geometry seen on the 2014 June file
        if (y0 < 50 and y1 < 60) and 20 < h < 45 and w > 100:
            rects.append(fitz.Rect(x0, y0, x1, y1))
    return rects


def words(page):
    return [(round(w[0], 1), round(w[1], 1), w[4]) for w in page.get_text("words")]


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    for raw_path in sorted(glob.glob(f"{RAW}/*.pdf")):
        key = os.path.basename(raw_path).replace(".pdf", "")
        final_path = os.path.join(OUT, key + ".pdf")

        src = fitz.open(raw_path)
        # snapshot words before
        before = {p: words(src[p]) for p in range(src.page_count)}
        removed_text, removed_img = 0, 0
        for pno in range(src.page_count):
            page = src[pno]
            trects = find_text_stamps(page)
            irects = find_image_stamps(page)
            for r in trects + irects:
                page.add_redact_annot(fitz.Rect(
                    r.x0 - 2, r.y0 - 2, r.x1 + 2, r.y1 + 2))
            if trects or irects:
                page.apply_redactions(
                    images=(fitz.PDF_REDACT_IMAGE_REMOVE if irects
                            else fitz.PDF_REDACT_IMAGE_NONE),
                    graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                    text=fitz.PDF_REDACT_TEXT_REMOVE,
                )
            removed_text += len(trects)
            removed_img += len(irects)

        tmp = final_path + ".tmp"
        src.save(tmp, garbage=4, deflate=True)
        src.close()
        os.replace(tmp, final_path)

        # verification pass on the saved file
        chk = fitz.open(final_path)
        assert chk.page_count == len(before), f"{key}: page count changed"
        diffs = []
        for p in range(chk.page_count):
            wa, wb = words(chk[p]), before[p]
            if wa != wb:
                # every difference must be a removed stamp word
                dropped = [w for w in wb if w not in wa]
                added = [w for w in wa if w not in wb]
                if added:
                    diffs.append({"page": p + 1, "added": added})
                if dropped:
                    stamps_dropped = all(
                        d[2].strip().lower() in STAMP_TOKENS
                        or DOMAIN_RE.search(d[2]) for d in dropped)
                    if not stamps_dropped:
                        diffs.append({"page": p + 1, "unexpected_drops": dropped})
        stamp_scan = []
        for p in range(chk.page_count):
            stamp_scan += [s for s in
                           [json.dumps({"p": p + 1}, default=str)] if False]
        # explicit re-scan
        rescan = 0
        for p in range(chk.page_count):
            rescan += len(find_text_stamps(chk[p]))
            rescan += len(find_image_stamps(chk[p]))
        chk.close()

        entry = {
            "file": key + ".pdf",
            "source": "papers.xtremepape.rs" if key in
                      {"wph02-2014-jan", "wph02-2015-jan", "wph02-2015-june",
                       "wph02-2016-jan", "wph02-2017-jan", "wph02-2017-june",
                       "wph02-2017-oct", "wph02-2018-jan", "wph02-2018-june",
                       "wph02-2019-jan", "wph02-2019-june"}
                      else ("pmt.physicsandmathstutor.com (PMT stamp absent; "
                            "mirror of Oct 2018 series)" if key ==
                            "wph02-2018-oct"
                            else "noisy-salad-b273.midunas.workers.dev "
                                 "(pastpaperhub mirror)"),
            "raw_sha256": sha256(raw_path),
            "clean_sha256": sha256(final_path),
            "pages": len(before),
            "text_stamps_removed": removed_text,
            "image_stamps_removed": removed_img,
            "word_diff": diffs,
            "rescan_stamp_count": rescan,
            "verdict": "OK" if not diffs and rescan == 0 else "REVIEW",
        }
        manifest.append(entry)
        print(f"{key}: text={removed_text} image={removed_img} "
              f"rescan={rescan} diffs={len(diffs)} -> {entry['verdict']}")

    with open(os.path.join(OUT, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    bad = [m["file"] for m in manifest if m["verdict"] != "OK"]
    print("\nneeding review:", bad if bad else "none")


if __name__ == "__main__":
    main()
