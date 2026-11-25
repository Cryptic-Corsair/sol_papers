"""
WPH01/01 October 2018 - solved paper generator.
Layer: original vector QP pages (P55448A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as Jan 2015 - June 2018 papers).

New for this paper (user requirements):
  * workings explain EVERY step Edexcel's mark scheme skips (the "why"), e.g.
    why t/2, why the mass cancels in mg = ma, why Eel = 1/2 F dx and not F dx,
    why v^2 = u^2 + 2as must NOT be used in 18(b)(i);
  * more lines are used than a minimal mark-scheme answer needs: spare printed
    rows are deliberately left free so the working has room to breathe;
  * if a part ever needed more room than its printed space, the plan is the
    user's rule: use the empty space below, or copy the paper's own blank page
    (QP page 23) behind the question page. For this paper every part fits its
    printed space with spare rows left over - Q16(b)(ii) uses the empty space
    inside the diagram area for its working, as the user asked.

Everything else unchanged:
  * answers copied from the October 2018 mark scheme (WPH01_01_MS_1810),
    linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985; one colour for answers, notes, crosses, graphs
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, drawn at
    the EXACT centre of the extracted vector box rect, with a side note
    (answers 1C 2B 3C 4A 5A 6C 7B 8B 9D 10B, cross-checked against the MS text)
  * drawn ink where the paper asks for it:
      Q15(b)     two parallel descending lines on the printed axes (A ends
                 above 0 at t; B crosses 0 at t/2, t/2 labelled on the axis)
      Q16(b)(i)  scaled vector diagram: 8.5 down, 12.0 across, 14.7 resultant,
                 scale 1 cm : 1 m s-1, arrows consistent, working in spare space
"""
import math
import re
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2018-oct-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph01-2018-oct-ms.pdf'
OUT = '/home/z/my-project/download/wph01-2018-oct-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P55448A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Thursday 11 October 2018' in _all_qp
_ms = fitz.open(MSF)
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'October 2018' in _all_ms and 'WPH01' in _all_ms

# ---------- font coverage of every special character used ----------
SPECIAL = ('\u207b\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2078\u2079\u2070'  # superscripts
           '\u2248\u2212\u00d7\u00f7\u0394\u03b7\u03c1\u03c0\u03b8\u03c3\u03b5\u00b0\u00bd'
           '\u221d\u221a\u03a3\u2192\u2019\u2013\u2260')
for _c in SPECIAL:
    assert F.has_glyph(ord(_c)), f'missing glyph {ord(_c):04X}'

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 4, 12: 4, 13: 7, 14: 11, 15: 9, 16: 9, 17: 10, 18: 16}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
for _m in re.finditer(r'Total for Question (\d+) = (\d+) mark', _all_qp):
    q, mk = int(_m.group(1)), int(_m.group(2))
    if q in MARKS:
        assert MARKS[q] == mk, f'Q{q} printed {mk} vs MS {MARKS[q]}'

# MCQ answers, cross-checked against the mark scheme text itself
MS_ANSWERS = {1: 'C', 2: 'B', 3: 'C', 4: 'A', 5: 'A', 6: 'C', 7: 'B', 8: 'B', 9: 'D', 10: 'B'}
_seq = re.findall(r'The only correct answer is ([A-D])', _all_ms)
assert len(_seq) == 10 and {i + 1: a for i, a in enumerate(_seq)} == MS_ANSWERS, _seq

