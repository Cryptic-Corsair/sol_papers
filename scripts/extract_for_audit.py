#!/usr/bin/env python3
"""Extract printed QP text + ink answer text from solved PDFs, and full text from MS PDFs, for the 2022/2021 audit."""
import fitz
import os
from collections import Counter

BASE = "/home/z/my-project"
OUT = os.path.join(BASE, "work", "audit")
os.makedirs(OUT, exist_ok=True)

PAPERS = ["2022-oct", "2022-june", "2022-jan", "2021-june", "2021-jan"]

MAIN_COLORS = {"#142985"}
ALT_COLORS = {"#7082bd"}


def is_ink(font):
    f = font.lower()
    return "wk" in f or "wenkai" in f


def hexcol(c):
    return "#{:06x}".format(c)


def extract_solved(key):
    path = os.path.join(BASE, "download", "wph11-{}-solved.pdf".format(key))
    doc = fitz.open(path)
    lines_out = []
    color_count = Counter()
    for pno, page in enumerate(doc, 1):
        d = page.get_text("dict")
        printed, ink = [], []
        for b in d["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].strip()]
                if not spans:
                    continue
                txt = "".join(s["text"] for s in spans)
                s0 = spans[0]
                rec = (round(l["bbox"][1], 1), round(l["bbox"][0], 1),
                       hexcol(s0["color"]), round(s0["size"], 1), txt)
                if is_ink(s0["font"]):
                    color_count[rec[2]] += 1
                    ink.append(rec)
                else:
                    printed.append(rec)
        lines_out.append("===== PAGE {} =====".format(pno))
        lines_out.append("--- PRINTED (question paper) ---")
        for y, x, col, sz, txt in sorted(printed, key=lambda t: (t[0], t[1])):
            lines_out.append("[y{:6.1f} x{:6.1f}] {}".format(y, x, txt))
        lines_out.append("--- INK (our answers) ---")
        for y, x, col, sz, txt in sorted(ink, key=lambda t: (t[0], t[1])):
            if col in MAIN_COLORS:
                tag = "MAIN"
            elif col in ALT_COLORS:
                tag = "ALT"
            else:
                tag = "COL" + col
            lines_out.append("[y{:6.1f} x{:6.1f} {} {}] {}".format(y, x, tag, sz, txt))
    out = "\n".join(lines_out)
    dst = os.path.join(OUT, "extract-{}.txt".format(key))
    with open(dst, "w") as f:
        f.write(out)
    return dst, len(lines_out), dict(color_count)


def extract_ms(key):
    path = os.path.join(BASE, "work", "sources", "wph11-{}-ms.pdf".format(key))
    doc = fitz.open(path)
    chunks = []
    for pno, page in enumerate(doc, 1):
        chunks.append("===== PAGE {} =====".format(pno))
        chunks.append(page.get_text("text"))
    out = "\n".join(chunks)
    dst = os.path.join(OUT, "ms-{}.txt".format(key))
    with open(dst, "w") as f:
        f.write(out)
    return dst, out.count("\n")


for k in PAPERS:
    a, n1, cols = extract_solved(k)
    b, n2 = extract_ms(k)
    print("{:10s} -> {} ({} lines, ink colors {}) | {} ({} lines)".format(
        k, os.path.basename(a), n1, cols, os.path.basename(b), n2))
