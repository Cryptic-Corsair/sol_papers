#!/usr/bin/env python3
"""QA the WPH12 Jan 2021 solved paper: shared gate + paper-specific ink spots.

Core checks (page boxes, QP text preservation, watermarks, ink hygiene,
no new colon lines) live in qa_common.run_common_checks so they can never
be forgotten again; this file adds only what is unique to this paper.
"""
import sys

import fitz

sys.path.insert(0, "/home/z/my-project/scripts")
from qa_common import QA, run_common_checks

QP = '/home/z/my-project/work/sources/wph12-2021-jan-qp.pdf'
SOLVED = '/home/z/my-project/download/wph12-2021-jan-solved.pdf'

qp = fitz.open(QP)
sv = fitz.open(SOLVED)
qa = QA()
run_common_checks(qp, sv, qa)

INK_SPOTS = {
    1: ['B is the correct answer as', 'inverting (1/Y + 1/Z) gives'],
    2: ['the shorter the pulse, the shorter the time'],
    3: ['is the e.m.f.', '(R + r)'],
    4: ['the period is 0.4 s', '45\u00b0 is beyond the critical'],
    5: ['the momentum of a photon', 'current = total charge'],
    6: ['A = \u03c0r', 'Drift velocity'],
    7: ['arrive in phase', 'arrive in antiphase'],
    8: ['1300', '1.497 V'],
    9: ['12.1 eV', 'single electron'],
    11: ['change of direction of a ray of light'],
    12: ['tan', '1.32'],
    13: ['filament bulb', 'thermistor', 'nAqv'],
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
            qa.check(False, f'page {pno+1} missing ink spot {s!r}')
qa.check(True, 'all paper-specific ink spots present')

print('FAILURES:', qa.fails)
sys.exit(1 if qa.fails else 0)
