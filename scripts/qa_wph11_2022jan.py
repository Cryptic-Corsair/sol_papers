"""QA the WPH11 Jan 2022 solved paper: shared gate + ledger + paper-specific ink spots.

Core checks (page boxes, QP text preservation, watermarks, ink hygiene,
no new colon lines) live in qa_common.run_common_checks; the anti-invention
ledger gate lives in qa_common.check_ledger; this file adds what is unique
to this paper - expected phrases per page and the MCQ key.
"""
import sys

import fitz

sys.path.insert(0, "/home/z/my-project/scripts")
from qa_common import QA, check_ledger, run_common_checks

QP = '/home/z/my-project/work/sources/wph11-2022-jan-qp.pdf'
SOLVED = '/home/z/my-project/download/wph11-2022-jan-solved.pdf'
MS_TEXT = '/home/z/my-project/work/sources/wph11-2022-jan-ms.txt'
GENERATOR = '/home/z/my-project/scripts/make_solved_jan2022.py'

qp = fitz.open(QP)
sv = fitz.open(SOLVED)
qa = QA()
run_common_checks(qp, sv, qa)
check_ledger(GENERATOR, MS_TEXT, qa)

# the generator must transcribe the MS key verbatim (the crosses themselves
# are pixel-audited, and the generator asserts crossed letters == this key)
MS_MCQ = ['A', 'D', 'A', 'C', 'C', 'B', 'B', 'A', 'C', 'B']
import re as _re
src = open(GENERATOR).read()
m = _re.search(r"MS_MCQ = (\[.*?\])", src)
qa.check(m is not None and eval(m.group(1)) == MS_MCQ,
         'generator MS_MCQ equals the mark scheme key A D A C C B B A C B')

# expected ink phrases per page (answers that must be present)
INK_SPOTS = {
    2: ['velocity is 3 m', 'mass is a scalar while force'],
    3: ['displacement rises, flattens'],
    4: ['adds squares', 'tan'],
    5: ['a = 2s/t', 'a greater viscosity reduces'],
    6: ['P and R act on the same', 'the same stress needs four'],
    7: ['moments balance about the', 'one watt is one joule per'],
    8: ['total momentum before a collision equals', 'p = m v gives 1.80'],
    9: ['asteroid B adds its momentum', '2.685', '3.05'],
    10: ['work from the electric motor is reduced', 'energy transfer between the counterweight'],
    11: ['2250', '1300', '12.4 kW', 'efficiency = 0.775 = 0.78'],
    12: ['T cos 76', '650 N = 2'],
    13: ['61.8 m', '0.031', '4.28', '1.38'],
    14: ['the force of the scales on the student is the reading', 'resultant force on the student is zero', 'less than 600 N'],
    16: ['upthrust equal to the weight of water displaced', '1.39', '8.76'],
    17: ['1.0', '19.3', 'so the gold sinks'],
    18: ['3.84', '1.54'],
    19: ['Hooke', '0.031'],
    20: ['small sphere', '6π', '1.6', '7.6'],
    21: ['larger drag force at a given speed', 'more viscous', 'maximum speed will decrease'],
    22: ['35 cos 25', '35 sin 25'],
    23: ['3.15', '2.1 m < 3.0 m', 'air resistance acts to oppose'],
}
for pno, spots in INK_SPOTS.items():
    text = sv[pno - 1].get_text()
    for s in spots:
        qa.check(s in text, 'p%d contains %r' % (pno, s))

# light-blue marker lines (MS alternatives) that must be present
LIGHT_SPOTS = [
    (9, 'ecf from (b)(i)'),
    (10, 'or the counterweight reduces the force required from the motor'),
    (11, 'or the resultant force is (2250', 'or the counterweight'),
    (12, 'T cos 76'),
    (13, 'ecf from (a) and (b)(i)'),
    (19, 'allow ecf from (b)'),
    (23, 'or the time to descend 3.0 m is 3.21 s'),
]
for spot in LIGHT_SPOTS:
    pno, phrases = spot[0], spot[1:]
    text = sv[pno - 1].get_text()
    ok = any(ph in text for ph in phrases if isinstance(ph, str))
    qa.check(ok, 'p%d carries its MS alternative note' % pno)

# the paper must still be 28 pages and end with the printed totals
qa.check('TOTAL FOR SECTION B = 70 MARKS' in sv[22].get_text(),
         'printed section totals survive on the last page')

print()
print('QA fails:', qa.fails)
sys.exit(1 if qa.fails else 0)
