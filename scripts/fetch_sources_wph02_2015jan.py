"""Fetch the official WPH02/01 January 2015 question paper and mark scheme.

Primary source: qualifications.pearson.com static Exam-materials store
(2013 path, as used for the January 2016 / June 2017 fetches).
Fallback: papers.xtremepape.rs probed path (2015 Jan). Any fallback copy is
scanned for the grey vector URL stamp incident (fix_xtreme_vector_stamp.py).

Identity verification before acceptance:
  QP: examination-details cover line, WPH02, "Physics at Work",
      "January 2015", "WPH02/01", NOT a mark scheme.
  MS: "Mark Scheme (Results)", January 2015, WPH02, "Physics at Work",
      "Paper 01", NOT a question paper.
  Both: no third-party watermark TEXT on any page.
"""
import datetime
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
PEARSON = ("https://qualifications.pearson.com/content/dam/pdf/"
           "International%20Advanced%20Level/Physics/2013/Exam%20materials/")
XTREME = ("https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
          "2015%20Jan/")

DEST_QP = "/home/z/my-project/work/sources/wph02-2015-jan-qp.pdf"
DEST_MS = "/home/z/my-project/work/sources/wph02-2015-jan-ms.pdf"


def weekdays(y, m0, d0, m1, d1):
    out = []
    d = datetime.date(y, m0, d0)
    end = datetime.date(y, m1, d1)
    while d <= end:
        if d.weekday() < 5:
            out.append(d.strftime("%Y%m%d"))
        d += datetime.timedelta(days=1)
    return out


QP_TOKENS = (weekdays(2015, 1, 2, 1, 30) +
             weekdays(2015, 3, 2, 3, 13))
MS_TOKENS = (weekdays(2015, 3, 2, 4, 10) +
             weekdays(2015, 2, 16, 2, 27) +
             weekdays(2015, 1, 29, 2, 6))

QP_URLS = ([f"{PEARSON}WPH02_01_que_{t}.pdf" for t in QP_TOKENS] +
           [XTREME + "Question-paper/Question-paper-Unit-2-%28WPH02%29-January-2015.pdf"])
MS_URLS = ([f"{PEARSON}WPH02_01_rms_{t}.pdf" for t in MS_TOKENS] +
           [XTREME + "Mark-scheme/Markscheme-Unit2%28WPH02%29-January-2015.pdf"])

WATERMARKS = ("pmt", "physicsandmathstutor", "physics & maths tutor",
              "papersdaddy", "papermunch", "xtremepapers",
              "save my exams", "savemyexams", "dynamicpapers",
              "bestexamhelp", "pastpaperhub", "shawonnotes")


def verify(path, kind):
    try:
        doc = fitz.open(path)
    except Exception as e:
        return False, f"not a PDF: {e}"
    text = "".join(p.get_text() for p in doc)
    n = doc.page_count
    doc.close()
    if kind == "qp":
        checks = {
            "cover_check_line": ("Please check the examination details" in text
                                 or "Write your name here" in text
                                 or "Paper Reference" in text),
            "january_2015": "January 2015" in text,
            "wph02": "WPH02" in text,
            "physics_at_work": "Physics at Work" in text,
            "paper_ref": "WPH02/01" in text,
            "not_ms": "Mark Scheme" not in text,
        }
    else:
        checks = {
            "title_mark_scheme_results": "Mark Scheme (Results)" in text,
            "january_2015": "January 2015" in text,
            "wph02": "WPH02" in text,
            "physics_at_work": "Physics at Work" in text,
            "paper_01": "Paper 01" in text,
            "not_qp": ("Write your name here" not in text
                       and "Please check the examination details" not in text),
        }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity checks failed: {bad}"
    wm = [w for w in WATERMARKS if w in text.lower()]
    if wm:
        return False, f"third-party watermark text present: {wm}"
    return True, f"ok pages={n} clean"


def fetch(url):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=120)
    if r.status_code != 200:
        return None
    if not r.content.startswith(b"%PDF"):
        return None
    return r.content


def main():
    rc = 0
    for dest, urls in ((DEST_QP, QP_URLS), (DEST_MS, MS_URLS)):
        kind = "qp" if dest.endswith("-qp.pdf") else "ms"
        got = False
        for url in urls:
            try:
                data = fetch(url)
            except Exception as e:
                print(f"  fetch error {e}")
                data = None
            if data is None:
                time.sleep(0.4)
                continue
            tmp = dest + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            ok, msg = verify(tmp, kind)
            src = "pearson" if "pearson" in url else "xtreme"
            print(f"HIT {src}: {ok} {msg}")
            if ok:
                os.replace(tmp, dest)
                print(f"SAVED {dest} bytes={os.path.getsize(dest)} ({src})")
                got = True
                break
            os.remove(tmp)
            time.sleep(0.4)
        if not got:
            print(f"FAILED: {dest} (tried {len(urls)} candidates)")
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
