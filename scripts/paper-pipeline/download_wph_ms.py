"""Download the official WPH11 (Unit 1, new spec) and WPH12 (Unit 2, new
spec) mark schemes from papers.xtremepape.rs, one per solved-paper session
in the registry.

The June 2020 sitting never happened — the pandemic postponed those
papers into the extra October 2020 sitting — so the registry's June 2020
papers are marked by the official October 2020 publications (internal
codes WPH11_01_2010_MS / WPH12_01_2010_MS), the very documents the
solved-paper generators cite. Every download is identity-checked with
PyMuPDF before it is accepted: unit code and unit title on the cover,
"Mark Scheme", never a question paper, the session month and year, and
the Pearson publication code (WPH12_01_2101_MS style) whose YYMM must
match the session. Raw files land in work/ms-archive/.
"""
import os
import re
import sys
import time

import fitz
import requests

A = "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics"
OUT = "work/ms-archive"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

# key -> (direct url, unit codes, unit title, month words, year, pub codes)
# Pearson's publication code formats vary: WPH12_01_2106_MS and
# WPH11_01_MS_2310 both encode YYMM, but the January 2020 papers carry a
# year-only code (WPH11_01_MS_2020), so both spellings are accepted there.
SESSIONS = [
    ("wph11-2023-oct",
     f"{A}/2023%20Oct/Mark-scheme/Markscheme-Unit1%28WPH11%29-October2023.pdf",
     ("wph11", "wph011"), "mechanics and materials", ["october"], 2023, ("2310",)),
    ("wph11-2023-june",
     f"{A}/2023%20Jun/Mark-scheme/Markscheme-Unit1%28WPH11%29-June2023.pdf",
     ("wph11", "wph011"), "mechanics and materials", ["june", "summer"], 2023, ("2306",)),
    ("wph11-2022-jan",
     f"{A}/2022%20Jan/Mark-scheme/Markscheme-Unit1%28WPH11%29-January2022.pdf",
     ("wph11", "wph011"), "mechanics and materials", ["january"], 2022, ("2201",)),
    # June 2020 papers were sat in the postponed October 2020 sitting.
    ("wph11-2020-june",
     f"{A}/2020%20Oct%20%282018%20syllabus%29/Mark-scheme/Markscheme-Unit1%28WPH11%29-October2020.pdf",
     ("wph11", "wph011"), "mechanics and materials", ["october"], 2020, ("2010",)),
    ("wph11-2020-jan",
     f"{A}/2020%20Jan/Mark-scheme/Markscheme-Unit1%28WPH11%29-January2020.pdf",
     ("wph11", "wph011"), "mechanics and materials", ["january"], 2020, ("2001", "2020")),
    ("wph12-2021-jun",
     f"{A}/2021%20Jun/Mark-scheme/Markscheme-Unit2%28WPH12%29-June2021.pdf",
     ("wph12", "wph012"), "waves and electricity", ["june", "summer"], 2021, ("2106",)),
    ("wph12-2021-jan",
     f"{A}/2021%20Jan/Mark-scheme/Markscheme-Unit2%28WPH12%29-January2021.pdf",
     ("wph12", "wph012"), "waves and electricity", ["january"], 2021, ("2101",)),
    ("wph12-2020-june",
     f"{A}/2020%20Oct%20%282018%20syllabus%29/Mark-scheme/Markscheme-Unit2%28WPH12%29-October2020.pdf",
     ("wph12", "wph012"), "waves and electricity", ["october"], 2020, ("2010",)),
    ("wph12-2020-jan",
     f"{A}/2020%20Jan/Mark-scheme/Markscheme-Unit2%28WPH12%29-January2020.pdf",
     ("wph12", "wph012"), "waves and electricity", ["january"], 2020, ("2001", "2020")),
]

s = requests.Session()
s.headers.update({"User-Agent": UA})


def verify(path, unit_codes, title, month_words, year, pub_codes):
    """Check the PDF really is this session's official mark scheme."""
    try:
        doc = fitz.open(path)
    except Exception as e:
        return None, f"not a PDF: {e}"
    blob = " ".join(doc[i].get_text() for i in range(min(2, doc.page_count))).lower()
    doc.close()
    if not any(u in blob for u in unit_codes):
        return None, f"no unit code {'/'.join(unit_codes)} on cover"
    if "mark scheme" not in blob:
        return None, "no 'Mark Scheme' on cover"
    if "write your name here" in blob:
        return None, "looks like a question paper"
    if title not in blob:
        return None, f"unit title '{title}' missing on cover"
    if not any(m in blob for m in month_words) and "autumn" not in blob:
        return None, f"month {'/'.join(month_words)} missing on cover"
    if str(year) not in blob:
        return None, f"year {year} missing on cover"
    codes = re.findall(r"wph[0-9]{2,3}_01_(?:ms_)?(\d{4})(?:_ms)?", blob)
    if not codes:
        return None, "no Pearson publication code on cover"
    if not set(codes) & set(pub_codes):
        return None, f"publication code {codes} does not match session {pub_codes}"
    return True, "ok"


def main():
    os.makedirs(OUT, exist_ok=True)
    results = {}
    for key, url, units, title, months, year, pub_codes in SESSIONS:
        dest = os.path.join(OUT, key + ".pdf")
        if os.path.exists(dest) and verify(dest, units, title, months, year, pub_codes)[0]:
            print(f"[skip] {key} cached")
            results[key] = "cached"
            continue
        r = s.get(url, timeout=120)
        if r.status_code != 200:
            results[key] = f"FAILED (HTTP {r.status_code})"
            print(f"[FAIL] {key}: HTTP {r.status_code}")
            continue
        if not r.content[:5].startswith(b"%PDF"):
            results[key] = "FAILED (not PDF bytes)"
            print(f"[FAIL] {key}: not PDF bytes")
            continue
        with open(dest, "wb") as fh:
            fh.write(r.content)
        ok, msg = verify(dest, units, title, months, year, pub_codes)
        if not ok:
            results[key] = f"FAILED ({msg})"
            print(f"[rej]  {key}: downloaded but {msg}")
            continue
        print(f"[ok]   {key}: {len(r.content)} bytes  <- {url.rsplit('/', 1)[-1]}")
        results[key] = "ok"
        time.sleep(2.5)
    print("\nSummary:")
    for k, v in results.items():
        print(f"  {k}: {v}")
    sys.exit(1 if any(not v.startswith(("ok", "cached")) for v in results.values()) else 0)


if __name__ == "__main__":
    main()
