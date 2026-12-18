"""Fetch official Pearson WPH11 January 2022 QP, MS and examiner report.

QP log P67154A, MS publications code WPH11_01_MS_2201, ER
WPH11_01_2201_ER. Pearson file tokens 20220303 for rms/pef (found via
search); QP que token probed around the same date. Identity asserted
from PDF text before acceptance. Sources land in work/sources/
(gitignored). Repo public/qp and public/ms copies are compared by hash
and text, never trusted blindly.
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


def save(dest_name, data):
    path = os.path.join(DEST, dest_name)
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)
    print("HIT", dest_name, len(data), hashlib.sha256(data).hexdigest())


def main():
    os.makedirs(DEST, exist_ok=True)
    # MS and ER tokens known; QP token probed weekdays Feb-Mar 2022
    jobs = [("wph11-2022-jan-ms.pdf", ["WPH11_01_rms_20220303.pdf"]),
            ("wph11-2022-jan-er.pdf", ["WPH11_01_pef_20220303.pdf"])]
    qp_names = []
    d = datetime.date(2022, 1, 3)
    while d <= datetime.date(2022, 4, 29):
        if d.weekday() < 5:
            qp_names.append("WPH11_01_que_%s.pdf" % d.strftime("%Y%m%d"))
        d += datetime.timedelta(days=1)
    jobs.append(("wph11-2022-jan-qp.pdf", qp_names))
    for dest_name, names in jobs:
        got = False
        for name in names:
            data = fetch(name)
            if data is None:
                time.sleep(0.35)
                continue
            # identity gate before accepting a probed QP token
            if dest_name.endswith("qp.pdf"):
                doc = fitz.open(stream=data, filetype="pdf")
                txt = re.sub(r"\s+", " ", "".join(p.get_text() for p in doc))
                if "P67154A" not in txt:
                    print("  reject", name, "not P67154A")
                    continue
                print("QP token", name)
            save(dest_name, data)
            got = True
            break
        assert got, "no Pearson file found for %s" % dest_name
        time.sleep(2)

    def text_of(path):
        doc = fitz.open(path)
        return doc, re.sub(r"\s+", " ", "\n".join(p.get_text() for p in doc))

    qp, qtext = text_of(os.path.join(DEST, "wph11-2022-jan-qp.pdf"))
    assert "WPH11/01" in qtext and "P67154A" in qtext
    assert "Mechanics and Materials" in qtext
    assert "total mark for this paper is 80" in qtext
    assert "TOTAL FOR SECTION A = 10 MARKS" in qtext
    assert "TOTAL FOR SECTION B = 70 MARKS" in qtext
    print("QP pages", len(qp))

    ms, mtext = text_of(os.path.join(DEST, "wph11-2022-jan-ms.pdf"))
    assert "Mark Scheme (Results)" in mtext and "January 2022" in mtext
    assert "WPH11_01_MS_2201" in mtext and "P67154A" in mtext
    print("MS pages", len(ms))

    er, etext = text_of(os.path.join(DEST, "wph11-2022-jan-er.pdf"))
    assert "WPH11_01_2201_ER" in etext and "January 2022" in etext
    print("ER pages", len(er))

    # compare repo library copies against official files
    for label, official, repo in (
            ("QP", "wph11-2022-jan-qp.pdf",
             "/home/z/my-project/public/qp/wph11-2022-jan-qp.pdf"),
            ("MS", "wph11-2022-jan-ms.pdf",
             "/home/z/my-project/public/ms/wph11-2022-jan-ms.pdf")):
        a = open(os.path.join(DEST, official), "rb").read()
        b = open(repo, "rb").read()
        print(label, "official sha", hashlib.sha256(a).hexdigest()[:16],
              "repo sha", hashlib.sha256(b).hexdigest()[:16],
              "identical" if a == b else "DIFFER")
        if a != b:
            _, ta = text_of(os.path.join(DEST, official))
            _, tb = text_of(repo)
            print(label, "text identical" if ta == tb else "TEXT DIFFERS")


if __name__ == "__main__":
    main()
