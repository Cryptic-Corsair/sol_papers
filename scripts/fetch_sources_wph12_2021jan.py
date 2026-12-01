"""Fetch the official WPH12/01 January 2021 question paper and mark scheme.

Source: qualifications.pearson.com (date tokens confirmed from the
Papermunch catalog, results day 4 March 2021). Cover is the current-style
IAL cover (P65799A), 28 pages; MS is WPH12_01_msc_20210304, 16 pages.

Identity verification before acceptance:
  QP: examination-details cover line, WPH12, "Waves and Electricity",
      "January 2021", "Paper Reference WPH12/01", token P65799A,
      NOT a mark scheme.
  MS: "Mark Scheme (Results)", January 2021, WPH12, "Waves and Electricity",
      "Paper 1: Waves and Electricity", NOT a question paper.
  Both: no third-party watermark text (PMT etc.) on any page.
"""
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
BASE = ("https://qualifications.pearson.com/content/dam/pdf/"
        "International%20Advanced%20Level/Physics/2018/Exam-materials/")

FILES = [
    ("/home/z/my-project/work/sources/wph12-2021-jan-qp.pdf",
     ["WPH12_01_que_20210304.pdf", "WPH12_01_que_20210305.pdf",
      "WPH12_01_que_20210306.pdf", "WPH12_01_que_20210311.pdf"]),
    ("/home/z/my-project/work/sources/wph12-2021-jan-ms.pdf",
     ["WPH12_01_msc_20210304.pdf", "WPH12_01_msc_20210305.pdf",
      "WPH12_01_msc_20210311.pdf", "WPH12_01_rms_20210304.pdf"]),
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
            "january_2021": "January 2021" in text,
            "wph12": "WPH12" in text,
            "waves_and_electricity": "Waves and Electricity" in text,
            "paper_ref": "WPH12/01" in text,
            "not_ms": "Mark Scheme" not in text,
            "paper_token": "P65799A" in text,
        }
    else:
        checks = {
            "title_mark_scheme_results": "Mark Scheme (Results)" in text,
            "january_2021": "January 2021" in text,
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
            print(f"trying {name}")
            try:
                data = fetch(url)
            except Exception as e:
                print(f"  fetch error: {e}")
                data = None
            if data is None:
                print("  miss")
                time.sleep(1)
                continue
            tmp = dest + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            ok, msg = verify(tmp, kind)
            print(f"  verify: {ok} {msg}")
            if ok:
                os.replace(tmp, dest)
                print(f"SAVED {dest} bytes={os.path.getsize(dest)}")
                got = True
                break
            os.remove(tmp)
            time.sleep(1)
        if not got:
            print(f"FAILED: {dest}")
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
