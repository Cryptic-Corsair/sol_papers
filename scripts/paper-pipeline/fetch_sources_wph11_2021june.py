"""Fetch official Pearson WPH11 June 2021 QP, MS and examiner report.

QP file token is 20210429 (P66393A) and the provisional mark scheme token
is 20210517 (Summer 2021 was the teacher-assessed-grades series, so the MS
is Mark Scheme (Provisional), WPH11_01_2106_MS).  No examiner report was
found on Pearson after probing weekday tokens from April 2021 to January
2022; the ER fetch is attempted and its absence is reported, not fatal.
Identity is asserted from PDF text before any file is accepted.  Sources
land in work/sources/ (gitignored).
"""
import datetime
import hashlib
import os
import re
import time

import fitz
import requests

BASE = ("https://qualifications.pearson.com/content/dam/pdf/"
        "International%20Advanced%20Level/Physics/2018/Exam-materials/")
DEST = "/home/z/my-project/work/sources"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}


def weekdays(y, m0, d0, m1, d1):
    out, d, end = [], datetime.date(y, m0, d0), datetime.date(y, m1, d1)
    while d <= end:
        if d.weekday() < 5:
            out.append(d.strftime("%Y%m%d"))
        d += datetime.timedelta(days=1)
    return out


TOKENS = (weekdays(2021, 8, 9, 9, 3) + weekdays(2021, 7, 15, 7, 30)
          + weekdays(2021, 9, 6, 9, 17))
FILES = [
    ("wph11-2021-june-qp.pdf", ["WPH11_01_que_20210429.pdf"]),
    ("wph11-2021-june-ms.pdf", ["WPH11_01_msc_20210517.pdf"]),
]


def fetch(name):
    try:
        r = requests.get(BASE + name, headers=UA, timeout=60,
                         allow_redirects=False)
    except Exception as e:
        print(" ", name, "error", type(e).__name__)
        return None
    if r.status_code == 200 and r.content[:4] == b"%PDF":
        return r.content
    return None


def main():
    os.makedirs(DEST, exist_ok=True)
    for dest_name, names in FILES:
        got = False
        for name in names:
            data = fetch(name)
            if data is None:
                time.sleep(0.4)
                continue
            path = os.path.join(DEST, dest_name)
            with open(path + ".tmp", "wb") as fh:
                fh.write(data)
            os.replace(path + ".tmp", path)
            print("HIT", name, len(data), "->", dest_name)
            got = True
            break
        assert got, "no Pearson file found for %s" % dest_name
        time.sleep(2)

    def text_of(name):
        doc = fitz.open(os.path.join(DEST, name))
        return doc, re.sub(r"\s+", " ", "\n".join(p.get_text() for p in doc))

    qp, qtext = text_of("wph11-2021-june-qp.pdf")
    assert "WPH11/01" in qtext and "P66393A" in qtext
    assert "Mechanics and Materials" in qtext
    assert "total mark for this paper is 80" in qtext
    assert "TOTAL FOR SECTION A = 10 MARKS" in qtext
    assert "TOTAL FOR SECTION B = 70 MARKS" in qtext
    print("QP pages", len(qp))

    ms, mtext = text_of("wph11-2021-june-ms.pdf")
    assert "Mark Scheme" in mtext and "WPH11_01_2106_MS" in mtext
    assert "P66393A" in mtext
    print("MS pages", len(ms))

    # ER: none published for this series as far as probing shows.
    er_data = fetch("WPH11_01_pef_20210517.pdf")
    print("ER present" if er_data else "ER not published (probed, absent)")

    for dest_name, _ in FILES:
        data = open(os.path.join(DEST, dest_name), "rb").read()
        print(dest_name, len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
