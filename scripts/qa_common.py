#!/usr/bin/env python3
"""Shared, enforced QA gate for every solved-paper generator.

ROOT-CAUSE FIX (Dec 2025). The 'no colons / no MS shorthand in ink' rule was
already coded for the 2018/2020 papers (qa_wph02_2018june.py,
qa_wph12_jan2020.py) but lived in per-paper QA copies. When the QA template
was rewritten for the row-aligned-ink 2021 papers the rule was dropped, and
the January 2021 solved paper shipped with mark-scheme shorthand
('Filament bulb: ...', 'in eV: ...') in the answers. Rules kept in chat
context reset every session; only code that every paper's QA must call
survives. From June 2021 onwards every qa_*.py MUST import and call
run_common_checks() - a check that is not in this module does not exist.

Checks run on every paper (QP original vs solved output):
  1. identical page count and per-page MediaBox
  2. QP text layer preserved (every QP word present on the same solved page)
  3. no third-party watermark text anywhere
  4. INK HYGIENE: spans drawn in the ink (LXGW WenKai fonts / the two ink
     blues) contain no colon, semicolon, em dash or en dash - answers are
     written as natural candidate prose, never as 'Label: ...' MS shorthand
  5. line-level backup for #4: no NEW colon-bearing lines anywhere (every
     colon line in the solved PDF must exist verbatim on the same QP page)
  6. ink must be detected at all - a silent zero-span pass is a failure
     (guardrails that rot quietly are worse than none)

Optional ledger check (check_ledger): the generator must carry MS_LEDGER,
one entry per ink line quoting the exact MS wording it credits, and every
quote must be found (whitespace-normalised) in the official MS text. This
is the anti-invention gate: if a line's wording cannot be traced to the MS
text, the quote will not match and the build fails.
"""
import re
import sys

WATERMARKS = ("pmt", "physicsandmathstutor", "physics & maths tutor",
              "papersdaddy", "papermunch", "xtremepapers",
              "save my exams", "savemyexams")

INK_FONTS = ("LXGWWenKai",)
INK_COLORS = (0x142985, 0x7082bd)          # deep pen blue, light marker blue
BANNED = (("\u2014", "em dash"), ("\u2013", "en dash"),
          (":", "colon"), (";", "semicolon"))


class QA:
    def __init__(self):
        self.fails = 0

    def check(self, cond, msg):
        print(("OK   " if cond else "FAIL ") + msg)
        if not cond:
            self.fails += 1


def is_ink_span(span):
    if span.get("font", "").startswith(INK_FONTS):
        return True
    return span.get("color") in INK_COLORS


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def run_common_checks(qp, sv, qa):
    """qp, sv: open fitz documents. qa: QA recorder. Returns qa.fails."""
    # 1. page count and boxes
    qa.check(qp.page_count == sv.page_count,
             f"page counts qp={qp.page_count} solved={sv.page_count}")
    for i in range(min(qp.page_count, sv.page_count)):
        rq, rs = qp[i].rect, sv[i].rect
        if abs(rq.width - rs.width) > 0.1 or abs(rq.height - rs.height) > 0.1:
            qa.check(False, f"page {i+1} size mismatch {rq} vs {rs}")
            break
    else:
        qa.check(True, "all page boxes match the QP")

    # 2. QP text preserved per page
    missing = []
    for i in range(qp.page_count):
        qp_words = set(w[4] for w in qp[i].get_text("words") if w[4].strip("."))
        sv_words = set(w[4] for w in sv[i].get_text("words"))
        for w in qp_words:
            if w not in sv_words:
                missing.append((i + 1, w))
    qa.check(not missing, "QP text layer preserved on every page" if not missing
             else f"QP words missing on solved pages: {missing[:10]}")

    # 3. watermarks
    all_text = "".join(p.get_text() for p in sv).lower()
    wm = [w for w in WATERMARKS if w in all_text]
    qa.check(not wm, "no third-party watermark" if not wm else f"watermark {wm}")

    # 4. ink hygiene - banned characters inside ink spans
    n_ink = 0
    bad_chars, bad_fonts_missing = [], False
    for i in range(sv.page_count):
        for b in sv[i].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if not is_ink_span(s):
                        continue
                    n_ink += 1
                    for ch, name in BANNED:
                        if ch in s["text"]:
                            bad_chars.append((i + 1, name, s["text"][:50]))
    if n_ink == 0:
        bad_fonts_missing = True
    qa.check(not bad_fonts_missing,
             "ink layer detected (font/color match)" if not bad_fonts_missing
             else "NO ink spans detected - detector or generator broken")
    qa.check(not bad_chars,
             "no colon, semicolon or dash inside ink spans" if not bad_chars
             else f"banned chars in ink: {bad_chars[:8]}")

    # 5. no NEW colon-bearing lines (line-level backup for #4)
    new_colons = []
    for i in range(qp.page_count):
        qp_lines = set(norm(ln) for ln in qp[i].get_text().splitlines() if ":" in ln)
        for ln in sv[i].get_text().splitlines():
            if ":" in ln and norm(ln) not in qp_lines:
                new_colons.append((i + 1, norm(ln)[:60]))
    qa.check(not new_colons,
             "no colon lines added by the ink" if not new_colons
             else f"ink added colon lines: {new_colons[:8]}")
    return qa.fails


def check_ledger(generator_path, ms_text_path, qa):
    """Every MS_LEDGER quote in the generator must exist in the official MS text.

    Ledger format: MS_LEDGER = [(id, ms_page_ref, ms_quote), ...] - one entry
    per credited ink line. Quotes are whitespace-normalised and must be found
    verbatim (as substrings) in the MS text extraction.
    """
    import ast
    src = open(generator_path).read()
    m = re.search(r"^MS_LEDGER\s*=\s*(\[.*?\])\s*$", src, re.S | re.M)
    if not m:
        qa.check(False, f"{generator_path}: no MS_LEDGER found")
        return qa.fails
    try:
        ledger = ast.literal_eval(m.group(1))
    except Exception as e:
        qa.check(False, f"{generator_path}: MS_LEDGER unparseable: {e}")
        return qa.fails
    ms_text = norm(open(ms_text_path).read())
    ids = set()
    bad_quote, dup = [], []
    for entry in ledger:
        if not (isinstance(entry, (list, tuple)) and len(entry) == 3):
            bad_quote.append(("shape", entry))
            continue
        lid, ref, quote = entry
        if lid in ids:
            dup.append(lid)
        ids.add(lid)
        if norm(quote).replace("\\u2019", "'") not in ms_text and \
           norm(quote) not in ms_text:
            bad_quote.append((f"{lid} ({ref})", quote[:60]))
    qa.check(len(ledger) > 0, f"MS_LEDGER present with {len(ledger)} entries")
    qa.check(not dup, "ledger ids unique" if not dup else f"duplicate ids: {dup}")
    qa.check(not bad_quote,
             "every ledger quote found verbatim in the official MS text"
             if not bad_quote else f"quotes NOT in MS text: {bad_quote[:8]}")
    return qa.fails


if __name__ == "__main__":
    print("qa_common is a library; import it from a qa_<paper>.py script")
    sys.exit(2)
