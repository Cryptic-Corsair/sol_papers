"""Explore the XtremePapers physics index for the 2018-syllabus sessions
we need mark schemes for: WPH11 2023 Oct/Jun, 2022 Jan, 2020 Jun/Jan and
WPH12 2021 Jun/Jan, 2020 Jun/Jan."""
import re
import sys
import requests

BASE = "https://papers.xtremepape.rs"
PHYS = "./Edexcel/Advanced+Level/Physics"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

s = requests.Session()
s.headers.update({"User-Agent": UA})


def list_dir(dirpath):
    u = f"{BASE}/index.php?dirpath={dirpath}&order=0"
    r = s.get(u, timeout=60)
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    rows = []
    for row in re.findall(r"<tr[^>]*>.*?</tr>", r.text, re.S):
        m = re.search(r'<a href="([^"]+)" class="(?:directory|file)', row)
        if m:
            txt = re.sub(r"<[^>]+>", " ", row)
            txt = re.sub(r"\s+", " ", txt).strip()
            rows.append((txt, m.group(1)))
    return rows, "ok"


def to_dirpath(link):
    link = link.replace("&amp;", "&")
    m = re.search(r"dirpath=([^&]+)", link)
    return m.group(1) if m else link


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else PHYS
    rows, msg = list_dir(target)
    if rows is None:
        print(f"FAILED: {msg}")
        sys.exit(1)
    for txt, link in rows:
        kind = "D" if "directory" in link or "dirpath=" in link else "f"
        print(f"[{kind}] {txt}")
        print(f"      {to_dirpath(link)}")
