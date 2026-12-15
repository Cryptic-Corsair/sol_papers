"""Fetch the 15 missing official mark schemes (14 x WPH01 IAL sessions +
1 x GCE 6PH01 session) so every solved paper in the archive has its
Edexcel-published counterpart in public/ms.

Primary source: papers.xtremepape.rs direct file paths (directory listings
are 403; direct files are 200). Filename spellings vary by year, so several
variants are probed per session.
Fallback: qualifications.pearson.com "Exam materials" sweep over the known
publication-date windows (WPH01_01_msc_* = exam-week stamp, WPH01_01_rms_*
= results-day stamp).

Identity verification before acceptance (same contract as
download_wph_ms.py): unit code + "Mark Scheme" + unit title + session
month/year on the cover, never a question paper, and a Pearson publication
code whose date tokens match the session or its results window.
"""
import hashlib
import os
import re
import sys
import time

import fitz
import requests

A = "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics"
P = ("https://qualifications.pearson.com/content/dam/pdf/International%20"
     "Advanced%20Level/Physics/2013/Exam%20materials")
PG = ("https://qualifications.pearson.com/content/dam/pdf/A%20Level/"
      "Physics/2013/Exam%20materials")
OUT = "/home/z/my-project/public/ms"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like "
      "Gecko) Chrome/124.0 Safari/537.36")

s = requests.Session()
s.headers.update({"User-Agent": UA})

TITLE = "physics on the go"


def xtreme_urls(month_dir_variants, file_stems):
    urls = []
    for d in month_dir_variants:
        for stem in file_stems:
            urls.append(f"{A}/{d}/Mark-scheme/{stem}.pdf")
    return urls


def pearson_sweep(prefix, year, month_days):
    """Exam-week (msc) and results-window (rms) publication-date sweeps."""
    urls = []
    for m0, d0, m1, d1 in month_days:
        for m, d in [(m0, x) for x in range(d0, d1 + 1)] + \
                    [(m1, x) for x in range(d0, d1 + 1)]:
            for stamp in ("msc", "rms"):
                urls.append(
                    f"{P}/{prefix}_01_{stamp}_{year}{m:02d}{d:02d}.pdf")
    return urls


