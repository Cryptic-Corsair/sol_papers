"""Fetch the official WPH02/01 January 2018 mark scheme.

Primary source: papers.xtremepape.rs (probed path 2018 Jan).
Fallback: qualifications.pearson.com with candidate publication dates.

Identity verification before acceptance:
  * "Mark Scheme (Results)" title
  * "January 2018" session string
  * WPH02 paper code, "Physics at Work"
  * not a question paper (no "Write your name here")
  * internal publication token WPH02_01 + a 1801-style code
"""
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
DEST = "/home/z/my-project/work/sources/wph02-2018-jan-ms.pdf"

CANDIDATES = [
    ("XtremePapers",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2018%20Jan/Mark-scheme/Markscheme-Unit2%28WPH02%29-January2018.pdf"),
    ("Pearson official 20180308",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20180308.pdf"),
    ("Pearson official 20180307",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20180307.pdf"),
    ("Pearson official 20180228",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20180228.pdf"),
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
        "january_2018": ("January 2018" in text) or ("Jan 2018" in text),
        "wph02_code": "WPH02" in text,
        "physics_at_work": "Physics at Work" in text,
        "not_qp": "Write your name here" not in text,
        "pub_wph02_01": "WPH02_01" in text,
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity checks failed: {bad}"
    tok1801 = "1801" in text
    return True, f"ok pages={n} token1801={tok1801}"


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
