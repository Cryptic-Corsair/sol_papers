"""Fetch official Pearson WPH11 January 2021 QP, MS and examiner report.

Identity is asserted from the PDF text before any file is accepted.
Sources land in work/sources/ (gitignored). Nothing is pushed.
"""
import hashlib
import os
import time

import fitz
import requests

BASE = ("https://qualifications.pearson.com/content/dam/pdf/"
        "International%20Advanced%20Level/Physics/2018/Exam-materials/")
FILES = {
    "wph11-2021-jan-qp.pdf": BASE + "WPH11_01_que_20210304.pdf",
    "wph11-2021-jan-ms.pdf": BASE + "WPH11_01_msc_20210304.pdf",
    "wph11-2021-jan-er.pdf": BASE + "WPH11_01_pef_20210304.pdf",
}
DEST = "/home/z/my-project/work/sources"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}


def text_of(path):
    doc = fitz.open(path)
    return doc, "\n".join(p.get_text() for p in doc)


def main():
    os.makedirs(DEST, exist_ok=True)
    for name, url in FILES.items():
        path = os.path.join(DEST, name)
        r = requests.get(url, headers=UA, timeout=60)
        print(name, r.status_code, len(r.content), url)
        assert r.status_code == 200 and r.content[:4] == b"%PDF", name
        with open(path + ".tmp", "wb") as fh:
            fh.write(r.content)
        os.replace(path + ".tmp", path)
        time.sleep(2)

    qp, qtext = text_of(os.path.join(DEST, "wph11-2021-jan-qp.pdf"))
    assert "WPH11/01" in qtext and "Friday 8 January 2021" in qtext
    assert "total mark for this paper is 80" in qtext
    assert "TOTAL FOR SECTION A = 10 MARKS" in qtext
    assert "TOTAL FOR SECTION B = 70 MARKS" in qtext
    assert "P65800A" in qtext
    print("QP pages", len(qp))

    ms, mtext = text_of(os.path.join(DEST, "wph11-2021-jan-ms.pdf"))
    assert "Mark Scheme (Results)" in mtext and "January" in mtext
    assert "WPH11_01_2101_MS" in mtext
    print("MS pages", len(ms))

    er, etext = text_of(os.path.join(DEST, "wph11-2021-jan-er.pdf"))
    assert "WPH11_01_2101_ER" in etext and "January" in etext
    print("ER pages", len(er))

    for name in FILES:
        data = open(os.path.join(DEST, name), "rb").read()
        print(name, len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
