"""Fetch the official WPH02/01 January 2016 mark scheme.

Primary source: papers.xtremepape.rs (probed path 2016 Jan).
Fallback: qualifications.pearson.com with candidate publication dates.

Identity verification before acceptance:
  * "Mark Scheme (Results)" title
  * "January 2016" session string
  * WPH02 paper code, "Physics at Work"
  * not a question paper (no "Write your name here")
  * internal publication token WPH02_01 + a 1601-style code
"""
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
DEST = "/home/z/my-project/work/sources/wph02-2016-jan-ms.pdf"

CANDIDATES = [
    ("XtremePapers",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2016%20Jan/Mark-scheme/Markscheme-Unit2%28WPH02%29-January2016.pdf"),
    ("Pearson official 20160310",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20160310.pdf"),
    ("Pearson official 20160309",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20160309.pdf"),
    ("Pearson official 20160308",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20160308.pdf"),
    ("Pearson official 20160311",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20160311.pdf"),
    ("Pearson official 20160304",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20160304.pdf"),
    ("Pearson official 20160303",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20160303.pdf"),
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
        "january_2016": ("January 2016" in text) or ("Jan 2016" in text),
        "wph02_code": "WPH02" in text,
        "physics_at_work": "Physics at Work" in text,
        "paper_01": "Paper 01" in text,
        "not_qp": "Write your name here" not in text,
        # January MS files carry no WPH02_01 internal token; their identity
        # token is the Publications Code on the imprint page (IA043310*).
        "pub_code_IA043310": "IA043310" in text,
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity checks failed: {bad}"
    tok1601 = "1601" in text
    return True, f"ok pages={n} token1601={tok1601}"


def fetch(url):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=120)
    if r.status_code != 200:
        return None
    if not r.content.startswith(b"%PDF"):
        return None
    return r.content


def main():
    for label, url in CANDIDATES:
        print(f"trying {label}: {url}")
        try:
            data = fetch(url)
        except Exception as e:
            print(f"  fetch error: {e}")
            data = None
        if data is None:
            print("  miss")
            time.sleep(2)
            continue
        tmp = DEST + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        ok, msg = verify(tmp)
        print(f"  verify: {ok} {msg}")
        if ok:
            os.replace(tmp, DEST)
            size = os.path.getsize(DEST)
            print(f"SAVED {DEST} bytes={size}")
            return 0
        os.remove(tmp)
        time.sleep(2)
    print("ALL SOURCES FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
