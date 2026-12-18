"""Fetch official Pearson WPH11 October 2022 QP, MS and examiner report.

QP log P71878A, MS publications code WPH11_01_2210_MS, ER
WPH11_01_2210_ER. Pearson file tokens: que 20221013,
rms/pef 20230112. Identity asserted from PDF text before acceptance.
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
    ("wph11-2022-oct-qp.pdf",
     ["wph11-01-que-20221013.pdf", "WPH11_01_que_20221013.pdf"]),
    ("wph11-2022-oct-ms.pdf",
     ["wph11-01-rms-20230112.pdf", "WPH11_01_rms_20230112.pdf"]),
    ("wph11-2022-oct-er.pdf",
     ["wph11-01-pef-20230112.pdf", "WPH11_01_pef_20230112.pdf"]),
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
                assert "P71878A" in txt or "WPH11_01_2210" in txt, name
                print("token", base + name)
                save(dest_name, data)
                got = True
                break
            if got:
                break
        assert got, "no Pearson file found for %s" % dest_name
        time.sleep(2)

    qp, qtext = text_of(os.path.join(DEST, "wph11-2022-oct-qp.pdf"))
    assert "WPH11/01" in qtext and "P71878A" in qtext
    assert "Mechanics and Materials" in qtext
    assert "total mark for this paper is 80" in qtext
    assert "TOTAL FOR SECTION A = 10 MARKS" in qtext
    assert "TOTAL FOR SECTION B = 70 MARKS" in qtext
    for tok in ("www", "xtreme", "pmt", "downloaded", "dynamicpapers"):
        assert tok not in qtext.lower(), tok
    print("QP pages", len(qp))

    ms, mtext = text_of(os.path.join(DEST, "wph11-2022-oct-ms.pdf"))
    assert "Mark Scheme (Results)" in mtext and "October 2022" in mtext
    assert "WPH11_01_2210_MS" in mtext and "P71878A" in mtext
    print("MS pages", len(ms))

    er, etext = text_of(os.path.join(DEST, "wph11-2022-oct-er.pdf"))
    assert "WPH11_01_2210_ER" in etext and "October 2022" in etext
    print("ER pages", len(er))


if __name__ == "__main__":
    main()
