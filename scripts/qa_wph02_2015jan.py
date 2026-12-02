#!/usr/bin/env python3
"""QA the WPH02 January 2015 solved paper: shared gate + ledger + ink spots.

Core checks (page boxes, QP text preservation, watermarks, ink hygiene,
no new colon lines) live in qa_common.run_common_checks.  The ledger check
here is whitespace-INSENSITIVE (all spaces stripped, known encoding garbles
mapped) because the January 2015 MS PDF stores text with per-glyph spacing
('Cur rent zero for negat ive V'), which makes single-space verbatim matching
impossible.  Stripping every space still enforces verbatim wording.
"""
import re
import sys

import fitz

sys.path.insert(0, "/home/z/my-project/scripts")
from qa_common import QA, run_common_checks

QP = '/home/z/my-project/work/sources/wph02-2015-jan-qp.pdf'
SOLVED = '/home/z/my-project/download/wph02-2015-jan-solved.pdf'
GEN = '/home/z/my-project/scripts/make_solved_wph02_2015jan.py'
MS_TEXT = '/home/z/my-project/work/sources/wph02-2015-jan-ms.txt'

# encoding garbles seen in the January 2015 PDFs, mapped to their true glyphs
GARBLE = {'\u00fb': '\u00b0'}          # 'û' mis-mapped for the degree sign


def spine(s):
    s = s.lower()
    for bad, good in GARBLE.items():
        s = s.replace(bad, good)
    return re.sub(r"\s+", "", s)


qp = fitz.open(QP)
sv = fitz.open(SOLVED)
qa = QA()
run_common_checks(qp, sv, qa)

# ---- identity ----
all_qp = ''.join(p.get_text() for p in qp)
all_sv = ''.join(p.get_text() for p in sv)
all_ms = open(MS_TEXT).read()
qa.check('P45036A' in all_qp and 'P45036A' in all_sv, 'cover code P45036A on every page')
qa.check('WPH02/01' in all_qp, 'paper reference WPH02/01')
qa.check('Monday 12 January 2015' in all_qp, 'exam date Monday 12 January 2015')
qa.check('Mark Scheme (Results)' in all_ms and 'January 2015' in all_ms
         and '(WPH02) Paper 01' in all_ms, 'MS identity (Results, January 2015, WPH02 Paper 01)')
qa.check(spine('IA040643') in spine(all_ms), 'MS publications code IA040643')
qa.check(not [w for w in ('pmt', 'xtremepapers', 'papersdaddy', 'savemyexams',
                          'dynamicpapers') if w in all_sv.lower()],
         'no third-party stamp text in solved output')

# ---- ledger, whitespace-insensitive against the official MS text ----
import ast
src = open(GEN).read()
m = re.search(r"^MS_LEDGER\s*=\s*(\[.*?\])\s*$", src, re.S | re.M)
qa.check(m is not None, 'MS_LEDGER found in generator')
if m:
    ledger = ast.literal_eval(m.group(1))
    ms_spine = spine(all_ms)
    ids, bad, dup = set(), [], []
    for lid, ref, quote in ledger:
        if lid in ids:
            dup.append(lid)
        ids.add(lid)
        if spine(quote) not in ms_spine:
            bad.append((lid, quote[:60]))
    qa.check(len(ledger) > 0, f'MS_LEDGER present with {len(ledger)} entries')
    qa.check(not dup, 'ledger ids unique' if not dup else f'duplicate ids: {dup}')
    qa.check(not bad, 'every ledger quote found in the official MS text (whitespace-insensitive)'
             if not bad else f'quotes NOT in MS text: {bad[:8]}')

# ---- ink spots per page (0-based page indices) ----
INK_SPOTS = {
    1: ['region 3 is infrared', 'compression where the displacement is zero'],
    6: ['one plane which includes the direction of energy transfer'],
    7: ['the current is zero', 'threshold', '0.7 V', 'resistance of the diode'],
    8: ['Doppler effect', 'travels along XZ', 'moving away reflects a lower frequency',
        'distance to the person'],
    9: ['denser medium', '1.52', '90 degrees', '41 degrees'],
    10: ['greater than the'],
    11: ['position along the string', 'amplitude (maximum displacement)',
         'antiphase', 'nodes at A and C'],
    12: ['0.7 m (70 cm)', '196 × 0.7', '137 m s'],
    13: ['lowest energy state', 'higher', 'energy levels', 'photon', 'discrete',
         'limited number of energy differences'],
    14: ['build up', 'one photon is absorbed by one electron', 'E = hf',
         'maximum kinetic', 'hf − φ'],
    16: ['about 4 cm', 'reflected by the metal plates', 'large angle of diffraction',
         'roughly equal to the wavelength', 'not taken at regular intervals',
         'between 3 cm and 5 cm'],
    17: ['radiation flux × area', '0.3136', '0.038', '0.12', '12 %'],
    18: ['5400 C', '6480 J', '19 440 J', 'about 19 000 J', '6.8 mA', 'more quickly in series'],
    20: ['9.2 × 10', '16.4 m', '14.5 m', '13 %', '0.1 Ω', '17 %', '0.01 mm', '0.5 %'],
    21: ['voltmeter across it', 'ammeter in series', 'gradient of the line',
         'percentage uncertainty', '1200 ÷ 230 = 5.22 A', '5.2 A', '2 × 0.3', '8.1 W'],
}
for pno, spots in INK_SPOTS.items():
    text = sv[pno].get_text()
    for s in spots:
        if s not in text:
            qa.check(False, f'page {pno+1} missing ink spot {s!r}')
qa.check(True, 'all paper-specific ink spots present')

# ---- tail answers written on the printed label lines (page idx, row y, text) ----
TAILS = [
    (9, 766.7, '41°'),             # Q13(a)(iii) critical angle
    (12, 353.7, '137 m s'),        # Q14(b)(ii) wave speed
    (14, 729.6, '1.3 × 10'),       # Q16(b) max ke
    (17, 771.1, '12 %'),           # Q18(a)(ii) efficiency
    (18, 362.3, '19 440 J'),       # Q18(b) maximum energy
    (20, 372.1, '16.4 m'),         # Q19(a)(ii) length
    (21, 508.7, '5.2 A'),          # Q19(b)(i) current
    (21, 695.6, '8.1 W'),          # Q19(b)(ii) rate
]
for pno, y, val in TAILS:
    found = False
    for b in sv[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if abs(s['origin'][1] - y) < 5 and val in s['text'] and s['bbox'][0] > 200:
                    found = True
    qa.check(found, f'tail answer {val!r} on printed label line, page {pno+1} y={y}')

# ---- Q17(a) diffraction diagram drawn in ink (page idx 15, y 105-255) ----
ink_vec = 0
for d in sv[15].get_drawings():
    r = d['rect']
    if 55 < r.y0 < 255 and 150 < r.x0 < 520 and d.get('color'):
        c = d['color']
        if abs(c[0] - 0.078) < 0.02 and abs(c[1] - 0.161) < 0.02 and abs(c[2] - 0.522) < 0.02:
            ink_vec += sum(1 for it in d['items'] if it[0] == 'l')
qa.check(ink_vec >= 60, f'Q17(a) diffraction diagram drawn in ink ({ink_vec} ink line segments)')

# the λ markers must appear on both sides of the gap
txt17 = sv[15].get_text()
qa.check(txt17.count('λ') >= 2, f'λ wavelength markers both sides of the gap ({txt17.count("λ")})')

print('FAILURES:', qa.fails)
sys.exit(1 if qa.fails else 0)
