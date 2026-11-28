"""Fetch the official WPH02/01 June 2017 (Summer 2017) mark scheme.

Primary source: qualifications.pearson.com (Pearson's own site, authoritative).
Fallback: papers.xtremepape.rs with the correct "Markscheme-Unit2(...)" naming.

Identity verification before acceptance:
  * "Mark Scheme (Results)" title
  * "Summer 2017" session string
  * WPH02 paper code, "Physics at Work"
  * publication code WPH02_01 rms 20170816 (Pearson file name / inside text)
"""
import sys

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
DEST = "/home/z/my-project/work/sources/wph02-2017-june-ms.pdf"

CANDIDATES = [
    ("Pearson official",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20170816.pdf"),
    ("XtremePapers",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2017%20Jun/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2017.pdf"),
    ("XtremePapers alt dir",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2017%20June/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2017.pdf"),
]


def verify(path):
    try:
        doc = fitz.open(path)
    except Exception as e:
        return False, f"not a PDF: {e}"
    text = "".join(p.get_text() for p in doc)
    n = doc.page_count
    doc.close()
    checks = {
        "title_mark_scheme_results": "Mark Scheme (Results)" in text,
        "summer_2017": ("Summer 2017" in text) or ("June 2017" in text),
        "wph02_code": "WPH02" in text,
        "physics_at_work": "Physics at Work" in text,
        "not_qp": "Write your name here" not in text,
        "pub_1706": ("WPH02_01" in text),
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity checks failed: {bad}"
    has_1706 = "1706" in text
    return True, f"ok pages={n} token1706={has_1706}"


def fetch(url):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=120)
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    ct = r.headers.get("content-type", "")
    if "pdf" not in ct.lower() and not r.content[:5].startswith(b"%PDF"):
        return None, f"content-type {ct}"
    with open(DEST, "wb") as fh:
        fh.write(r.content)
    return len(r.content), "ok"


def main():
    for label, url in CANDIDATES:
        size, msg = fetch(url)
        if size is None:
            print(f"[miss] {label}: {msg}")
            continue
        ok, vmsg = verify(DEST)
        if ok:
            print(f"[OK] {label}: {size} bytes")
            print(f"     {vmsg}")
            print(f"     {url}")
            return 0
        print(f"[REJ] {label}: {vmsg}")
    print("All candidates failed.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
