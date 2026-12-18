"""Fetch official Pearson WPH11 January 2023 QP, MS and examiner report.

QP log P71864A, MS publications code WPH11_01_MS_2301, ER
WPH11_01_ER_2301. Pearson file tokens: que 20230111,
rms/pef 20230302. Identity asserted from PDF text before acceptance.
Sources land in work/sources/ (gitignored).
"""
import hashlib
import os
import re
import time

import fitz
import requests

BASES = [
    ("https://qualifications.pearson.com/content/dam/pdf/"
     "International%20Advanced%20Level/Physics/2018/Exam-materials/"),
    ("https://qualifications.pearson.com/content/dam/pdf/"
     "International-Advanced-Level/Physics/2018/Exam-materials/"),
]
DEST = "/home/z/my-project/work/sources"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

JOBS = [
    ("wph11-2023-jan-qp.pdf",
     ["wph11-01-que-20230111.pdf", "WPH11_01_que_20230111.pdf"]),
    ("wph11-2023-jan-ms.pdf",
     ["wph11-01-rms-20230302.pdf", "WPH11_01_rms_20230302.pdf"]),
    ("wph11-2023-jan-er.pdf",
     ["wph11-01-pef-20230302.pdf", "WPH11_01_pef_20230302.pdf"]),
]


def fetch(url):
    r = requests.get(url, headers=UA, timeout=60, allow_redirects=False)
    if r.status_code == 200 and r.content[:4] == b"%PDF":
        return r.content
    print(" ", url, r.status_code)
    return None


def save(dest_name, data):
    path = os.path.join(DEST, dest_name)
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)
    print("HIT", dest_name, len(data), hashlib.sha256(data).hexdigest())


def text_of(path):
    doc = fitz.open(path)
    return doc, re.sub(r"\s+", " ", "\n".join(p.get_text() for p in doc))


def main():
    os.makedirs(DEST, exist_ok=True)
    for dest_name, names in JOBS:
        got = False
        for base in BASES:
            for name in names:
                data = fetch(base + name)
                if data is None:
                    time.sleep(2)
                    continue
                doc = fitz.open(stream=data, filetype="pdf")
                txt = re.sub(r"\s+", " ", "".join(p.get_text() for p in doc))
                assert "P71864A" in txt or "WPH11_01_MS_2301" in txt or "WPH11_01_ER_2301" in txt, name
                print("token", base + name)
                save(dest_name, data)
                got = True
                break
            if got:
                break
        assert got, "no Pearson file found for %s" % dest_name
        time.sleep(2)

    qp, qtext = text_of(os.path.join(DEST, "wph11-2023-jan-qp.pdf"))
    assert "WPH11/01" in qtext and "P71864A" in qtext
    assert "Mechanics and Materials" in qtext
    assert "total mark for this paper is 80" in qtext
    assert "TOTAL FOR SECTION A = 10 MARKS" in qtext
    assert "TOTAL FOR SECTION B = 70 MARKS" in qtext
    for tok in ("www", "xtreme", "pmt", "downloaded", "dynamicpapers"):
        assert tok not in qtext.lower(), tok
    print("QP pages", len(qp))

    ms, mtext = text_of(os.path.join(DEST, "wph11-2023-jan-ms.pdf"))
    assert "Mark Scheme (Results)" in mtext and "January 2023" in mtext
    assert "WPH11_01_MS_2301" in mtext and "P71864A" in mtext
    print("MS pages", len(ms))

    er, etext = text_of(os.path.join(DEST, "wph11-2023-jan-er.pdf"))
    assert "WPH11_01_ER_2301" in etext and "January 2023" in etext
    print("ER pages", len(er))


if __name__ == "__main__":
    main()