# every number recomputed with code
assert abs(2.5 / 0.04 - 62.5) < 1e-9 and abs(10.0 / 62.5 - 0.16) < 1e-9          # Q3
assert abs(0.16 - 0.04 - 0.12) < 1e-9
assert abs(0.5 * 9.81 * 1.6 ** 2 - 12.5568) < 1e-4                                # Q8
assert abs(8 ** (1 / 3) - 2) < 1e-12                                              # Q6
assert abs(81 * 9.81 - 794.61) < 0.01                                             # Q14(b)
assert abs(3700 - 794.61 - 2905.39) < 0.01
assert abs(2905.39 / 81 - 35.87) < 0.01
assert abs(math.cos(math.radians(45)) - 0.7071) < 1e-4                            # Q15
assert abs(math.hypot(8.5, 12.0) - 14.7054) < 0.001                                # Q16(b)
assert abs(math.degrees(math.atan2(8.5, 12.0)) - 35.32) < 0.01
_A = math.pi * (3.3e-4) ** 2 / 4                                                  # Q17(a)(i)
assert abs(_A - 8.553e-8) / 8.553e-8 < 0.001
_sig = 190 / _A
assert abs(_sig - 2.22145e9) / 2.22145e9 < 0.001
_eps = _sig / 170e9
assert abs(_eps - 0.0130673) < 1e-6
_dx = _eps * 0.60
assert abs(_dx - 7.840e-3) < 1e-6
assert abs(math.pi * 9.2e-3 - 0.028903) < 1e-6                                    # Q17(a)(ii)
assert abs(7.8e-3 / 0.028903 - 0.2699) < 0.001
assert abs(0.5 * 78 * 9.4 ** 2 - 3446.04) < 0.01                                  # Q18(b)(i)
assert abs(0.5 * 78 * 1.1 ** 2 - 47.19) < 0.01
assert abs(3446.04 - 47.19 - 3398.85) < 0.01
assert abs(3398.85 / (78 * 9.81) - 4.4419) < 0.001
assert abs(850 * 2.1 - 1785) < 1e-9                                               # Q18(b)(ii)
assert abs(0.5 * 1785 * 2.1 - 1874.25) < 0.01
assert abs(1874.25 / 3446.04 - 0.5439) < 0.001

# =====================================================================
# ink helpers
# =====================================================================
CHECKS = []

def ink(pno, baseline, text, x=47, size=11.5):
    """Handwritten main answer on a dotted row (baseline given)."""
    page = doc[pno]
    if x + F.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1), text[:40]))
    page.insert_text((x, baseline), text, fontsize=size, fontname='wkM',
                     fontfile=MED, color=INK)

def note(pno, baseline, text, x=47, size=9.5):
    """Small side note (regular weight)."""
    page = doc[pno]
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1), 'NOTE ' + text[:36]))
    page.insert_text((x, baseline), text, fontsize=size, fontname='wkR',
                     fontfile=REG, color=INK)

def tail(pno, baseline, text, x):
    """Write the final value on the printed dotted tail of a '... = ' line."""
    ink(pno, baseline, text, x=x, size=11.5)

def mcq_mark(pno, box):
    """Bold cross at the EXACT centre of the printed option box rect."""
    page = doc[pno]
    cx, cy = (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2
    a = 2.9
    assert cx - a > box.x0 and cx + a < box.x1 and cy - a > box.y0 and cy + a < box.y1, \
        f'cross does not fit box {box}'
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)

def arrow(page, tip, angle, ln=8.0, spread=0.42):
    """Small arrowhead at tip for a line drawn along `angle` (radians)."""
    for s in (+spread, -spread):
        page.draw_line(tip, (tip[0] + ln * math.cos(math.pi + angle + s),
                             tip[1] + ln * math.sin(math.pi + angle + s)),
                       color=INK, width=1.2)

# =====================================================================
# SECTION A - MCQ: extract the printed boxes, group them into questions,
# verify letters, cross the correct one at its exact centre, add a note
# =====================================================================
def option_boxes(pno):
    """All printed option boxes on a page with the option letter to their right."""
    page = doc[pno]
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    rects = []
    for d in page.get_drawings():
        r = d['rect']
        if not (5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5):
            continue
        merged = False
        for i, u in enumerate(rects):
            if abs(r.x0 - u.x0) < 2.5 and abs(r.y0 - u.y0) < 2.5:
                if r.get_area() > u.get_area():
                    rects[i] = fitz.Rect(r)
                merged = True
                break
        if not merged:
            rects.append(fitz.Rect(r))
    out = []
    for r in rects:
        cy = (r.y0 + r.y1) / 2
        cand = [s for s in spans
                if s['bbox'][1] <= cy <= s['bbox'][3] and s['bbox'][0] > r.x1 - 1]
        cand.sort(key=lambda s: s['bbox'][0])
        if not cand:
            continue
        letter = cand[0]['text'].strip()
        if letter not in ('A', 'B', 'C', 'D'):
            continue
        out.append((fitz.Rect(r), letter))
    out.sort(key=lambda t: (round(t[0].y0, 1), t[0].x0))
    return out

