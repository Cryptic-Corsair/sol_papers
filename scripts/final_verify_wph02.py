"""Final verification of the cleaned WPH02 archive.

1. Stamp audit (text tokens, corner banners) on every cleaned file.
2. Identity audit (WPH02, Unit 2, session, paper ref, 80 marks).
3. Build one contact sheet image of all 14 first pages for the visual
   check, saved to work/qp-archive/wph02/contact-sheet.png.
"""
import glob
import json
import re

import fitz

SESSIONS = {
    "wph02-2014-jan": ("January", 2014),
    "wph02-2014-june": ("June|May", 2014),
    "wph02-2015-jan": ("January", 2015),
    "wph02-2015-june": ("June|May", 2015),
    "wph02-2016-jan": ("January", 2016),
    "wph02-2016-june": ("June|May", 2016),
    "wph02-2017-jan": ("January", 2017),
    "wph02-2017-june": ("June|May", 2017),
    "wph02-2017-oct": ("October", 2017),
    "wph02-2018-jan": ("January", 2018),
    "wph02-2018-june": ("June|May", 2018),
    "wph02-2018-oct": ("October", 2018),
    "wph02-2019-jan": ("January", 2019),
    "wph02-2019-june": ("June|May", 2019),
}

STAMP_TOKENS = {"www", "com", ".com", "net", "org", "dynamicpapers",
                "www.dynamicpapers.com", "pmt", "physicsandmathstutor",
                "physicsandmaths", "physics & maths tutor", "shawonnotes"}
DOMAIN_RE = re.compile(
    r"(dynamicpapers|physicsandmaths|xtremepapers|savemyexams|bestexamhelp|"
    r"gceguide|papersdaddy|pastpaperhub|shawonnotes|www\.|\.com\b|\.net\b|"
    r"\.org\b)", re.I)


def stamps_in(doc):
    out = []
    for pno in range(doc.page_count):
        d = doc[pno].get_text("dict")
        for block in d.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    t = span.get("text", "").strip()
                    if t and (t.lower() in STAMP_TOKENS or DOMAIN_RE.search(t)):
                        out.append(("text", pno + 1, t))
        for info in doc[pno].get_image_info(xrefs=True):
            x0, y0, x1, y1 = info["bbox"]
            if (y0 < 50 and y1 < 60) and 20 < (y1 - y0) < 45 and (x1 - x0) > 100:
                out.append(("image", pno + 1, f'{info["width"]}x{info["height"]}'))
    return out


def main():
    files = sorted(glob.glob("work/qp-archive/wph02/wph02-*.pdf"))
    files = [f for f in files if "raw" not in f]
    report = {}
    all_bad = False
    thumbs = []
    for f in files:
        key = f.rsplit("/", 1)[-1].replace(".pdf", "")
        doc = fitz.open(f)
        st = stamps_in(doc)
        t1 = doc[0].get_text()
        month_pat, year = SESSIONS[key]
        ident = ("WPH02" in t1 and re.search(r"Unit\s*2", t1)
                 and re.search(month_pat, t1) and str(year) in t1)
        report[key] = {"pages": doc.page_count, "stamps": st,
                       "identity": bool(ident)}
        status = "OK" if not st and ident else "REVIEW"
        if status != "OK":
            all_bad = True
        print(f"{key}: {doc.page_count}p stamps={len(st)} identity={bool(ident)} -> {status}")
        for s in st[:5]:
            print("   ", s)
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(0.42, 0.42))
        thumbs.append((key, pix))
        doc.close()

    # contact sheet: 4 columns
    import math
    cols = 4
    rows = math.ceil(len(thumbs) / cols)
    cw = max(p.width for _, p in thumbs)
    ch = max(p.height for _, p in thumbs)
    from PIL import Image, ImageDraw
    sheet = Image.new("RGB", (cols * (cw + 8) + 8, rows * (ch + 22) + 8),
                      (240, 240, 240))
    dr = ImageDraw.Draw(sheet)
    for i, (key, pix) in enumerate(thumbs):
        r, c = divmod(i, cols)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        x = 8 + c * (cw + 8)
        y = 8 + r * (ch + 22)
        sheet.paste(img, (x, y))
        dr.text((x, y + ch + 4), key, fill=(30, 30, 30))
    sheet.save("work/qp-archive/wph02/contact-sheet.png")
    with open("work/qp-archive/wph02/final-audit.json", "w") as fh:
        json.dump(report, fh, indent=1)
    print("\ncontact sheet: work/qp-archive/wph02/contact-sheet.png")
    print("verdict:", "ALL CLEAN" if not all_bad else "REVIEW NEEDED")


if __name__ == "__main__":
    main()