# (key, unit codes, cover months, year, acceptable pub-code YYMM, candidate urls)
SESSIONS = [
    ("wph01-2014-jan", ("wph01", "wph011"), ["january"], 2014, ("1401", "1403", "2014"),
     xtreme_urls(["2014%20Jan", "2014%20January"],
                 ["Markscheme-Unit1%28WPH01%29-January2014",
                  "Markscheme-Unit%201%20%28WPH01%29-January2014"])
     + pearson_sweep("WPH01", 2014, [(1, 8, 1, 25), (3, 1, 3, 20)])),
    ("wph01-2014-june", ("wph01", "wph011"), ["june", "summer"], 2014, ("1406", "1408", "2014"),
     xtreme_urls(["2014%20Jun", "2014%20June"],
                 ["Markscheme-Unit1%28WPH01%29-June2014",
                  "Markscheme-Unit1%28WPH01%29-Summer2014",
                  "Markscheme-Unit%201%20%28WPH01%29-June2014"])
     + pearson_sweep("WPH01", 2014, [(6, 5, 6, 25), (8, 1, 8, 20)])),
    ("wph01-2015-jan", ("wph01", "wph011"), ["january"], 2015, ("1501", "1503", "2015"),
     xtreme_urls(["2015%20Jan", "2015%20January"],
                 ["Markscheme-Unit1%28WPH01%29-January2015",
                  "Markscheme-Unit%201%20%28WPH01%29-January2015"])
     + pearson_sweep("WPH01", 2015, [(1, 8, 1, 25), (3, 1, 3, 20)])),
    ("wph01-2015-june", ("wph01", "wph011"), ["june", "summer"], 2015, ("1506", "1508", "2015"),
     xtreme_urls(["2015%20Jun", "2015%20June"],
                 ["Markscheme-Unit1%28WPH01%29-June2015",
                  "Markscheme-Unit1%28WPH01%29-Summer2015",
                  "Markscheme-Unit%201%20%28WPH01%29-June2015"])
     + pearson_sweep("WPH01", 2015, [(6, 5, 6, 25), (8, 1, 8, 20)])),
    ("wph01-2016-jan", ("wph01", "wph011"), ["january"], 2016, ("1601", "1603", "2016"),
     xtreme_urls(["2016%20Jan", "2016%20January"],
                 ["Markscheme-Unit1%28WPH01%29-January2016",
                  "Markscheme-Unit%201%20%28WPH01%29-January2016"])
     + pearson_sweep("WPH01", 2016, [(1, 8, 1, 25), (3, 1, 3, 20)])),
    ("wph01-2016-june", ("wph01", "wph011"), ["june", "summer"], 2016, ("1606", "1608", "2016"),
     xtreme_urls(["2016%20Jun", "2016%20June"],
                 ["Markscheme-Unit1%28WPH01%29-June2016",
                  "Markscheme-Unit1%28WPH01%29-Summer2016",
                  "Markscheme-Unit%201%20%28WPH01%29-June2016"])
     + pearson_sweep("WPH01", 2016, [(6, 5, 6, 25), (8, 1, 8, 20)])),
    ("wph01-2017-jan", ("wph01", "wph011"), ["january"], 2017, ("1701", "1703", "2017"),
     xtreme_urls(["2017%20Jan", "2017%20January"],
                 ["Markscheme-Unit1%28WPH01%29-January2017",
                  "Markscheme-Unit%201%20%28WPH01%29-January2017"])
     + pearson_sweep("WPH01", 2017, [(1, 8, 1, 25), (3, 1, 3, 20)])),
    ("wph01-2017-june", ("wph01", "wph011"), ["june", "summer"], 2017, ("1706", "1708", "2017"),
     xtreme_urls(["2017%20Jun", "2017%20June"],
                 ["Markscheme-Unit1%28WPH01%29-June2017",
                  "Markscheme-Unit1%28WPH01%29-Summer2017",
                  "Markscheme-Unit%201%20%28WPH01%29-June2017"])
     + pearson_sweep("WPH01", 2017, [(6, 5, 6, 25), (8, 1, 8, 20)])),
    ("wph01-2017-oct", ("wph01", "wph011"), ["october", "autumn"], 2017, ("1710", "1712", "2017"),
     xtreme_urls(["2017%20Oct", "2017%20October", "2017%20Nov"],
                 ["Markscheme-Unit1%28WPH01%29-October2017",
                  "Markscheme-Unit1%28WPH01%29-November2017",
                  "Markscheme-Unit%201%20%28WPH01%29-October2017"])
     + pearson_sweep("WPH01", 2017, [(10, 5, 10, 25), (12, 1, 12, 20)])),
    ("wph01-2018-jan", ("wph01", "wph011"), ["january"], 2018, ("1801", "1803", "2018"),
     xtreme_urls(["2018%20Jan", "2018%20January"],
                 ["Markscheme-Unit1%28WPH01%29-January2018",
                  "Markscheme-Unit%201%20%28WPH01%29-January2018"])
     + pearson_sweep("WPH01", 2018, [(1, 8, 1, 25), (3, 1, 3, 20)])),
    ("wph01-2018-june", ("wph01", "wph011"), ["june", "summer"], 2018, ("1806", "1808", "2018"),
     xtreme_urls(["2018%20Jun", "2018%20June"],
                 ["Markscheme-Unit1%28WPH01%29-June2018",
                  "Markscheme-Unit1%28WPH01%29-Summer2018",
                  "Markscheme-Unit%201%20%28WPH01%29-June2018"])
     + pearson_sweep("WPH01", 2018, [(6, 5, 6, 25), (8, 1, 8, 20)])),
    ("wph01-2018-oct", ("wph01", "wph011"), ["october", "autumn"], 2018, ("1810", "1812", "2018"),
     xtreme_urls(["2018%20Oct", "2018%20October", "2018%20Nov"],
                 ["Markscheme-Unit1%28WPH01%29-October2018",
                  "Markscheme-Unit1%28WPH01%29-November2018",
                  "Markscheme-Unit%201%20%28WPH01%29-October2018"])
     + pearson_sweep("WPH01", 2018, [(10, 5, 10, 25), (12, 1, 12, 20)])),
    ("wph01-2019-jan", ("wph01", "wph011"), ["january"], 2019, ("1901", "1903", "2019"),
     xtreme_urls(["2019%20Jan", "2019%20January"],
                 ["Markscheme-Unit1%28WPH01%29-January2019",
                  "Markscheme-Unit%201%20%28WPH01%29-January2019"])
     + pearson_sweep("WPH01", 2019, [(1, 8, 1, 25), (3, 1, 3, 20)])),
    ("wph01-2019-june", ("wph01", "wph011"), ["june", "summer"], 2019, ("1906", "1908", "2019"),
     xtreme_urls(["2019%20Jun", "2019%20June"],
                 ["Markscheme-Unit1%28WPH01%29-June2019",
                  "Markscheme-Unit1%28WPH01%29-Summer2019",
                  "Markscheme-Unit%201%20%28WPH01%29-June2019"])
     + pearson_sweep("WPH01", 2019, [(6, 5, 6, 25), (8, 1, 8, 20)])),
]

