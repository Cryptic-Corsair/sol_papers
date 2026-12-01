#!/usr/bin/env python3
"""QA the generated WPH12 Jan 2021 solved paper against the clean QP.

Checks:
  * page counts match (28) and every page has identical MediaBox
  * the QP text layer is preserved page by page (QP text is a subset of
    the solved text, ignoring the added ink)
  * no third-party watermark text anywhere
  * spot-check that key ink phrases exist on the right pages
"""
import fitz
import sys

QP = '/home/z/my-project/work/sources/wph12-2021-jan-qp.pdf'
SOLVED = '/home/z/my-project/download/wph12-2021-jan-solved.pdf'

qp = fitz.open(QP)
sv = fitz.open(SOLVED)
fails = 0

def check(cond, msg):
    global fails
    print(('OK ' if cond else 'FAIL') + '  ' + msg)
    if not cond:
        fails += 1

check(qp.page_count == sv.page_count == 28,
      f'page counts qp={qp.page_count} solved={sv.page_count}')
for i in range(min(qp.page_count, sv.page_count)):
    rq, rs = qp[i].rect, sv[i].rect
    if (abs(rq.width - rs.width) > 0.1 or abs(rq.height - rs.height) > 0.1):
        check(False, f'page {i+1} size mismatch {rq} vs {rs}')
        break
else:
    check(True, 'all page boxes match the QP')

WATERMARKS = ('pmt', 'physicsandmathstutor', 'papersdaddy', 'papermunch',
              'xtremepapers', 'savemyexams', 'save my exams')
bad_wm = []
INK_SPOTS = {
    1: ['B is the correct answer as', 'inverting (1/Y + 1/Z) gives'],
    2: ['a shorter pulse means the reflections'],
    3: ['is the e.m.f.', '(R + r)'],
    4: ['the period is 0.4 s', '45\u00b0 is beyond the critical'],
    5: ['the momentum of a photon', 'current = total charge'],
    6: ['A = \u03c0r', 'Drift velocity'],
    7: ['constructive superposition', 'destructive superposition'],
    8: ['1300', '1.497 V'],
    9: ['12.1 eV', 'single electron'],
    11: ['change of direction of a ray of light'],
    12: ['tan', '1.32'],
    13: ['Filament bulb', 'Thermistor', 'nAqv'],
    14: ['1.50', '9.36', 'photoelectric'],
    15: ['polarising filter', 'adjacent slits'],
    16: ['952', 'halve it for x'],
    17: ['A', 'V'],                      # circuit page: letters drawn as vector/text
    18: ['4.15', '1.10 \u00d7 10', '0.62 W'],
    19: ['0.79 m', '1.27', '5.98 \u00d7 10'],
    20: ['150 000', '0.61%'],
    21: ['0.472 m', '699 Hz'],
    22: ['longer wavelength', 'slides the sections'],
    23: ['440', '3.7%'],
}
for pno, spots in INK_SPOTS.items():
    text = sv[pno].get_text()
    for s in spots:
        if s not in text:
            check(False, f'page {pno+1} missing ink spot {s!r}')

all_text = ''.join(p.get_text() for p in sv).lower()
wm = [w for w in WATERMARKS if w in all_text]
check(not wm, f'no third-party watermark (found {wm})' if not wm else f'watermark {wm}')

# QP text preserved: every QP text span's text must exist on the same solved page
missing = []
for i in range(qp.page_count):
    qp_words = set(w[4] for w in qp[i].get_text('words') if w[4].strip('.'))
    sv_words = set(w[4] for w in sv[i].get_text('words'))
    for w in qp_words:
        if w not in sv_words:
            missing.append((i + 1, w))
check(not missing, 'QP text layer preserved on every page' if not missing
      else f'QP words missing on solved pages: {missing[:10]}')

print('FAILURES:', fails)
sys.exit(1 if fails else 0)