def group_questions(boxes):
    groups, cur = [], []
    for rect, letter in boxes:
        if cur and letter == 'A':
            groups.append(cur)
            cur = []
        cur.append((rect, letter))
    if cur:
        groups.append(cur)
    for g in groups:
        assert [lt for _, lt in g] == ['A', 'B', 'C', 'D'], f'bad group {[lt for _, lt in g]}'
    return groups

MCQ_PAGES = [1, 2, 3, 4, 5, 6]             # page indexes holding Q1..Q10
N_EXPECTED = {1: 2, 2: 2, 3: 1, 4: 2, 5: 2, 6: 1}
QUESTIONS = []
for pno in MCQ_PAGES:
    boxes = option_boxes(pno)
    groups = group_questions(boxes)
    assert len(groups) == N_EXPECTED[pno], f'page {pno + 1}: {len(groups)} questions found'
    QUESTIONS.extend({lt: rect for rect, lt in g} for g in groups)
assert len(QUESTIONS) == 10

QPNO = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 4, 7: 4, 8: 5, 9: 5, 10: 6}
for q in range(1, 11):
    mcq_mark(QPNO[q], QUESTIONS[q - 1][MS_ANSWERS[q]])

# --- side notes: on the crossed row where space allows, else below option D ---
def row_text_end(pno, box):
    page = doc[pno]
    cy = (box.y0 + box.y1) / 2
    end = 0.0
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                if 'DO NOT' in s['text']:
                    continue
                if s['bbox'][1] <= cy + 3 and s['bbox'][3] >= cy - 3 and s['bbox'][0] > box.x0:
                    end = max(end, s['bbox'][2])
    return end

MCQ_NOTES = {
    1: ['N m s\u207b\u00b9 = J s\u207b\u00b9 = the watt: power. A is N kg\u207b\u00b9; B and D are J \u2014 none has the \u00f7 s'],
    2: ['\u0394W is a scalar (work done has no direction); F and \u0394s are vectors \u2014 only row B'],
    3: ['extension \u221d load: 2.5 N \u2192 4.0 cm, so 10.0 N \u2192 16.0 cm total; x = 16.0 \u2212 4.0 = 12.0 cm'],
    4: ['mass (balance) + length (metre rule) + wire diameter (micrometer \u2014 vernier too coarse)'],
    5: ['only A has R at right angles to F and T, and T long enough to balance W\u2019s ramp component'],
    6: ['F = 6\u03c0\u03b7rv \u221d r at the same v; volume \u00d78 \u2192 radius \u00d72 (r\u00b3 \u221d V), so F doubles: 2F'],
    7: ['cooling raises the viscosity \u03b7; weight = 6\u03c0\u03b7rv at terminal velocity, so v decreases'],
    8: ['dropped = released from rest (u = 0): s = \u00bdat\u00b2 = \u00bd \u00d7 9.81 \u00d7 1.6\u00b2 = 12.56 \u2248 13 m'],
    9: ['A and B start at v \u2260 0 (dropped = rest: wrong); C rebounds faster than impact: wrong'],
    10: ['lower viscosity \u2192 less drag \u2192 faster flow \u2192 greater volume transferred each second'],
}
for q in range(1, 11):
    _pno = QPNO[q]
    qboxes = QUESTIONS[q - 1]
    box = qboxes[MS_ANSWERS[q]]
    lines = MCQ_NOTES[q]
    nx = row_text_end(_pno, box) + 14
    ny = box.y1
    width = max(R.text_length(ln, 9.5) for ln in lines)
    if nx + width > 546:            # long options: no room on the row
        nx, ny = 115, qboxes['D'].y1 + 10
    for i, ln in enumerate(lines):
        note(_pno, ny + i * 13.0, ln, x=nx)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme,
# with the steps Edexcel skips written out in full
# =====================================================================