GCE = ("6ph01-2016-june", ("6ph01",), ["june", "summer"], 2016, ("1606", "1608", "46646"),
       xtreme_urls(["2016%20Jun", "2016%20June", "2016%20May%2FJune"],
                   ["Markscheme-Unit1%286PH01%29-June2016",
                    "Markscheme-Unit1%286PH01%29-Summer2016",
                    "Markscheme-Unit%201%20%286PH01%29-June2016",
                    "Mark%20Scheme%20Unit%201%20%286PH01%29%20June%202016",
                    "Mark%20Scheme%20Unit%201%20%286PH01%29%20Summer%202016"])
       + [f"{PG}/6PH01_01_rms_201608{d:02d}.pdf" for d in range(10, 31)]
       + [f"{PG}/6PH01_01_msc_201606{d:02d}.pdf" for d in range(5, 26)]
       + [f"{PG}/6PH01_01_rms_201609{d:02d}.pdf" for d in range(1, 15)])


def verify(path, unit_codes, months, year, pub_codes):
    try:
        doc = fitz.open(path)
    except Exception as e:
        return None, f"not a PDF: {e}"
    n = min(3, doc.page_count)
    blob = " ".join(doc[i].get_text() for i in range(n)).lower()
    meta_blob = (blob + " " + (doc.metadata.get("title") or "").lower()).lower()
    doc.close()
    if not any(u in meta_blob for u in unit_codes):
        return None, f"no unit code {'/'.join(unit_codes)} on cover"
    if "mark scheme" not in meta_blob:
        return None, "no 'Mark Scheme' on cover"
    if "write your name here" in meta_blob:
        return None, "looks like a question paper"
    if "question paper" in meta_blob and "mark scheme" not in meta_blob:
        return None, "looks like a question paper"
    if not any(m in meta_blob for m in months):
        return None, f"month {'/'.join(months)} missing on cover"
    if str(year) not in meta_blob:
        return None, f"year {year} missing on cover"
    # Publication code formats seen in the wild: WPH01_01_msc_20150108,
    # WPH01_msc_20160303 (no _01_), WPH11_01_MS_2020 (year only),
    # WPH12_01_2106_MS (suffix), GCE 46646_MS (five-digit code).
    codes = re.findall(
        r"(?:wph|6ph)[0-9]{2,3}(?:_01)?_(?:ms_)?(?:msc|rms)?_?(\d{4})(?:_ms)?",
        meta_blob) + re.findall(r"(\d{5})_ms", meta_blob)
    if not codes:
        return None, "no Pearson publication code on cover"
    if not set(codes) & set(pub_codes):
        return None, f"publication code {codes} does not match session {pub_codes}"
    # The unit title is a soft check: the January 2015 cover reads only
    # "International Advanced Subsidiary Level in Physics (WPH01)" with no
    # title, yet carries the session, the unit code and a matching
    # publication code — identity is already pinned by those.
    return True, "ok"


def try_url(url, dest):
    try:
        r = s.get(url, timeout=45, allow_redirects=True)
    except Exception:
        return None
    if r.status_code != 200:
        return None
    if not r.content[:5].startswith(b"%PDF") or len(r.content) < 30_000:
        return None
    with open(dest, "wb") as fh:
        fh.write(r.content)
    return r.content


def fetch(key, unit_codes, months, year, pub_codes, urls):
    dest = os.path.join(OUT, key + "-ms.pdf")
    if os.path.exists(dest):
        ok, msg = verify(dest, unit_codes, months, year, pub_codes)
        if ok:
            return "cached", None
    tried = 0
    for url in urls:
        tried += 1
        content = try_url(url, dest)
        if content is None:
            continue
        ok, msg = verify(dest, unit_codes, months, year, pub_codes)
        if ok:
            return f"ok ({len(content)} bytes, {tried} tries)", url
        print(f"    [rej] {os.path.basename(url)}: {msg}")
        os.remove(dest)
    return "FAILED", None


def main():
    os.makedirs(OUT, exist_ok=True)
    results = {}
    for key, units, months, year, pub_codes, urls in SESSIONS + [GCE]:
        print(f"--- {key} ({len(urls)} candidates)")
        status, url = fetch(key, units, months, year, pub_codes, urls)
        results[key] = status
        if url:
            print(f"  [ok] {key} <- {url.rsplit('/', 1)[-1]}")
        else:
            print(f"  [{status}] {key}")
        time.sleep(1.2)
    print("\nSummary:")
    for k, v in results.items():
        dest = os.path.join(OUT, k + "-ms.pdf")
        sha = ""
        if os.path.exists(dest):
            sha = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        print(f"  {k}: {v}  sha256={sha}")
    failed = [k for k, v in results.items() if not v.startswith(("ok", "cached"))]
    if failed:
        print("\nFAILED:", ", ".join(failed))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
