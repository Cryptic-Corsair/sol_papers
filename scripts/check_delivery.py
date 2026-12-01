#!/usr/bin/env python3
"""Verify the dev server serves the frozen archives byte for byte."""
import hashlib
import urllib.request

BASE = "http://localhost:3000"
SAMPLES = [
    "papers/wph02-2015-june-solved.pdf",
    "papers/wph02-2016-jan-solved.pdf",
    "papers/wph02-2017-jan-solved.pdf",
    "papers/wph01-2019-june-solved.pdf",
    "papers/wph02-2018-june-solved.pdf",
    "papers/wph01-2014-jan-solved.pdf",
    "papers/wph12-2020-june-solved.pdf",
    "papers/wph12-2021-jan-solved.pdf",
    "papers/wph12-2021-jun-solved.pdf",
    "qp/wph02-2015-june-qp.pdf",
    "qp/wph02-2016-jan-qp.pdf",
    "qp/wph12-2020-june-qp.pdf",
    "qp/wph12-2021-jan-qp.pdf",
    "qp/wph12-2021-jun-qp.pdf",
    "qp/wph02-2017-jan-qp.pdf",
    "qp/wph11-2023-june-qp.pdf",
    "qp/wph01-2014-jan-qp.pdf",
    "pdf.worker.min.mjs",
]

fails = 0
for rel in SAMPLES:
    disk = hashlib.sha256(open(f"public/{rel}", "rb").read()).hexdigest()
    with urllib.request.urlopen(f"{BASE}/{rel}", timeout=30) as r:
        served = hashlib.sha256(r.read()).hexdigest()
    ok = disk == served
    fails += 0 if ok else 1
    print(f"{'OK ' if ok else 'FAIL'}  {rel}  {disk[:12]}… {'==' if ok else '!='} {served[:12]}…")

# homepage sanity: must not contain the removed caption text
html = urllib.request.urlopen(BASE, timeout=30).read().decode("utf-8", "replace")
print("caption text in static homepage html:", "press S to swap" in html)

raise SystemExit(1 if fails else 0)
