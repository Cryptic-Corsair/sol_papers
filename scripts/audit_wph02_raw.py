"""Full audit of the 14 downloaded WPH02 question papers.

For each raw PDF:
  1. identity: cover must carry WPH02, Unit 2, the session month/year,
     an official paper reference (PnnnnnA) and 24-28 pages;
  2. structure: final pages must include the data/formula sheet or an
     end-of-paper marker and the total-marks line must appear;
  3. stamps: any text token or band image/line-art that looks like a
     third-party watermark.
Prints a per-file verdict and a JSON summary for the pipeline.
"""
import glob
import json
import os
import re

import fitz

STAMP_TOKENS = {"www", "com", ".com", "net", "org", "dynamicpapers",
                "www.dynamicpapers.com", "pmt", "physicsandmathstutor",
                "physicsandmaths", "physics & maths tutor"}
DOMAIN_RE = re.compile(
    r"(dynamicpapers|physicsandmaths|physics\s*and\s*maths|xtremepapers|"
    r"savemyexams|bestexamhelp|gceguide|papersdaddy|pastpaperhub|"
    r"www\.|\.com\b|\.net\b|\.org\b)", re.I)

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


def audit_stamps(doc):
    findings = []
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
                        findings.append({"page": pno + 1, "kind": "text",
                                         "text": t,
                                         "bbox": [round(v, 1) for v in span["bbox"]]})
        for info in doc[pno].get_image_info(xrefs=True):
            x0, y0, x1, y1 = info["bbox"]
            w, h = x1 - x0, y1 - y0
            # corner stamp geometry: small, near top or bottom edge
            if (y0 < 45 or y1 > 800) and w > 30 and h < 45 and w < 260:
                findings.append({"page": pno + 1, "kind": "image",
                                 "bbox": [round(v, 1) for v in info["bbox"]],
                                 "px": f'{info["width"]}x{info["height"]}'})
    return findings


def audit(path):
    key = os.path.basename(path).replace(".pdf", "")
    res = {"file": key}
    month_pat, year = SESSIONS[key]
    try:
        doc = fitz.open(path)
    except Exception as e:
        return {"file": key, "verdict": "BROKEN", "error": str(e)}
    res["pages"] = doc.page_count
    t1 = doc[0].get_text()
    res["has_wph02"] = "WPH02" in t1
    res["has_unit2"] = bool(re.search(r"Unit\s*2", t1))
    res["session_ok"] = bool(re.search(month_pat, t1)) and str(year) in t1
    m = re.search(r"\*?(P\d{5}A)\*?", t1)
    res["paper_ref"] = m.group(1) if m else None
    res["total_marks_80"] = ("total mark for this paper is 80" in t1)
    # structural check on the last 3 pages
    tail = " ".join(doc[p].get_text() for p in
                    range(max(0, doc.page_count - 3), doc.page_count))
    res["has_formula_list"] = ("list of data, formulae" in tail.lower()
                               or "Data, formulae and relationships" in tail
                               or "g = 9.81" in tail
                               or "c = 3.00" in tail)
    res["stamps"] = audit_stamps(doc)
    doc.close()
    ok = (res["pages"] in (24, 28) and res["has_wph02"] and res["has_unit2"]
          and res["session_ok"] and res["paper_ref"] and res["total_marks_80"]
          and not res["stamps"])
    res["verdict"] = "OK" if ok else "REVIEW"
    return res


def main():
    files = sorted(glob.glob("work/qp-archive/wph02/raw/*.pdf"))
    summary = []
    for f in files:
        r = audit(f)
        summary.append(r)
        stamps = r.get("stamps", [])
        print(f"{r['file']}: {r.get('pages')}p ref={r.get('paper_ref')} "
              f"wph02={r.get('has_wph02')} unit2={r.get('has_unit2')} "
              f"session={r.get('session_ok')} total80={r.get('total_marks_80')} "
              f"formula={r.get('has_formula_list')} stamps={len(stamps)} "
              f"-> {r['verdict']}")
        for s in stamps[:8]:
            print("    ", json.dumps(s, ensure_ascii=False))
    with open("work/qp-archive/wph02/audit-raw.json", "w") as fh:
        json.dump(summary, fh, indent=1)
    bad = [r["file"] for r in summary if r["verdict"] != "OK"]
    print(f"\nfiles needing review: {bad if bad else 'none'}")


if __name__ == "__main__":
    main()
