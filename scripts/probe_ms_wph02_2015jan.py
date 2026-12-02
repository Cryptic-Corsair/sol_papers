"""Probe wider candidate URLs for the WPH02 January 2015 mark scheme."""
import datetime
import os
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
DEST = "/home/z/my-project/work/sources/wph02-2015-jan-ms.pdf"

PATHS = [
    ("https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam%20materials/"),
    ("https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2013/Exam-materials/"),
    ("https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2018/Exam-materials/"),
]


def weekdays(y, m0, d0, m1, d1):
    out = []
    d = datetime.date(y, m0, d0)
    end = datetime.date(y, m1, d1)
    while d <= end:
        if d.weekday() < 5:
            out.append(d.strftime("%Y%m%d"))
        d += datetime.timedelta(days=1)
    return out


TOKENS = (weekdays(2015, 3, 2, 5, 29) +
          weekdays(2015, 2, 16, 2, 27) +
          weekdays(2015, 4, 1, 4, 30) +
          weekdays(2014, 12, 1, 12, 31) +
          weekdays(2015, 6, 1, 6, 30) +
          weekdays(2015, 8, 1, 9, 30))
STEMS = ("rms", "msc", "ms")
XTREME = ("https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
          "2015%20Jan/Mark-scheme/Markscheme-Unit2%28WPH02%29-January-2015.pdf",
          "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/"
          "2015%20Jan/Mark%20scheme/Markscheme-Unit2%28WPH02%29-January-2015.pdf")

WATERMARKS = ("pmt", "physicsandmathstutor", "physics & maths tutor",
              "papersdaddy", "papermunch", "xtremepapers",
              "save my exams", "savemyexams", "dynamicpapers",
              "bestexamhelp", "pastpaperhub", "shawonnotes")


def verify(path):
    try:
        doc = fitz.open(path)
    except Exception:
        return False, "not a PDF", 0
    text = "".join(p.get_text() for p in doc)
    n = doc.page_count
    doc.close()
    checks = {
        "title": "Mark Scheme (Results)" in text,
        "jan2015": "January 2015" in text,
        "wph02": "WPH02" in text,
        "at_work": "Physics at Work" in text,
        "paper01": "Paper 01" in text,
        "not_qp": ("Write your name here" not in text
                   and "Please check the examination details" not in text),
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        return False, f"identity failed {bad}", n
    wm = [w for w in WATERMARKS if w in text.lower()]
    if wm:
        return False, f"watermark {wm}", n
    return True, "clean", n


def fetch(url):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
    if r.status_code != 200 or not r.content.startswith(b"%PDF"):
        return None
    return r.content


def main():
    urls = [p + f"WPH02_01_{stem}_{t}.pdf"
            for p in PATHS for stem in STEMS for t in TOKENS]
    urls = list(dict.fromkeys(urls)) + list(XTREME)
    print(f"probing {len(urls)} candidates")
    for i, url in enumerate(urls):
        try:
            data = fetch(url)
        except Exception:
            data = None
        if data is None:
            if i % 40 == 0:
                print(f"  ...{i}/{len(urls)}")
            continue
        tmp = DEST + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        ok, msg, n = verify(tmp)
        print(f"HIT {url[-60:]}: {ok} {msg} pages={n}")
        if ok:
            os.replace(tmp, DEST)
            print(f"SAVED {DEST} bytes={os.path.getsize(DEST)}")
            return 0
        os.remove(tmp)
        time.sleep(0.2)
    print("ALL FAILED")
    return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
