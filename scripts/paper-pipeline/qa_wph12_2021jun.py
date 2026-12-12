#!/usr/bin/env python3
"""QA the WPH12 June 2021 solved paper: shared gate + ledger + ink spots.

Core checks (page boxes, QP text preservation, watermarks, ink hygiene,
no new colon lines) live in qa_common.run_common_checks so they can never
be forgotten again; check_ledger verifies every credited ink line against
the official MS text. This file adds only what is unique to this paper.
"""
import sys

import fitz

sys.path.insert(0, "/home/z/my-project/scripts")
from qa_common import QA, run_common_checks, check_ledger

QP = '/home/z/my-project/work/sources/wph12-2021-jun-qp.pdf'
SOLVED = '/home/z/my-project/download/wph12-2021-jun-solved.pdf'
GEN = '/home/z/my-project/scripts/make_solved_wph12_2021jun.py'
MS_TEXT = '/home/z/my-project/work/sources/wph12-2021-jun-ms.txt'

qp = fitz.open(QP)
sv = fitz.open(SOLVED)
qa = QA()
run_common_checks(qp, sv, qa)
check_ledger(GEN, MS_TEXT, qa)

INK_SPOTS = {
    1: ['D is the correct answer as', 'base units of the watt', 'speed = f\u03bb'],
    2: ['de Broglie equation', 'v = \u221a(T \u00f7 \u03bc)'],
    3: ['this is the graph for a', 'minimum displacement of particles'],
    4: ['downwards jump'],
    5: ['whole number of', 'time for the sound to'],
    6: ['limits the current', 'same around a series circuit', '4 times less than W'],
    7: ['internal resistance', '0.0316', '8.53'],
    8: ['108 J'],
    9: ['1.532', '31.88', '32.32', '3.981', '4.049'],
    10: ['1.005', '0.993', 'total internal reflection'],
    11: ['0.297', '18.8'],
    12: ['more than double'],
    13: ['1.07 \u00d7 10', '4.43'],
    14: ['work function', '2.0 eV and 4.4 eV', 'one electron'],
    15: ['all planes', 'one plane only'],
    16: ['second filter', 'greater stress'],
    18: ['metre rule', 'antiphase', 'timebase'],
    19: ['whole number of', 'larger amplitude'],
    21: ['2.57 \u00d7 10', '23.5', '15.7', '9.2 W'],
    22: ['0.511', '3.2 \u00d7 10', 'temperature rises'],
}
for pno, spots in INK_SPOTS.items():
    text = sv[pno].get_text()
    for s in spots:
        if s not in text:
            qa.check(False, f'page {pno+1} missing ink spot {s!r}')
qa.check(True, 'all paper-specific ink spots present')

# the Q16(b) graph drawing must exist on page 17 (ink strokes inside the axes)
ink_vec = 0
for d in sv[16].get_drawings():
    r = d['rect']
    if 140 < r.x0 < 480 and 60 < r.y0 < 215 and d.get('color'):
        c = d['color']
        if abs(c[0] - 0.078) < 0.02 and abs(c[1] - 0.161) < 0.02 and abs(c[2] - 0.522) < 0.02:
            ink_vec += sum(1 for it in d['items'] if it[0] == 'l')
qa.check(ink_vec >= 15, f'Q16(b) graph curve drawn in ink ({ink_vec} ink line segments)')

print('FAILURES:', qa.fails)
sys.exit(1 if qa.fails else 0)
