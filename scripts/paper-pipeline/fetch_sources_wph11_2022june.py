"""Fetch official Pearson WPH11 June 2022 QP, MS and examiner report.

QP log P70968A, MS publications code WPH11_01_2206_MS, ER
WPH11_01_2206_ER. Pearson file tokens found via search: que 20220512,
rms/pef 20220818. Identity asserted from PDF text before acceptance.
Sources land in work/sources/ (gitignored).
"""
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

JOBS = [
    ("wph11-2022-june-qp.pdf",
     ["wph11-01-que-20220512.pdf", "WPH11_01_que_20220512.pdf"]),
    ("wph11-2022-june-ms.pdf",
     ["wph11-01-rms-20220818.pdf", "WPH11_01_rms_20220818.pdf"]),
    ("wph11-2022-june-er.pdf",
     ["wph11-01-pef-20220818.pdf", "WPH11_01_pef_20220818.pdf"]),
]


def fetch(name):
    r = requests.get(BASE + name, headers=UA, timeout=60,
                     allow_redirects=False)
    if r.status_code == 200 and r.content[:4] == b"%PDF":
        return r.content
    print(" ", name, r.status_code)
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
        for name in names:
            data = fetch(name)
            if data is None:
                time.sleep(2)
                continue
            doc = fitz.open(stream=data, filetype="pdf")
            txt = re.sub(r"\s+", " ", "".join(p.get_text() for p in doc))
            assert "P70968A" in txt or "WPH11_01_2206" in txt, name
            print("token", name)
            save(dest_name, data)
            got = True
            break
        assert got, "no Pearson file found for %s" % dest_name
        time.sleep(2)

    qp, qtext = text_of(os.path.join(DEST, "wph11-2022-june-qp.pdf"))
    assert "WPH11/01" in qtext and "P70968A" in qtext
    assert "Mechanics and Materials" in qtext
    assert "total mark for this paper is 80" in qtext
    assert "TOTAL FOR SECTION A = 10 MARKS" in qtext
    assert "TOTAL FOR SECTION B = 70 MARKS" in qtext
    print("QP pages", len(qp))

    ms, mtext = text_of(os.path.join(DEST, "wph11-2022-june-ms.pdf"))
    assert "Mark Scheme (Results)" in mtext and "June 2022" in mtext
    assert "WPH11_01_2206_MS" in mtext and "P70968A" in mtext
    print("MS pages", len(ms))

    er, etext = text_of(os.path.join(DEST, "wph11-2022-june-er.pdf"))
    assert "WPH11_01_2206_ER" in etext and "June 2022" in etext
    print("ER pages", len(er))


if __name__ == "__main__":
    main()
