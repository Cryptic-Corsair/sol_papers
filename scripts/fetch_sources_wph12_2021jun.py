"""Fetch the official WPH12/01 June 2021 question paper and mark scheme.

Source: qualifications.pearson.com static Exam-materials store, same path as
the January 2021 fetch. Pearson names these files with date tokens:
question papers carry the exam date (June 2021 IAS window), mark schemes the
results/publication date (August 2021). Both series of tokens are tried.

Identity verification before acceptance (mirrors the January 2021 fetch):
  QP: examination-details cover line, WPH12, "Waves and Electricity",
      "June 2021", "Paper Reference WPH12/01", NOT a mark scheme.
  MS: "Mark Scheme (Results)", June 2021, WPH12, "Waves and Electricity",
      "Paper 1: Waves and Electricity", NOT a question paper.
  Both: no third-party watermark text (PMT etc.) on any page.
"""
import datetime
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
BASE = ("https://qualifications.pearson.com/content/dam/pdf/"
        "International%20Advanced%20Level/Physics/2018/Exam-materials/")


def weekdays(y, m0, d0, m1, d1):
    """YYYYMMDD tokens for weekdays in the inclusive date range."""
    out = []
    d = datetime.date(y, m0, d0)
    end = datetime.date(y, m1, d1)
    while d <= end:
        if d.weekday() < 5:
            out.append(d.strftime("%Y%m%d"))
        d += datetime.timedelta(days=1)
    return out


QP_TOKENS = (weekdays(2021, 6, 1, 6, 30) +
             weekdays(2021, 8, 16, 8, 20) +
             ["20210526", "20210527", "20210528", "20210531"])
MS_TOKENS = (weekdays(2021, 8, 9, 9, 3) +
             weekdays(2021, 7, 15, 7, 30))

FILES = [
    ("/home/z/my-project/work/sources/wph12-2021-jun-qp.pdf",
     [f"WPH12_01_que_{t}.pdf" for t in QP_TOKENS]),
    ("/home/z/my-project/work/sources/wph12-2021-jun-ms.pdf",
     [f"WPH12_01_msc_{t}.pdf" for t in MS_TOKENS] +
     [f"WPH12_01_rms_{t}.pdf" for t in MS_TOKENS[:12]]),
]

WATERMARKS = ("pmt", "physicsandmathstutor", "physics & maths tutor",
              "papersdaddy", "papermunch", "xtremepapers",
              "save my exams", "savemyexams")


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
                                 or "Write your name here" in text),
            "june_2021": "June 2021" in text,
            "wph12": "WPH12" in text,
            "waves_and_electricity": "Waves and Electricity" in text,
            "paper_ref": "WPH12/01" in text,
            "not_ms": "Mark Scheme" not in text,
        }
    else:
        checks = {
            "title_mark_scheme_results": "Mark Scheme (Results)" in text,
            "june_2021": "June 2021" in text,
            "wph12": "WPH12" in text,
            "waves_and_electricity": "Waves and Electricity" in text,
            "paper_line": ("Paper 1: Waves and Electricity" in text
                           or "Paper 01" in text),
            "not_qp": ("Write your name here" not in text
                       and "Please check the examination details" not in text),
        }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity checks failed: {bad}"
    wm = [w for w in WATERMARKS if w in text.lower()]
    if wm:
        return False, f"third-party watermark present: {wm}"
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
    for dest, names in FILES:
        kind = "qp" if dest.endswith("-qp.pdf") else "ms"
        got = False
        for name in names:
            url = BASE + name
            try:
                data = fetch(url)
            except Exception as e:
                print(f"  {name}: fetch error {e}")
                data = None
            if data is None:
                time.sleep(0.4)
                continue
            tmp = dest + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            ok, msg = verify(tmp, kind)
            print(f"HIT {name}: {ok} {msg}")
            if ok:
                os.replace(tmp, dest)
                print(f"SAVED {dest} bytes={os.path.getsize(dest)}")
                got = True
                break
            os.remove(tmp)
            time.sleep(0.4)
        if not got:
            print(f"FAILED: {dest} (tried {len(names)} tokens)")
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