# ---- p8 / Q11(a)(i) (1): gravitational field strength ----
p = 7
ink(p, 200.0, 'the (gravitational) force per unit mass acting on an object (weight \u00f7 mass)')
note(p, 228.2, '(its unit is N kg\u207b\u00b9: one newton of force for each kilogram of mass)')

# ---- p8 / Q11(a)(ii) (1): centre of gravity ----
ink(p, 326.7, 'the single point through which the whole weight of an object can be assumed')
ink(p, 354.9, 'to act, whichever way the object is turned.')

# ---- p8 / Q11(b) (2): show that g gives a = 9.81 m s-2 ----
ink(p, 477.4, 'in free fall the only force on the object is its weight (air resistance ignored),')
ink(p, 505.5, 'so the resultant force is F = mg')
ink(p, 533.7, 'Newton\u2019s second law, \u03a3F = ma, gives mg = ma; the mass m cancels, leaving a = g,')
ink(p, 561.9, 'so a = 9.81 m s\u207b\u00b2.  (1 N = 1 kg m s\u207b\u00b2, so N kg\u207b\u00b9 = m s\u207b\u00b2 \u2014 the values of g')
ink(p, 590.1, 'in N kg\u207b\u00b9 and in m s\u207b\u00b2 are numerically equal, only the units differ.)')

# ---- p9 / Q12 (4): two reasons Student B is better ----
p = 8
ink(p, 270.1, 'reason 1: student A starts and stops his stopwatch by hand, so his reaction time')
ink(p, 298.3, '(about 0.2 s) is added to, or lost from, the measured time; student B\u2019s timer')
ink(p, 326.5, 'starts and stops automatically, so it has no reaction-time error at all.')
ink(p, 354.7, 'this matters because the reaction time is large compared with the fall time being')
ink(p, 382.8, 'measured (well under 1 s), so it would badly distort the result.')
ink(p, 411.0, 'reason 2: student B\u2019s timer has the smaller resolution (0.001 s against 0.01 s),')
ink(p, 439.2, 'so the percentage uncertainty in t is smaller.')
note(p, 467.4, '(a smaller uncertainty in t also gives a smaller uncertainty in g, since g \u221d 1 \u00f7 t\u00b2.)')

# ---- p10 / Q13(a) (2): expressions for P and Q ----
p = 9
tail(p, 693.8, 'D \u2212 h', x=115)
note(p, 693.8, '(the cylinder rises D \u2212 h before its top end reaches the surface)', x=180)
tail(p, 722.0, 'D', x=116)
note(p, 722.0, '(total rise = D \u2212 h + h = D, when the bottom just leaves the water)', x=180)

# ---- p11 / Q13(b) (5, QWC): explain the shape of the graph ----
p = 10
ink(p, 114.2, 'while the cylinder is completely underwater, tension = weight \u2212 upthrust (drag is')
ink(p, 142.4, 'negligible because it moves at a slow, steady speed).')
ink(p, 170.5, 'the cylinder is fully submerged, so the volume of water it displaces does not change.')
ink(p, 198.7, 'upthrust = weight of the displaced water, so the upthrust stays constant, and the')
ink(p, 226.9, 'tension (weight \u2212 upthrust) stays constant \u2014 the first flat part of the graph.')
ink(p, 255.1, 'as the cylinder emerges, the submerged volume decreases, so the weight of the')
ink(p, 283.3, 'displaced water decreases and the upthrust gets smaller.')
ink(p, 311.4, 'tension = weight \u2212 upthrust, so the tension rises while it emerges \u2014 the sloping')
ink(p, 339.6, 'middle part of the graph (it covers exactly the cylinder\u2019s height h).')
ink(p, 367.8, 'once the cylinder is completely clear of the water the upthrust is zero, so the')
ink(p, 396.0, 'tension equals the full weight \u2014 a larger, constant value: the second flat part.')
note(p, 424.1, '(the speed is the same throughout, so the drag stays negligible and does not')
note(p, 437.0, 'affect the shape; the two flat sections differ only because the upthrust differs.)')

