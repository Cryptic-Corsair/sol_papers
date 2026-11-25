"""
WPH01/01 June 2018 - solved paper generator.
Layer: original vector QP pages (P51632A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as Jan 2016 - Jan 2018 papers).
  * answers copied from the June 2018 mark scheme (WPH01_01_1806_MS)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers, alternatives,
    notes, box crosses and drawings
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, drawn at
    the EXACT centre of the extracted vector box rect (no hand-coded coords),
    with a short side note (answers 1D 2C 3C 4C 5B 6D 7C 8C 9A 10C)
  * drawn ink where the paper asks for it:
      Q13(b)     tangent at t = 0.64 s on the printed velocity-time graph
                 (gradient 3.5 m s-2, within the MS window 2.8-3.6)
      Q15(a)(i)  free-body force diagram from the printed dot: weight W down,
                 air resistance D opposite to the velocity at X
      Q17(b)(i)  straight line through the origin on the printed axes
      Q18(a)     laminar: parallel continuation lines;
                 turbulent: crossing lines and eddies
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2018-june-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2018-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P51632A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Tuesday 15 May 2018' in _all_qp
_ms = fitz.open('/home/z/my-project/work/sources/wph01-2018-june-ms.pdf')
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'Summer 2018' in _all_ms and 'WPH01' in _all_ms

# ---------- font coverage of every special character used ----------
SPECIAL = ('\u207b\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2070'   # superscripts
           '\u2248\u2212\u00d7\u00f7\u0394\u03b7\u03c1\u03c0\u03b8\u00b0\u00bd\u221d\u2081')
for _c in SPECIAL:
    assert F.has_glyph(ord(_c)), f'missing glyph {ord(_c):04X}'

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 3, 12: 3, 13: 6, 14: 6, 15: 10, 16: 8, 17: 9, 18: 11, 19: 14}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# every "(Total for Question N = X marks)" line in the QP must match
import re
for _m in re.finditer(r'Total for Question (\d+) = (\d+) mark', _all_qp):
    q, mk = int(_m.group(1)), int(_m.group(2))
    if q in MARKS:
        assert MARKS[q] == mk, f'Q{q} printed {mk} vs MS {MARKS[q]}'

# MCQ answers, cross-checked against the mark scheme text itself
MS_ANSWERS = {1: 'D', 2: 'C', 3: 'C', 4: 'C', 5: 'B', 6: 'D', 7: 'C', 8: 'C', 9: 'A', 10: 'C'}
_seq = re.findall(r'The only correct answer is ([A-D])', _all_ms)
assert len(_seq) == 10 and {i + 1: a for i, a in enumerate(_seq)} == MS_ANSWERS, _seq

assert abs(1.0e-5 / (6 * math.pi * 9.0e-4 * 0.55e-3) - 1.0717) < 0.005      # Q11(a)
assert abs(75 / 1.1 - 68.2) < 0.05 and abs(0.55 * 75 / 1.1 - 37.5) < 0.05   # Q12
assert abs((343.7 - 201.9) / 283.6 / ((403.3 - 362.75) / 283.7) - 3.50) < 0.02   # Q13(b) tangent
assert abs(35 * math.cos(math.radians(25)) - 31.72) < 0.005                  # Q15(b)
assert abs(35 * math.sin(math.radians(25)) - 14.79) < 0.005
assert abs(2 * 14.79 / 9.81 - 3.02) < 0.005
assert abs(31.72 * 3.02 - 95.8) < 0.05
assert abs(0.5 * 1100 * 95e-6 * 0.45 ** 2 - 0.0106) < 0.0005                 # Q18(b)(ii)
assert abs(1100 * 95e-6 * 9.81 * 0.40 - 0.4105) < 0.0005
assert abs((470 * 9.81 - 2500) / 470 - 4.49) < 0.01                          # Q19(a)(i)
assert abs(470 * 9.81 - 2500 - 2111) < 1                                     # Q19(a)(iii)
assert abs((250 / 9.81 / 1030)) < 0.025 and abs((250 / 9.81 / 1030) - 0.0248) < 0.0003  # Q19(b)
assert abs((6 * 0.0248 / math.pi) ** (1 / 3) - 0.3617) < 0.001

# =====================================================================
# ink helpers
# =====================================================================
CHECKS = []

def ink(pno, baseline, text, x=47, size=11.5):
    """Handwritten main answer on a dotted row (baseline given)."""
    page = doc[pno]
    if x + F.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1)))
    page.insert_text((x, baseline), text, fontsize=size, fontname='wkM',
                     fontfile=MED, color=INK)

def note(pno, baseline, text, x=47, size=9.5):
    """Small side note (regular weight)."""
    page = doc[pno]
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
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
    """All printed option boxes on a page with the option letter to their right.
    Duplicate rects (stroke/fill layers) are merged; the result is sorted by y."""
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
        # merge the 2-3 layered rects of one printed box (stroke + fills):
        # keep the largest-area rect of each proximity group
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
    """Group the sorted (rect, letter) list into questions of A,B,C,D."""
    groups, cur = [], []
    for rect, letter in boxes:
        if cur and letter == 'A':                     # new question starts at A
            groups.append(cur)
            cur = []
        cur.append((rect, letter))
    if cur:
        groups.append(cur)
    for g in groups:
        assert [lt for _, lt in g] == ['A', 'B', 'C', 'D'], f'bad group {[lt for _, lt in g]}'
    return groups

MCQ_PAGES = [1, 2, 3, 4, 5]                # page indexes holding Q1..Q10
QUESTIONS = []                             # list of dicts letter -> rect, per question
for pno in MCQ_PAGES:
    boxes = option_boxes(pno)
    n_expected = {1: 3, 2: 2, 3: 2, 4: 2, 5: 1}[pno]
    groups = group_questions(boxes)
    assert len(groups) == n_expected, f'page {pno+1}: {len(groups)} questions found'
    QUESTIONS.extend({lt: rect for rect, lt in g} for g in groups)
assert len(QUESTIONS) == 10

# --- cross the correct option of every question ---
for q in range(1, 11):
    _pno = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3, 8: 4, 9: 4, 10: 5}[q]
    mcq_mark(_pno, QUESTIONS[q - 1][MS_ANSWERS[q]])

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
    1: ['work done is a scalar; weight (a force) is a vector'],
    2: ['Pa = kg m\u207b\u00b9 s\u207b\u00b2, so Pa s = kg m\u207b\u00b9 s\u207b\u00b9'],
    3: ['malleable: deforms plastically under compression without fracturing'],
    4: ['a = \u0394v \u00f7 \u0394t = 30 m s\u207b\u00b9 \u00f7 7.5 s = 4.0 m s\u207b\u00b2'],
    5: ['P and Q are lifted higher than R, so \u0394Egrav = mg\u0394h is largest for P and Q'],
    6: ['W = area to the left of the line, larger than the triangle \u00bdF\u2081x\u2081'],
    7: ['gradient (velocity) decreasing, so decelerating: force opposite to the motion'],
    8: ['N1: box in equilibrium, so upward force of table = weight of box'],
    9: ['N3 pair: force of box on table and force of table on box'],
    10: ['the load is shared, so each spring carries half the force: k doubles, x halves'],
}
for q in range(1, 11):
    _pno = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3, 8: 4, 9: 4, 10: 5}[q]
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
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11(a) (2): terminal speed from Stokes' law ----
p = 6
ink(p, 395.5, 'use Stokes\u2019 law: F = 6\u03c0\u03b7rv, with the radius r = d \u00f7 2 = 0.55 \u00d7 10\u207b\u00b3 m')
ink(p, 423.7, '1.0 \u00d7 10\u207b\u2075 N = 6\u03c0 \u00d7 9.0 \u00d7 10\u207b\u2074 Pa s \u00d7 0.55 \u00d7 10\u207b\u00b3 m \u00d7 v')
ink(p, 451.8, 'v = 1.0 \u00d7 10\u207b\u2075 \u00f7 (6\u03c0 \u00d7 9.0 \u00d7 10\u207b\u2074 \u00d7 0.55 \u00d7 10\u207b\u00b3) = 1.07 m s\u207b\u00b9')
ink(p, 480.0, 'so v = 1.1 m s\u207b\u00b9 (to 2 significant figures)')
tail(p, 510.9, '1.1 m s\u207b\u00b9', x=444)

# ---- p7 / Q11(b) (1): assumption ----
ink(p, 574.3, 'the flow of the water around the stone is laminar (or: the stone is a smooth')
ink(p, 602.5, 'sphere), as assumed by Stokes\u2019 law.')

# ---- p8 / Q12 (3): distance XY ----
p = 7
ink(p, 368.1, 'the boat travels across at 1.1 m s\u207b\u00b9, so time to cross = 75 m \u00f7 1.1 m s\u207b\u00b9 = 68.2 s')
ink(p, 396.2, 'while it crosses, the current carries it east at 0.55 m s\u207b\u00b9 for the same time,')
ink(p, 424.4, 'so XY = 0.55 m s\u207b\u00b9 \u00d7 68.2 s = 37.5 m')
ink(p, 452.6, 'XY = 38 m (to 2 significant figures)')
note(p, 480.7, '(the 1.1 m s\u207b\u00b9 and 0.55 m s\u207b\u00b9 are perpendicular, so they are treated separately.)')
tail(p, 708.8, '38 m', x=442)

# ---- p9 / Q13(a) (3): shape of the velocity-time graph ----
p = 8
ink(p, 453.6, 'The ball bearing decelerates at first, then accelerates towards the magnet.')
ink(p, 481.7, 'The initial deceleration is due to friction/drag between the ball bearing and')
ink(p, 509.9, 'the bench, which opposes the motion and slows the ball bearing down.')
ink(p, 538.1, 'The final acceleration is due to the magnetic attraction of the magnet,')
ink(p, 566.3, 'which increases as the ball bearing gets closer to the magnet.')

# ---- p9 / Q13(b) (3): maximum acceleration + tangent on the graph ----
ink(p, 660.6, 'the greatest acceleration is the greatest gradient, at the steep end of the graph:')
ink(p, 688.8, 'a tangent is drawn at t = 0.64 s; from it, \u0394v = 0.50 m s\u207b\u00b9 and \u0394t = 0.14 s,')
ink(p, 716.9, 'so a = \u0394v \u00f7 \u0394t = 0.50 \u00f7 0.14 \u2248 3.5 m s\u207b\u00b2')
tail(p, 747.8, '3.5 m s\u207b\u00b2', x=442)
# printed graph: t=0 at x=220.9 (283.7 pt per s); v=0 at y=343.7 (283.6 pt per m/s)
TX0, TY0, TS, VS = 220.9, 343.7, 283.7, 283.6
t1, t2 = 0.50, 0.643
x1g, x2g = TX0 + t1 * TS, TX0 + t2 * TS
y1g, y2g = TY0, TY0 - (t2 - t1) * 3.497 * VS / 1.0   # gradient 3.497 in graph units
assert abs((y1g - y2g) / VS / ((x2g - x1g) / TS) - 3.50) < 0.02
page = doc[p]
page.draw_line((x1g, y1g), (x2g, y2g), color=INK, width=1.5)
note(p, 328.0, 'tangent', x=374, size=8)

# ---- p10 / Q14(a) (1): tough ----
p = 9
ink(p, 134.2, 'a material that absorbs a large amount of energy (per unit volume) before it')
ink(p, 162.4, 'fractures \u2014 it undergoes a large amount of plastic deformation without breaking')

# ---- p10 / Q14(b)(i) (1): point for heights ----
ink(p, 514.5, 'the centre of gravity (centre of mass) of the hammer')
note(p, 542.6, '(the heights are measured to the hammer\u2019s centre of gravity.)')

# ---- p10 / Q14(b)(ii) (1): energy transferred ----
ink(p, 608.8, 'energy transferred to the sample = mg(H \u2212 h)')
ink(p, 637.0, '(the hammer falls from height H and only rises to h, losing mg(H \u2212 h).)')

# ---- p11 / Q14(c) (3): toughness with temperature ----
p = 10
ink(p, 420.2, 'as the temperature increases, the toughness of the steel increases (at low')
ink(p, 448.4, 'temperature the steel is not tough; at high temperature it is very tough).')
ink(p, 476.6, 'at low temperatures the steel is brittle \u2014 it is not tough, so it fractures')
ink(p, 504.8, 'easily; as the temperature increases it becomes less brittle.')
ink(p, 532.9, 'at high temperatures the steel is malleable: a tough material can undergo a')
ink(p, 561.1, 'large plastic deformation (it deforms) instead of fracturing.')

# ---- p12 / Q15(a)(i) (2): free-body force diagram at X ----
p = 11
page = doc[p]
CX, CY = 297.55, 366.15            # centre of the printed dot (position X)
# weight: straight down from the dot
Wend = (CX, CY + 62)
page.draw_line((CX, CY + 5), Wend, color=INK, width=1.5)
arrow(page, Wend, math.pi / 2)
# air resistance: opposite to the velocity at X (velocity is up-right at ~17 deg)
vx, vy = 199.7, -60.6              # tangent of path P at X (from the printed bezier)
vl = math.hypot(vx, vy)
ux, uy = vx / vl, vy / vl          # (0.953, -0.289): right and up
dx, dy = -ux, -uy                  # drag = opposite: (-0.953, +0.289) left and down
Dstart = (CX + 5 * dx, CY + 5 * dy)
Dend = (CX + 48 * dx, CY + 48 * dy)
page.draw_line(Dstart, Dend, color=INK, width=1.5)
arrow(page, Dend, math.atan2(dy, dx))
note(p, 424.5, 'W', x=304, size=9)
note(p, 388.0, 'D', x=238, size=9)
note(p, 372.0, 'W: weight of the ball (downwards)', x=330)
note(p, 385.0, 'D: air resistance, opposite to the', x=330)
note(p, 398.0, 'velocity of the ball at X on path P', x=330)

# ---- p12 / Q15(a)(ii) (4, QWC): differences between path P and path Q ----
ink(p, 496.6, 'path P has a shorter range than path Q: air resistance slows the ball down,')
ink(p, 524.8, 'so its horizontal velocity decreases (there is a backward horizontal force')
ink(p, 553.0, 'on the ball, giving a horizontal deceleration), and it lands sooner.')
ink(p, 581.1, 'path P also reaches a lower maximum height than path Q: while the ball rises,')
ink(p, 609.3, 'air resistance adds a downward force to its weight, so the vertical')
ink(p, 637.5, 'deceleration is greater and the average vertical velocity is lower.')

# ---- p13 / Q15(b) (4): will six 'runs' be scored? ----
p = 12
ink(p, 162.2, 'horizontal component of u: 35 \u00d7 cos25\u00b0 = 31.72 m s\u207b\u00b9')
ink(p, 190.4, 'vertical component of u: 35 \u00d7 sin25\u00b0 = 14.79 m s\u207b\u00b9')
ink(p, 218.5, 'time of flight: vertically the ball returns to its launch height (s = 0), so')
ink(p, 246.7, 't = 2 \u00d7 14.79 \u00f7 9.81 = 3.02 s')
ink(p, 274.9, 'range = 31.72 m s\u207b\u00b9 \u00d7 3.02 s = 95.8 m')
ink(p, 303.0, 'the boundary is 85 m away and 95.8 m > 85 m, so the ball lands beyond the')
ink(p, 331.2, 'boundary before it bounces: six \u2018runs\u2019 are scored.')

# ---- p14 / Q16(a) (3): criticise the statement of Newton's first law ----
p = 13
ink(p, 158.2, '\u201cexternal force\u201d should be \u201cresultant force\u201d: an object can have external forces')
ink(p, 186.4, 'acting on it (its weight and the normal contact force) and not accelerate;')
ink(p, 214.5, 'only a zero RESULTANT force means no acceleration.')
ink(p, 242.7, '\u201cno motion\u201d is not always true: with no resultant force the object could be')
ink(p, 270.9, 'moving \u2014 it then continues to move at a constant velocity in a straight line.')
ink(p, 299.1, 'so: with no resultant force, an object stays at rest or keeps a constant')
ink(p, 327.2, 'velocity (its acceleration is zero).')

# ---- p15 / Q16(b) (5, QWC): pulling does less work than pushing ----
p = 14
ink(p, 473.2, 'when the person pulls, the force of the person on the trolley has an upward')
ink(p, 501.4, 'component, so the normal contact force of the ground on the trolley is less')
ink(p, 529.6, 'than it is when the trolley is pushed.')
ink(p, 557.8, 'a smaller normal contact force means a smaller frictional force between the')
ink(p, 585.9, 'trolley and the ground.')
ink(p, 614.1, 'with less friction to overcome, the horizontal force the person must apply')
ink(p, 642.3, 'to keep the trolley moving at a steady speed is smaller.')
ink(p, 670.5, 'work done = force \u00d7 distance moved: with a smaller horizontal force over the')
ink(p, 698.6, 'same distance, the work done by the person is less when pulling.')

# ---- p16 / Q17(a) (2): additional measurements ----
p = 15
ink(p, 475.5, 'the diameter of the wire (to calculate its cross-sectional area, A = \u03c0d\u00b2 \u00f7 4),')
ink(p, 503.7, 'the original length of the wire (the length that stretches).')

# ---- p16 / Q17(b)(i) (1): sketch the graph ----
# printed axes: vertical x=238.27 (y 617.0-739.15); horizontal y=739.15 (x 238.27-380.4)
page = doc[p]
page.draw_line((238.3, 739.1), (352, 662), color=INK, width=1.5)
note(p, 718.0, '(line through the origin: load \u221d extension)', x=310)

# ---- p17 / Q17(b)(ii) (2): Young modulus from the graph ----
p = 16
ink(p, 110.2, 'the gradient of the straight (initial) line = the spring constant k of the wire,')
ink(p, 138.4, 'since the graph plots applied load against extension (gradient = F \u00f7 \u0394x).')
ink(p, 166.6, 'Young modulus E = gradient \u00d7 original length \u00f7 cross-sectional area,')
ink(p, 194.7, 'because E = FL \u00f7 (A\u0394x) with k = F \u00f7 \u0394x, so E = k \u00d7 L \u00f7 A.')

# ---- p17 / Q17(c) (4): two advantages of the first method ----
ink(p, 458.3, 'the micrometer measures the movement (extension) with a resolution of 0.01 mm,')
ink(p, 486.5, 'much better than a millimetre metre rule, so the percentage uncertainty in')
ink(p, 514.6, 'the extension is much smaller.')
ink(p, 542.8, 'the control wire (with its constant load) acts as a reference: any sag of the')
ink(p, 571.0, 'support or change in temperature affects both wires by the same amount,')
ink(p, 599.1, 'so the spirit level only shows the extension of the wire under test.')

# ---- p18 / Q18(a) (2): laminar and turbulent flow ----
p = 17
page = doc[p]
for y in (180.9, 196.6, 212.4, 228.2, 244.0):          # laminar: parallel continuations
    page.draw_line((116.5, y), (266, y), color=INK, width=1.3)
    arrow(page, (266, y), 0.0, ln=7.0)
def bz(p0, c1, c2, p1):
    page.draw_bezier(p0, c1, c2, p1, color=INK, width=1.3)
# turbulent: lines that cross and curl (eddies)
page.draw_line((384.5, 183.2), (445, 186), color=INK, width=1.3)
bz((445, 186), (470, 192), (485, 215), (495, 232))
bz((495, 232), (505, 240), (516, 235), (516, 222))
arrow(page, (516, 222), -math.pi / 2, ln=6.5)
page.draw_line((384.5, 199.0), (445, 199.0), color=INK, width=1.3)
bz((445, 199), (475, 210), (495, 222), (505, 240))
arrow(page, (505, 240), math.atan2(18, 10), ln=6.5)
page.draw_line((384.5, 214.8), (430, 214.8), color=INK, width=1.3)
bz((430, 214.8), (460, 208), (480, 195), (505, 185))
arrow(page, (505, 185), math.atan2(-10, 25), ln=6.5)
page.draw_line((384.5, 230.5), (450, 230.5), color=INK, width=1.3)
bz((450, 230.5), (478, 232), (496, 226), (500, 212))
bz((500, 212), (502, 204), (494, 200), (488, 205))
page.draw_line((384.5, 246.3), (455, 246.3), color=INK, width=1.3)
bz((455, 246.3), (478, 245), (495, 249), (510, 247))
arrow(page, (510, 247), math.atan2(-2, 15), ln=6.5)

# ---- p18 / Q18(b)(i) (4): derive P = 1/2 rho Q v^2 + rho Q g h ----
ink(p, 451.4, 'in a time t the heart pumps a volume Qt of blood, of mass m = \u03c1Qt')
ink(p, 479.6, '(using density \u03c1 = m \u00f7 V).')
ink(p, 507.8, 'the energy transferred to this blood is its kinetic energy plus the potential')
ink(p, 536.0, 'energy to raise it: E = \u00bdmv\u00b2 + mgh = \u00bd(\u03c1Qt)v\u00b2 + (\u03c1Qt)gh')
ink(p, 564.2, 'power is the energy transferred per second: P = E \u00f7 t')
ink(p, 592.3, 'P = \u00bd\u03c1Qtv\u00b2 \u00f7 t + \u03c1Qtgh \u00f7 t = \u00bd\u03c1Qv\u00b2 + \u03c1Qgh')

# ---- p19 / Q18(b)(ii) (3): power of the heart ----
p = 18
ink(p, 190.2, 'P = \u00bd\u03c1Qv\u00b2 + \u03c1Qgh')
ink(p, 218.4, '= \u00bd \u00d7 1100 kg m\u207b\u00b3 \u00d7 95 \u00d7 10\u207b\u2076 m\u00b3 s\u207b\u00b9 \u00d7 (0.45 m s\u207b\u00b9)\u00b2')
ink(p, 246.5, '+ 1100 kg m\u207b\u00b3 \u00d7 95 \u00d7 10\u207b\u2076 m\u00b3 s\u207b\u00b9 \u00d7 9.81 N kg\u207b\u00b9 \u00d7 0.40 m')
ink(p, 274.7, '= 0.0106 W + 0.410 W = 0.421 W')
ink(p, 302.9, 'P = 0.42 W (to 2 significant figures)')
tail(p, 361.9, '0.42 W', x=442)

# ---- p19 / Q18(b)(iii) (2): why P is greater in practice ----
ink(p, 425.4, 'the equation ignores friction/drag (viscosity) between the blood and the walls')
ink(p, 453.6, 'of the arteries/veins.')
ink(p, 481.7, 'the heart must do work against this viscous drag as well, so it transfers more')
ink(p, 509.9, 'energy each second and P is greater than 0.42 W.')

# ---- p20 / Q19(a)(i) (3): initial acceleration ----
p = 19
ink(p, 425.3, 'resultant force = weight \u2212 upthrust = (470 \u00d7 9.81) \u2212 2500')
ink(p, 453.5, '= 4611 \u2212 2500 = 2111 N (downwards)')
ink(p, 481.7, 'a = F \u00f7 m = 2111 N \u00f7 470 kg = 4.49 m s\u207b\u00b2')
ink(p, 509.9, 'initial acceleration = 4.5 m s\u207b\u00b2 (to 2 significant figures)')
tail(p, 568.9, '4.5 m s\u207b\u00b2', x=442)

# ---- p20 / Q19(a)(ii) (2): constant velocity ----
ink(p, 646.4, 'as the system moves faster, the drag force on it increases with speed,')
ink(p, 674.6, 'so the resultant force decreases until drag + upthrust = weight (zero resultant);')
ink(p, 702.7, 'with no resultant force the system continues downwards at a constant')
ink(p, 730.9, '(terminal) velocity.')

# ---- p21 / Q19(a)(iii) (1): drag force ----
p = 20
ink(p, 110.2, 'at constant velocity the resultant force is zero, so drag = weight \u2212 upthrust')
ink(p, 138.4, '= 4611 \u2212 2500 = 2111 N \u2248 2100 N')
tail(p, 169.2, '2100 N', x=442)

# ---- p21 / Q19(b) (5): diameter of one glass sphere ----
ink(p, 346.6, 'upthrust on one sphere = 2500 N \u00f7 10 spheres = 250 N')
ink(p, 374.8, 'mass of sea water displaced = weight \u00f7 g = 250 N \u00f7 9.81 N kg\u207b\u00b9 = 25.5 kg')
ink(p, 403.0, 'volume of water displaced = m \u00f7 \u03c1 = 25.5 kg \u00f7 1030 kg m\u207b\u00b3 = 0.0248 m\u00b3')
ink(p, 431.2, 'the sphere displaces its own volume of water: V = (4 \u00f7 3) \u00d7 \u03c0 \u00d7 (d \u00f7 2)\u00b3 = \u03c0d\u00b3 \u00f7 6')
ink(p, 459.3, 'd\u00b3 = 6V \u00f7 \u03c0 = 6 \u00d7 0.0248 \u00f7 \u03c0 = 0.0473 m\u00b3')
ink(p, 487.5, 'so d = 0.36 m (to 2 significant figures)')
tail(p, 631.1, '0.36 m', x=442)

# ---- p22 / Q19(c)(i) (2): high strength chain ----
p = 21
ink(p, 148.2, 'strength is the stress needed to break a material \u2014 a high-strength material')
ink(p, 176.4, 'needs a very large stress (force per unit area) before it breaks.')
ink(p, 204.5, 'the chain carries a large tension: the upthrust on the spheres and the weight')
ink(p, 232.7, 'of the system and anchor act through it, so it must not snap.')

# ---- p22 / Q19(c)(ii) (1): additional force ----
ink(p, 312.8, 'the movement of the sea (currents) pushes on the chain, adding a force to it.')

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
print('pages', fitz.open(OUT).page_count)
