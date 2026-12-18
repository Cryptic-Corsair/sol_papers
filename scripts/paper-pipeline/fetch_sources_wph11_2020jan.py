"""Fetch the official WPH11/01 January 2020 question paper and mark scheme.

Restores work/sources after the sandbox recycle.  Identity verification
before acceptance:
  QP: P60480A, WPH11/01, "Mechanics and Materials", "January 2020",
      "Monday 13 January 2020", 24 pages, NOT a mark scheme.
  MS: "Mark Scheme (Results)", January 2020, WPH11, "Mechanics and Materials",
      NOT a question paper.
Both: no third-party watermark text.
"""
import os
import sys
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
PEARSON13 = ("https://qualifications.pearson.com/content/dam/pdf/"
             "International%20Advanced%20Level/Physics/2013/Exam%20materials/")
PEARSON18 = ("https://qualifications.pearson.com/content/dam/pdf/"
             "International%20Advanced%20Level/Physics/2018/Exam-materials/".replace("Exam-materials", "Exam%20materials"))
XTREME = "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"

FILES = [
    ("/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf", "qp", [
        PEARSON13 + "WPH11_01_que_20200305.pdf",
        PEARSON13 + "WPH11_01_que_20200306.pdf",
        PEARSON13 + "WPH11_01_que_20200311.pdf",
        PEARSON18 + "WPH11_01_que_20200305.pdf",
        XTREME + "2020%20Jan/Question-paper/Questionpaper-Unit1%28WPH11%29-January2020.pdf",
        XTREME + "2020%20January/Question-paper/Questionpaper-Unit1%28WPH11%29-January2020.pdf",
    ]),
    ("/home/z/my-project/work/sources/wph11-2020-jan-ms.pdf", "ms", [
        PEARSON13 + "WPH11_01_rms_20200305.pdf",
        PEARSON13 + "WPH11_01_msc_20200305.pdf",
        PEARSON13 + "WPH11_01_rms_20200306.pdf",
        PEARSON18 + "WPH11_01_rms_20200305.pdf",
        XTREME + "2020%20Jan/Mark-scheme/Markscheme-Unit1%28WPH11%29-January2020.pdf",
        XTREME + "2020%20January/Mark-scheme/Markscheme-Unit1%28WPH11%29-January2020.pdf",
    ]),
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
            "january_2020": "January 2020" in text,
            "date_line": "Monday 13 January 2020" in text,
            "wph11": "WPH11" in text,
            "mechanics_and_materials": "Mechanics and Materials" in text,
            "paper_ref": "WPH11/01" in text,
            "paper_token": "P60480A" in text,
            "not_ms": "Mark Scheme" not in text,
            "pages_24": n == 24,
        }
    else:
        checks = {
            "title_mark_scheme_results": "Mark Scheme (Results)" in text,
            "january_2020": "January 2020" in text,
            "wph11": "WPH11" in text,
            "mechanics_and_materials": "Mechanics and Materials" in text,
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
    os.makedirs("/home/z/my-project/work/sources", exist_ok=True)
    rc = 0
    for dest, kind, urls in FILES:
        got = False
        for url in urls:
            name = url.rsplit("/", 1)[-1]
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