# ---- p12 / Q14(a) (2): how the exhaust lifts the spacecraft ----
p = 11
ink(p, 361.2, 'by Newton\u2019s third law, as the spacecraft pushes the hot gases downwards, the gases')
ink(p, 386.6, 'push back up on the spacecraft with an equal and opposite force (thrust).')
ink(p, 411.9, 'this upward thrust is greater than the spacecraft\u2019s weight, so there is a resultant')
ink(p, 437.2, 'upward force \u2014 and by \u03a3F = ma the spacecraft accelerates away from the ground.')

# ---- p12 / Q14(b) (4): acceleration from apparent weight ----
ink(p, 569.4, '\u2018apparent weight\u2019: the upward normal contact force R of the seat on the crew member')
ink(p, 594.8, 'weight: W = mg = 81 kg \u00d7 9.81 N kg\u207b\u00b9 = 794.6 N (downwards)')
ink(p, 620.1, 'resultant upward force on the crew member: R \u2212 W = 3700 \u2212 794.6 = 2905.4 N')
ink(p, 645.5, 'Newton\u2019s second law (\u03a3F = ma): 2905.4 N = 81 kg \u00d7 a, so a = 2905.4 \u00f7 81 = 35.9 m s\u207b\u00b2')
ink(p, 670.8, 'the crew member accelerates with the spacecraft, so this is also the')
ink(p, 696.1, 'spacecraft\u2019s acceleration: 36 m s\u207b\u00b2 (to 2 significant figures).')
tail(p, 772.1, '36 m s\u207b\u00b2', x=370)

# ---- p13 / Q14(c) (2): why the empty tanks are dropped ----
p = 12
ink(p, 152.2, 'once empty, a tank and its rocket are dead mass: they no longer produce thrust.')
ink(p, 180.4, 'dropping them reduces the spacecraft\u2019s mass, so a = resultant force \u00f7 m increases')
ink(p, 208.5, 'for the same thrust;')
note(p, 236.7, '(it also reduces the weight to be lifted, so less fuel and energy are used.)')

# ---- p13 / Q14(d) (3): how the parachutes slow the capsule ----
ink(p, 373.2, 'the parachute has a very large cross-sectional area, so the air resistance (drag)')
ink(p, 401.4, 'on capsule + parachute grows very quickly as the capsule moves through the air.')
ink(p, 429.5, 'the drag soon becomes larger than the weight, so the resultant force now acts')
ink(p, 457.7, 'upwards \u2014 opposite to the direction of motion \u2014 and the capsule decelerates.')
ink(p, 485.9, 'as it slows, the drag falls until it equals the weight again: the resultant force')
ink(p, 514.1, 'is zero and the capsule continues down at a new, lower (terminal) speed.')

# ---- p14 / Q15(a)(i) (3): show that uA = 0.707 uB / cos(theta) ----
p = 13
ink(p, 398.1, 'the projectiles cover the same horizontal distance OP in the same time t, and with')
ink(p, 426.3, 'no air resistance the horizontal velocity stays constant \u2014 so their horizontal')
ink(p, 454.4, 'components are equal:  uA cos\u03b8 = uB cos45\u00b0   (resolving each velocity horizontally)')
ink(p, 482.6, 'cos45\u00b0 = 1 \u00f7 \u221a2 = 0.707 (to 3 significant figures)')
ink(p, 510.8, 'rearranging:  uA = 0.707 uB \u00f7 cos\u03b8   (shown)')

# ---- p14 / Q15(a)(ii) (2): why uA > uB ----
ink(p, 609.3, 'in the diagram A climbs higher than B yet reaches the same horizontal point, so A')
ink(p, 637.5, 'is launched at the larger angle:  \u03b8 > 45\u00b0.')
ink(p, 665.6, 'then cos\u03b8 < cos45\u00b0, i.e. cos\u03b8 < 0.707.')
ink(p, 693.8, 'dividing by a smaller number gives a larger result, so from (a)(i):')
ink(p, 722.0, 'uA = 0.707 uB \u00f7 cos\u03b8  >  0.707 uB \u00f7 0.707  =  uB')
ink(p, 750.2, 'hence uA > uB, as required.')

