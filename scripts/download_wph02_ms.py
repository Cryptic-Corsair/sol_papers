"""Download the official WPH02 (Unit 2, old spec) mark schemes from
papers.xtremepape.rs, one per solved-paper session in the registry.

Browse the redesigned index (index.php?dirpath=...), find the
Mark-scheme folder for each session, pick the file matching
Unit2(WPH02), download it, then verify with PyMuPDF that the PDF really
is the WPH02 mark scheme for that session before accepting it. Raw
files land in work/ms-archive/wph02/.
"""
import os
import re
import sys
import time

import fitz
import requests

BASE = "https://papers.xtremepape.rs"
PHYS = "./Edexcel/Advanced+Level/Physics"
OUT = "work/ms-archive/wph02"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

# key -> (session dirpath, month words for identity check, year)
SESSIONS = [
    ("wph02-2015-jan",  "./Edexcel/Advanced+Level/Physics/2015+Jan/",  ["january"], 2015),
    ("wph02-2015-june", "./Edexcel/Advanced+Level/Physics/2015+Jun/",  ["june"],    2015),
    ("wph02-2016-jan",  "./Edexcel/Advanced+Level/Physics/2016+Jan/",  ["january"], 2016),
    ("wph02-2016-june", "./Edexcel/Advanced+Level/Physics/2016+Jun/",  ["june"],    2016),
    ("wph02-2017-jan",  "./Edexcel/Advanced+Level/Physics/2017+Jan/",  ["january"], 2017),
    ("wph02-2017-june", "./Edexcel/Advanced+Level/Physics/2017+Jun/",  ["june"],    2017),
    ("wph02-2018-jan",  "./Edexcel/Advanced+Level/Physics/2018+Jan/",  ["january"], 2018),
    ("wph02-2018-june", "./Edexcel/Advanced+Level/Physics/2018+Jun/",  ["june"],    2018),
    ("wph02-2019-june", "./Edexcel/Advanced+Level/Physics/2019+Jun+%282013+syllabus%29/", ["june"], 2019),
]

s = requests.Session()
s.headers.update({"User-Agent": UA})


def list_dir(dirpath):
    """Return (display_name, href) rows of a papers index page."""
    u = f"{BASE}/index.php?dirpath={dirpath}&order=0"
    r = s.get(u, timeout=60)
    if r.status_code != 200:
        return []
    rows = []
    for row in re.findall(r"<tr[^>]*>.*?</tr>", r.text, re.S):
        m = re.search(r'<a href="([^"]+)" class="(?:directory|file)', row)
        if m:
            txt = re.sub(r"<[^>]+>", " ", row)
            txt = re.sub(r"\s+", " ", txt).strip()
            rows.append((txt, m.group(1)))
    return rows


def to_dirpath(link):
    """Normalise a listing row href into a bare dirpath value."""
    link = link.replace("&amp;", "&")
    m = re.search(r"dirpath=([^&]+)", link)
    return m.group(1) if m else link


def find_ms_href(session_dir):
    """Find the Mark-scheme folder, then the Unit2(WPH02) file inside it."""
    ms_dir = None
    for txt, link in list_dir(session_dir):
        if "mark-scheme" in txt.lower():
            ms_dir = to_dirpath(link)
            break
    if not ms_dir:
        return None, "no Mark-scheme folder"
    for txt, link in list_dir(ms_dir):
        if "unit2" in txt.lower() and "wph02" in txt.lower() and link.endswith(".pdf"):
            return f"{BASE}/{link}", None
    return None, "no Unit2(WPH02) file in Mark-scheme folder"


def fetch(url, dest):
    r = s.get(url, timeout=120)
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    if "pdf" not in r.headers.get("content-type", "").lower() and not r.content[:5].startswith(b"%PDF"):
        return None, f"content-type {r.headers.get('content-type')}"
    with open(dest, "wb") as fh:
        fh.write(r.content)
    return len(r.content), "ok"


def verify(path, year, month_words):
    """Check the PDF really is the WPH02 mark scheme for the session."""
    try:
        doc = fitz.open(path)
    except Exception as e:
        return None, f"not a PDF: {e}"
    t1 = doc[0].get_text()
    t2 = doc[1].get_text() if doc.page_count > 1 else ""
    blob = (t1 + " " + t2).lower()
    doc.close()
    if "wph02" not in blob:
        return None, "no WPH02 on cover"
    if "mark scheme" not in blob:
        return None, "no 'Mark Scheme' on cover"
    if "question paper" in blob and "write your name here" in blob:
        return None, "looks like a question paper"
    if not any(m in blob for m in month_words) and "summer" not in blob:
        return None, "month missing on cover"
    if str(year) not in blob:
        return None, "year missing on cover"
    return True, "ok"


def main():
    os.makedirs(OUT, exist_ok=True)
    results = {}
    for key, session_dir, months, year in SESSIONS:
        dest = os.path.join(OUT, key + ".pdf")
        if os.path.exists(dest) and verify(dest, year, months)[0]:
            print(f"[skip] {key} cached")
            results[key] = "cached"
            continue
        href, msg = find_ms_href(session_dir)
        if not href:
            results[key] = f"FAILED ({msg})"
            print(f"[FAIL] {key}: {msg}")
            continue
        size, msg = fetch(href, dest)
        if not size:
            results[key] = f"FAILED ({msg})"
            print(f"[FAIL] {key}: {msg} {href[-60:]}")
            continue
        ok, vmsg = verify(dest, year, months)
        if not ok:
            results[key] = f"FAILED ({vmsg})"
            print(f"[rej]  {key}: downloaded but {vmsg}")
            continue
        print(f"[ok]   {key}: {size} bytes  <- {href.rsplit('/', 1)[-1]}")
        results[key] = "ok"
        time.sleep(2)
    print("\nSummary:")
    for k, v in results.items():
        print(f"  {k}: {v}")
    sys.exit(1 if any(not v.startswith(("ok", "cached")) for v in results.values()) else 0)


if __name__ == "__main__":
    main()
