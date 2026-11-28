"""Download all 14 old-spec WPH02 (Unit 2) question papers from
papers.xtremepape.rs, with session verification and pacing.

Strategy: construct candidate direct-file URLs (directory and filename
naming varies slightly across sessions), download, then verify the PDF
really is the WPH02/01 question paper for the requested session before
accepting it. Raw files land in work/qp-archive/wph02/raw/.
"""
import os
import re
import sys
import time

import fitz
import requests

BASE = "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics"
OUT = "work/qp-archive/wph02/raw"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

SESSIONS = [
    # (key, dir candidates, month token candidates in filename, year)
    ("wph02-2014-jan", ["2014 Jan", "2014 January"], ["January"], 2014),
    ("wph02-2014-june", ["2014 Jun", "2014 June"], ["June"], 2014),
    ("wph02-2015-jan", ["2015 Jan", "2015 January"], ["January"], 2015),
    ("wph02-2015-june", ["2015 Jun", "2015 June"], ["June"], 2015),
    ("wph02-2016-jan", ["2016 Jan", "2016 January"], ["January"], 2016),
    ("wph02-2016-june", ["2016 Jun", "2016 June"], ["June"], 2016),
    ("wph02-2017-jan", ["2017 Jan", "2017 January"], ["January"], 2017),
    ("wph02-2017-june", ["2017 Jun", "2017 June"], ["June"], 2017),
    ("wph02-2017-oct", ["2017 Oct", "2017 October"], ["October"], 2017),
    ("wph02-2018-jan", ["2018 Jan", "2018 January"], ["January"], 2018),
    ("wph02-2018-june", ["2018 Jun", "2018 June"], ["June"], 2018),
    ("wph02-2018-oct", ["2018 Oct", "2018 October"], ["October"], 2018),
    ("wph02-2019-jan", ["2019 Jan", "2019 January"], ["January"], 2019),
    ("wph02-2019-june", ["2019 Jun", "2019 June"], ["June"], 2019),
]

MONTH_FULL = {"January": "January", "June": "June", "October": "October"}
MONTH_ABBR = {"January": "Jan", "June": "Jun", "October": "Oct"}


def verify(path, year, month_full):
    """Check the PDF is the WPH02 QP for the requested session."""
    try:
        doc = fitz.open(path)
    except Exception as e:
        return None, f"not a PDF: {e}"
    if doc.page_count < 15:
        doc.close()
        return None, f"too few pages: {doc.page_count}"
    t1 = doc[0].get_text()
    ok_unit = "WPH02" in t1 or "WPH02/01" in t1
    ok_unit2 = re.search(r"Unit\s*2", t1) is not None
    ok_session = (month_full.lower() in t1.lower()
                  and str(year) in t1)
    is_ms = "Mark Scheme" in t1 and "Write your name here" not in t1
    doc.close()
    if is_ms:
        return None, "looks like a mark scheme, not a question paper"
    if not (ok_unit and ok_unit2 and ok_session):
        return None, (f"identity check failed: unit={ok_unit} unit2={ok_unit2} "
                      f"session={ok_session}")
    return True, "ok"


def fetch(url, dest):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=90)
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    ct = r.headers.get("content-type", "")
    if "pdf" not in ct.lower() and not r.content[:5].startswith(b"%PDF"):
        return None, f"content-type {ct}"
    with open(dest, "wb") as fh:
        fh.write(r.content)
    return len(r.content), "ok"


def main():
    os.makedirs(OUT, exist_ok=True)
    results = {}
    for key, dirs, months, year in SESSIONS:
        month_full = MONTH_FULL[months[0]]
        dest = os.path.join(OUT, key + ".pdf")
        if os.path.exists(dest) and verify(dest, year, month_full)[0]:
            print(f"[skip] {key} already downloaded and verified")
            results[key] = "cached"
            continue
        candidates = []
        for d in dirs:
            dq = d.replace(" ", "%20")
            for m in months:
                for suffix in (f"{MONTH_FULL[m]}{year}", f"{MONTH_ABBR[m]}{year}"):
                    fname = f"Questionpaper-Unit2%28WPH02%29-{suffix}.pdf"
                    candidates.append(f"{BASE}/{dq}/Question-paper/{fname}")
        got = None
        for url in candidates:
            size, msg = fetch(url, dest)
            if size:
                ok, vmsg = verify(dest, year, month_full)
                if ok:
                    got = url
                    print(f"[ok]   {key}: {size} bytes  <- {url.rsplit('/', 1)[-1]}")
                    break
                print(f"[rej]  {key}: downloaded but {vmsg}")
            else:
                print(f"[miss] {key}: {msg}  {url.rsplit('/', 1)[-1]}")
            time.sleep(2)
        if not got:
            results[key] = "FAILED"
            print(f"[FAIL] {key}: no candidate worked")
        else:
            results[key] = "ok"
        time.sleep(3)
    print("\nSummary:")
    for k, v in results.items():
        print(f"  {k}: {v}")
    failed = [k for k, v in results.items() if v != "ok"]
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