# ---- p15 / Q15(b) (4): sketch the vertical velocity-time graphs ----
p = 14
# printed axes: vertical x=123.6 (y 174.1-458.7); horizontal y=317.5 (x 123.6-474.7)
# printed 't' label centred at x=412.8 below the axis; '0' at the origin
TX0, TY0 = 123.6, 317.5
XT = 412.8                                   # position of printed 't' mark
assert any(abs(d['rect'].y0 - TY0) < 1 and abs(d['rect'].x0 - TX0) < 2
           for d in doc[p].get_drawings() if abs(d['rect'].height) < 1), 'time axis missing'
SLOPE = 0.22                                 # pt per pt: gradient -g, same for both
t_half = (TX0 + XT) / 2                      # 268.2
yB0 = TY0 - SLOPE * (t_half - TX0)           # B starts so it crosses 0 exactly at t/2
yA0 = 210.0                                  # A starts higher (uA sin(theta) > uB sin45)
yA_end = yA0 + SLOPE * (XT - TX0)
yB_end = yB0 + SLOPE * (XT - TX0)
assert abs((TY0 - yB0) / SLOPE - (t_half - TX0)) < 1.0           # B crosses zero at t/2
assert yA_end < TY0 and yB_end > TY0                             # A ends above 0, B below
page = doc[p]
page.draw_line((TX0 + 2, yA0), (XT, yA_end), color=INK, width=1.5)
page.draw_line((TX0 + 2, yB0), (XT, yB_end), color=INK, width=1.5)
# t/2 tick and label on the time axis
page.draw_line((t_half, TY0 - 4.5), (t_half, TY0 + 4.5), color=INK, width=1.0)
note(p, TY0 + 19, 't/2', x=t_half - 6, size=9.5)
# line labels
ink(p, yA_end - 3, 'A', x=XT + 9, size=11.5)
ink(p, yB_end + 9, 'B', x=XT + 9, size=11.5)
note(p, 190, '(parallel lines: in free fall both lose vertical speed at the same rate, g)', x=140)

# ---- p16 / Q16(a) (4, QWC): why larger droplets land first ----
p = 15
ink(p, 152.2, 'a droplet first accelerates, but the drag grows with speed until drag = weight;')
ink(p, 180.4, 'then the resultant force is zero and it falls at a constant (terminal) velocity')
ink(p, 208.5, '(the upthrust is negligible, as the question states).')
ink(p, 236.7, 'at terminal velocity:  weight = drag.')
ink(p, 264.9, 'weight of a spherical droplet = volume \u00d7 density \u00d7 g = (4 \u00f7 3) \u00d7 \u03c0r\u00b3 \u00d7 \u03c1g')
ink(p, 293.1, 'drag is given by Stokes\u2019 law:  F = 6\u03c0\u03b7rv')
ink(p, 321.2, 'so (4 \u00f7 3)\u03c0r\u00b3\u03c1g = 6\u03c0\u03b7rv, which gives v = (4 \u00f7 3)\u03c0r\u00b3\u03c1g \u00f7 6\u03c0\u03b7r = (2\u03c1g \u00f7 9\u03b7) \u00d7 r\u00b2')
ink(p, 349.4, 'so the terminal velocity is proportional to the square of the radius:  v \u221d r\u00b2.')
ink(p, 377.6, 'a droplet with twice the radius therefore falls at four times the terminal velocity.')
ink(p, 405.8, 'larger droplets have the greater terminal velocity, so they reach the ground first.')

