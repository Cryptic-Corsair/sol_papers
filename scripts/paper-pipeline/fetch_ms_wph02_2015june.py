"""Fetch the official WPH02/01 June 2015 mark scheme.

Primary source: papers.xtremepape.rs (same host as the January 2016 fetch).
Fallback: qualifications.pearson.com with candidate publication dates
(results for June 2015 were issued around August 2015).

Identity verification before acceptance:
  * "Mark Scheme (Results)" title
  * "June 2015" session string
  * WPH02 paper code, "Physics at Work"
  * not a question paper (no "Write your name here")
  * internal publication token WPH02_01 or a UA0xxxxx-style code
"""
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
DEST = "/home/z/my-project/work/sources/wph02-2015-june-ms.pdf"

CANDIDATES = [
    ("XtremePapers",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2015%20Jun/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2015.pdf"),
    ("XtremePapers v2",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2015%20Jun/Mark-scheme/Markscheme-Unit2%28WPH02%29-June-2015.pdf"),
    ("XtremePapers v3",
     "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
     "2015%20June/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2015.pdf"),
    ("Pearson official 20150806",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150806.pdf"),
    ("Pearson official 20150807",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150807.pdf"),
    ("Pearson official 20150812",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150812.pdf"),
    ("Pearson official 20150813",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150813.pdf"),
    ("Pearson official 20150814",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150814.pdf"),
    ("Pearson official 20150819",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150819.pdf"),
    ("Pearson official 20150820",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150820.pdf"),
    ("Pearson official 20150821",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150821.pdf"),
    ("Pearson official 20150901",
     "https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"
     "WPH02_01_rms_20150901.pdf"),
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
        "june_2015": ("June 2015" in text) or ("Jun 2015" in text),
        "wph02_code": "WPH02" in text,
        "physics_at_work": "Physics at Work" in text,
        "paper_01": "Paper 01" in text,
        "not_qp": "Write your name here" not in text,
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity checks failed: {bad}"
    pub = ("UA0" in text) or ("WPH02_01" in text)
    return True, f"ok pages={n} pubtoken={pub}"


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
