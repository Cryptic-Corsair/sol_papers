"""Fetch the official WPH02/01 June 2019 (Summer 2019) question paper and
mark scheme for the solved-paper build.

Session chosen: WPH02 June 2019 (P54013A booklet), the final old-spec
Unit 2 paper. Sources in priority order per the playbook:
  1. Pearson official (qualifications.pearson.com) for the mark scheme
  2. XtremePapers (papers.xtremepape.rs) for both files
  3. PMT (physicsandmathstutor.com) only as last resort (stamped source)

Identity verification before acceptance, per docs/SOLVED-PAPERS-PLAYBOOK.md
section 3.2. A download is rejected unless the PDF text proves what it is.
"""
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
OUTDIR = "/home/z/my-project/work/sources"
os.makedirs(OUTDIR, exist_ok=True)

XP = "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/2019%20"
PEARSON_MS = ("https://qualifications.pearson.com/content/dam/pdf/"
              "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
              "WPH02_01_rms_2019{d}.pdf")
PMT_MS = ("https://pmt.physicsandmathstutor.com/download/Physics/A-level/"
          "Past-Papers/Edexcel-IAL/Unit-2/"
          "June%202019%20(IAL)%20MS%20-%20Unit%202%20Edexcel%20Physics%20A-level.pdf")

QP_CANDIDATES = [
    ("XtremePapers Jun dir June name", XP + "Jun/Question-paper/Questionpaper-Unit2%28WPH02%29-June2019.pdf"),
    ("XtremePapers June dir June name", XP + "June/Question-paper/Questionpaper-Unit2%28WPH02%29-June2019.pdf"),
    ("XtremePapers Jun dir Jun name", XP + "Jun/Question-paper/Questionpaper-Unit2%28WPH02%29-Jun2019.pdf"),
]
MS_CANDIDATES = [
    ("XtremePapers Jun dir June name", XP + "Jun/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2019.pdf"),
    ("XtremePapers June dir June name", XP + "June/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2019.pdf"),
    ("XtremePapers Jun dir Jun name", XP + "Jun/Mark-scheme/Markscheme-Unit2%28WPH02%29-Jun2019.pdf"),
]
# Pearson rms publication dates for the Summer 2019 series, tried in order.
for d in ("0822", "0823", "0821", "0815", "0816", "0829", "0905"):
    MS_CANDIDATES.insert(0, (f"Pearson official rms 2019{d}", PEARSON_MS.format(d=d)))
MS_CANDIDATES.append(("PMT last resort", PMT_MS))


def fetch(url, dest):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=120)
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    ct = r.headers.get("content-type", "")
    if "pdf" not in ct.lower() and not r.content[:5].startswith(b"%PDF"):
        return None, f"content-type {ct}"
    with open(dest, "wb") as fh:
        fh.write(r.content)
    return len(r.content), "ok"


def verify_qp(path):
    try:
        doc = fitz.open(path)
    except Exception as e:
        return False, f"not a PDF: {e}"
    n = doc.page_count
    text = "".join(doc[i].get_text() for i in range(min(3, n)))
    last = doc[n - 1].get_text() if n else ""
    text += last
    doc.close()
    checks = {
        "wph02": "WPH02" in text,
        "physics_at_work": "Physics at Work" in text,
        "session": ("June 2019" in text) or ("May 2019" in text),
        "name_box": "Write your name here" in text,
        "total_80": "The total mark for this paper is 80" in text,
        "not_ms": "Mark Scheme (Results)" not in text,
        "pages": n >= 20,
    }
    bad = [k for k, v in checks.items() if not v]
    return (not bad), (f"ok pages={n}" if not bad else f"failed: {bad}")


def verify_ms(path):
    try:
        doc = fitz.open(path)
    except Exception as e:
        return False, f"not a PDF: {e}"
    n = doc.page_count
    text = "".join(p.get_text() for p in doc)
    doc.close()
    checks = {
        "title": "Mark Scheme (Results)" in text,
        "session": ("Summer 2019" in text) or ("June 2019" in text),
        "wph02": "WPH02" in text,
        "physics_at_work": "Physics at Work" in text,
        "not_qp": "Write your name here" not in text,
    }
    bad = [k for k, v in checks.items() if not v]
    tok = [t for t in ("WPH02_01", "1910", "1906", "1905") if t in text]
    return (not bad), (f"ok pages={n} tokens={tok}" if not bad else f"failed: {bad}")


def get(kind, candidates, dest, verifier):
    if os.path.exists(dest) and verifier(dest)[0]:
        print(f"[skip] {kind}: {dest} already present and verified")
        return 0
    for label, url in candidates:
        size, msg = fetch(url, dest)
        time.sleep(2)
        if size is None:
            print(f"[miss] {kind} {label}: {msg}")
            continue
        ok, vmsg = verifier(dest)
        if ok:
            print(f"[OK]   {kind} {label}: {size} bytes  {vmsg}")
            print(f"       {url}")
            return 0
        print(f"[REJ]  {kind} {label}: {vmsg}")
    print(f"[FAIL] {kind}: all candidates failed")
    return 1


def main():
    rc = 0
    rc |= get("QP", QP_CANDIDATES, os.path.join(OUTDIR, "wph02-2019-june-qp.pdf"), verify_qp)
    rc |= get("MS", MS_CANDIDATES, os.path.join(OUTDIR, "wph02-2019-june-ms.pdf"), verify_ms)
    return rc


if __name__ == "__main__":
    sys.exit(main())