# ---- p17 / Q16(b)(i) (3): scaled vector diagram ----
p = 16
SCALE = 28.35                                # 1 cm : 1 m s-1
Ox, Oy = 150.0, 165.0
Ay = Oy + 8.5 * SCALE                        # 406.0
Bx = Ox + 12.0 * SCALE                       # 490.2
page = doc[p]
page.draw_line((Ox, Oy), (Ox, Ay), color=INK, width=1.5)          # rain: down
page.draw_line((Ox, Ay), (Bx, Ay), color=INK, width=1.5)          # wind: across
res_ang = math.atan2(Ay - Oy, Bx - Ox)
res_len = math.hypot(Bx - Ox, Ay - Oy)
assert abs(8.5 * SCALE - (Ay - Oy)) < 0.5 and abs(12.0 * SCALE - (Bx - Ox)) < 0.5
assert abs(res_len - 14.7054 * SCALE) < 1.5                   # resultant to scale
Rtip = (Bx, Ay)
Rend = (Bx - 8 * math.cos(res_ang), Ay - 8 * math.sin(res_ang))
page.draw_line((Ox, Oy), Rend, color=INK, width=1.5)              # resultant
arrow(page, (Ox, Ay), math.pi / 2)                                # arrows consistent
arrow(page, (Bx, Ay), 0.0)
arrow(page, Rtip, res_ang)
ink(p, 290, '8.5 m s\u207b\u00b9', x=160, size=10.5)
ink(p, 398, '12.0 m s\u207b\u00b9', x=265, size=10.5)
ink(p, 270, '14.7 m s\u207b\u00b9 (resultant)', x=330, size=10.5)
note(p, 455, 'scale: 1 cm : 1 m s\u207b\u00b9', x=150)
note(p, 488, 'magnitude: v = \u221a(8.5\u00b2 + 12.0\u00b2) = \u221a216.25 = 14.7 m s\u207b\u00b9 \u2248 15 m s\u207b\u00b9', x=150)
note(p, 513, 'direction: tan\u03b8 = 8.5 \u00f7 12.0 \u2192 \u03b8 = 35.3\u00b0 \u2248 35\u00b0 below the horizontal', x=150)

# ---- p17 / Q16(b)(ii) (2): resultant velocity ----
tail(p, 723.4, '15 m s\u207b\u00b9', x=285)
tail(p, 757.3, '35\u00b0 below the horizontal', x=161)
note(p, 757.3, '(tan\u03b8 = 8.5 \u00f7 12.0 \u2192 \u03b8 = 35.3\u00b0)', x=340)

# ---- p18 / Q17(a)(i) (4): show that the extension is about 8 mm ----
p = 17
ink(p, 531.4, 'the string is a cylinder, so its cross-sectional area is  A = \u03c0d\u00b2 \u00f7 4')
ink(p, 559.6, 'A = \u03c0 \u00d7 (3.3 \u00d7 10\u207b\u2074 m)\u00b2 \u00f7 4 = 8.55 \u00d7 10\u207b\u2078 m\u00b2')
ink(p, 587.8, 'stress = force \u00f7 area:  \u03c3 = 190 N \u00f7 8.55 \u00d7 10\u207b\u2078 m\u00b2 = 2.22 \u00d7 10\u2079 Pa')
ink(p, 615.9, 'the Young modulus is stress \u00f7 strain (E = \u03c3 \u00f7 \u03b5), so the strain is  \u03b5 = \u03c3 \u00f7 E')
ink(p, 644.1, '\u03b5 = 2.22 \u00d7 10\u2079 \u00f7 170 \u00d7 10\u2079 = 0.0131  (strain has no unit)')
ink(p, 672.3, 'strain = extension \u00f7 original length, so  \u0394x = \u03b5 \u00d7 x = 0.0131 \u00d7 0.60 m')
ink(p, 700.5, '\u0394x = 7.84 \u00d7 10\u207b\u00b3 m = 7.8 mm \u2248 8 mm  (shown)')

# ---- p19 / Q17(a)(ii) (2): number of turns ----
p = 18
ink(p, 154.6, 'one full turn winds on a length equal to the circumference of the cylinder:')
ink(p, 182.8, 'c = \u03c0d = \u03c0 \u00d7 9.2 \u00d7 10\u207b\u00b3 m = 0.0289 m')
ink(p, 211.0, 'turns = extension \u00f7 circumference = 7.8 \u00d7 10\u207b\u00b3 \u00f7 0.0289 = 0.27  (\u2248 0.3)')
tail(p, 267.3, '0.3 turns', x=370)

# ---- p19 / Q17(b)(i) (1): elastic limit ----
ink(p, 361.6, 'the maximum stress (or force) a material can take and still return to its original')
ink(p, 389.8, 'length when the stress (force) is removed.')

# ---- p19 / Q17(b)(ii) (3): why a high elastic limit matters ----
ink(p, 461.0, 'tuning puts a large tension in the string, and plucking adds further stress on top')
ink(p, 489.2, 'of it; the stress must stay below the elastic limit at all times.')
ink(p, 517.3, 'with a high elastic limit the string does not plastically deform: it returns to its')
ink(p, 545.5, 'original length whenever the force is removed.')
ink(p, 573.7, 'if the string did stretch permanently, its length \u2014 and so its tension and the')
ink(p, 601.9, 'frequency it produces \u2014 would keep changing, and the guitar would go out of tune.')
note(p, 630.1, '(a high elastic limit keeps the note the same every time the string is plucked.)')

# ---- p20 / Q18(a) (3): energy transfers with the pole ----
p = 19
ink(p, 437.6, 'as the athlete plants the pole it bends: kinetic energy is transferred to elastic')
ink(p, 465.8, '(strain) potential energy stored in the pole.')
ink(p, 493.9, 'as the pole straightens, this elastic potential energy is transferred to')
ink(p, 522.1, 'gravitational potential energy of the athlete (and to kinetic energy).')
ink(p, 550.3, 'the pole can store far more elastic energy than the athlete\u2019s legs can in a jump.')
ink(p, 578.5, 'so more of the athlete\u2019s kinetic energy becomes gravitational potential energy;')
ink(p, 606.6, '\u0394Egrav = mg\u0394h, so a larger \u0394Egrav means a larger \u0394h \u2014')
ink(p, 634.8, 'the athlete reaches a greater maximum height.')

# ---- p21 / Q18(b)(i) (4): maximum change in height ----
p = 20
ink(p, 200.1, 'use energy, not v\u00b2 = u\u00b2 + 2as: the pole does work on the athlete, so this is not')
ink(p, 228.3, 'free fall.  \u0394Egrav = \u0394Ek = \u00bdm(9.4\u00b2) \u2212 \u00bdm(1.1\u00b2)')
ink(p, 256.5, '= \u00bd \u00d7 78 \u00d7 88.36 \u2212 \u00bd \u00d7 78 \u00d7 1.21 = 3446.0 \u2212 47.2 = 3398.8 J')
ink(p, 284.7, '\u0394h = 3398.8 \u00f7 (mg) = 3398.8 \u00f7 (78 \u00d7 9.81) = 4.44 m')
tail(p, 341.0, '4.4 m', x=370)

# ---- p21 / Q18(b)(ii) (5): proportion of KE stored in the pole ----
ink(p, 463.3, 'the pole behaves as a spring (Hooke\u2019s law):  F = k\u0394x = 850 \u00d7 2.1 = 1785 N')
ink(p, 491.5, 'the force starts at zero and grows in proportion to the bend, so the energy stored')
ink(p, 519.7, 'is the area under the force\u2013extension graph \u2014 a triangle:  Eel = \u00bdF\u0394x  (not F\u0394x).')
ink(p, 547.8, 'Eel = \u00bd \u00d7 1785 \u00d7 2.1 = 1874 J')
ink(p, 576.0, 'initial kinetic energy of the athlete:  Ek = \u00bdmv\u00b2 = \u00bd \u00d7 78 \u00d7 9.4\u00b2 = 3446 J')
ink(p, 604.2, 'proportion of the initial kinetic energy stored in the pole = Eel \u00f7 Ek')
ink(p, 632.4, '= 1874 \u00f7 3446 = 0.54')
tail(p, 716.9, '0.54', x=370)

# ---- p22 / Q18(c) (4): two properties for the pole ----
p = 21
ink(p, 128.2, 'property 1: a low Young modulus (a low stiffness).')
ink(p, 156.4, 'explanation: the pole bends easily, storing elastic strain energy as it flexes.')
ink(p, 184.5, 'property 2: a high elastic limit.')
ink(p, 212.7, 'explanation: the pole straightens instead of keeping a permanent bend, so it')
ink(p, 240.9, 'returns to its original shape for jump after jump.')
note(p, 269.1, '(also valid: strong / high UTS \u2014 it must not snap under the large forces; and low')
note(p, 282.0, 'density \u2014 a lighter pole is easier to carry on the run and wastes less energy.)')

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
print('pages', fitz.open(OUT).page_count)
