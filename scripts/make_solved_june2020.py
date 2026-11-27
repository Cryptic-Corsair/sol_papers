"""
WPH11/01 June 2020 solved paper generator.

The May June 2020 IAL series was cancelled because of Covid. The paper
written for Tuesday 12 May 2020 was sat on 8 October 2020 by the postponed
candidates and published by Pearson as the October 2020 paper, so the QP
used here (P62591A, cover dated Tuesday 12 May 2020, file WPH11_01_que_20201008)
is the June 2020 paper. Answers follow the official mark scheme
(WPH11_01_msc_20210113, Publications Code WPH11_01_2010_MS).

Layer: original vector QP pages + LXGW WenKai ink aligned to the printed
answer grid, same standard as the Oct 2022 / Jan 2023 / Oct 2023 papers.
  * sentences are the mark scheme points, linked with because, so, and
  * one ink colour only, dark blue #142985
  * selective diagram ink where the MS awards it
      Q16(b)   sketch of the loading graph starting from an extension above 0
      Q17(a)(i) parabolic flare path from the launch cross to the sea
Space policy: answers fit the printed rows, unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-june-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2020-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue, the one ink colour

doc = fitz.open(SRC)

# ---------------------------------------------------------------- identity
_all = ''.join(p.get_text() for p in doc)
assert 'P62591' in _all, 'wrong QP, P62591A expected'
assert 'Tuesday 12 May 2020' in _all, 'cover date missing'
assert 'WPH11/01' in _all and 'Unit 1: Mechanics and Materials' in _all
MARKS = {11: 7, 12: 5, 13: 6, 14: 6, 15: 8, 16: 9, 17: 9, 18: 9, 19: 11}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
import re as _re
for _m in _re.finditer(r'Total for Question (\d+) = (\d+) mark', _all):
    _q, _mk = int(_m.group(1)), int(_m.group(2))
    if _q in MARKS:
        assert MARKS[_q] == _mk, f'Q{_q} printed {_mk} vs expected {MARKS[_q]}'

F = fitz.Font(fontfile=MED)
FR = fitz.Font(fontfile=REG)

# ---------------------------------------------------------------- segments
def W(seg, size):
    w = 0.0
    for k, s in seg:
        if k == 't':
            w += F.text_length(s, size)
        elif k in ('sup', 'sub'):
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('\u221a', size) + F.text_length(s, size)
        elif k == 'frac':
            w += max(W(s[0], 8.6), W(s[1], 8.6)) + 7
    return w

def draw_seg(page, x, base, seg, size, color, fname='wkM', ffile=MED):
    for k, s in seg:
        if k == 't':
            page.insert_text((x, base), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, size)
        elif k == 'sup':
            page.insert_text((x, base - 3.6), s, fontsize=8.3, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'sub':
            page.insert_text((x, base + 3.0), s, fontsize=8.3, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'root':
            r = F.text_length('\u221a', size)
            page.insert_text((x, base), '\u221a', fontsize=size, fontname=fname, fontfile=ffile, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x, base), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, size)
        elif k == 'frac':
            num, den = s
            nw, dw = W(num, 8.6), W(den, 8.6)
            bw = max(nw, dw)
            draw_seg(page, x + (bw - nw) / 2, base - 6.6, num, 8.6, color, fname, ffile)
            draw_seg(page, x + (bw - dw) / 2, base + 5.4, den, 8.6, color, fname, ffile)
            page.draw_line((x - 1.5, base - 2.6), (x + bw + 1.5, base - 2.6), color=color, width=1.0)
            x += bw + 7
    return x

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)

# ---------------------------------------------------------------- helpers
CHECKS = []

def ink_line(pno, row_y, segs, size=11.5, x=47):
    page = doc[pno]
    if x + W(segs, size) > 551:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, row_y - 2.2, segs, size, INK)

def note(pno, row_y, text, x=47, size=9.3):
    if x + FR.text_length(text, size) > 551:
        CHECKS.append((pno + 1, round(x + FR.text_length(text, size), 1)))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def mcq_reason(page, y0, lines, x=414, size=9.5, cap=None):
    for i, ln in enumerate(lines):
        if cap is not None and y0 + 1 + i * 12.6 > cap:
            CHECKS.append((page.number + 1, 'MCQ reason past cap'))
        if x + FR.text_length(ln, size) > 551:
            CHECKS.append((page.number + 1, round(x + FR.text_length(ln, size), 1)))
        page.insert_text((x, y0 + 1 + i * 12.6), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def cross(page, cx, cy, a=3.0):
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.25)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.25)

def tail_value(pno, tail_y, segs, x):
    draw_seg(doc[pno], x, tail_y - 2.2, segs, 11.5, INK)

# ------------------------------------------------------- dotted row grid
def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                tx = s['text']
                if len(tx) >= 8 and tx.count('.') / len(tx) > 0.8:
                    (tails if s['bbox'][0] >= 60 else rows).append(s['origin'][1])
    return sorted(rows), sorted(tails)

ROWS, TAILS = {}, {}
for p in range(len(doc)):
    r, t = rows_of(p)
    if r: ROWS[p] = r
    if t: TAILS[p] = t

def Rb(pno, y0, i=0):
    ys = [y for y in ROWS.get(pno, []) if y >= y0 - 1.5]
    return ys[i]

# =====================================================================
# SECTION A - crosses on the printed option boxes + side reasons
# =====================================================================
MCQ = [
    # (page_idx, box_x0, [4 box tops], answer_idx, cap_y, reason lines)
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 2, 293,
     ['C is correct because the',
      'newton is the unit of',
      'force, a vector, while',
      'J, m and W are the units',
      'of energy, distance and',
      'power, all scalars']),
    (1, 60.5, [578.4, 602.4, 626.4, 650.4], 1, 677,
     ['B is correct because the',
      'friction F and the normal',
      'contact R of the box on',
      'the ramp act on the ramp,',
      'while the partner of D',
      'acts on the air and the',
      'partner of W on the planet']),
    (2, 64.9, [314.4, 338.4, 362.5, 386.5], 3, 411,
     ['D is correct because',
      'v = \u221a(2g \u00d7 45 m) =',
      '\u221a(90g), since the drop',
      'in height is 45 m. C is',
      'missing the factor 2, and',
      'A and B subtract two',
      'velocities']),
    (2, 64.9, [506.5, 530.5, 554.5, 578.5], 1, 605,
     ['B is correct because',
      '\u0394v = (+20) \u2212 (+50) =',
      '\u221230 m s\u207b\u00b9. A and C would',
      'mean a faster car and D',
      'would give 20 m s\u207b\u00b9 south']),
    (3, 60.5, [650.4, 674.4, 698.4, 722.5], 3, 749,
     ['D is correct because Q',
      'is drawn from the tip of',
      'P and R runs from the',
      'tail of P to the tip of',
      'Q, so R = P + Q. A and',
      'B give R the wrong',
      'direction and C uses the',
      'wrong diagonal']),
    (4, 64.9, [110.4, 134.4, 170.4, 206.4], 3, 233,
     ['D is correct because',
      'efficiency = useful \u00f7',
      'total input, so',
      'E = 120 \u00f7 0.68. C adds',
      'a spurious factor of 100',
      'and A and B multiply',
      'instead of divide']),
    (4, 64.9, [350.5, 374.5, 398.5, 422.5], 1, 452,
     ['B is correct because',
      's = \u00bdt\u00b2 needs only the',
      'displacement and the time',
      'for a sphere released from',
      'rest, while any velocity',
      'needs two measurements']),
    (4, 64.9, [566.5, 602.5, 638.5, 674.5], 2, 700,
     ['C is correct because',
      'W = \u00bdF\u0394x with F = \u03c3A,',
      'while \u03c3 \u00f7 A is not a',
      'force and D squares \u0394x']),
    (5, 60.5, [230.4, 254.4, 278.4, 302.4], 1, 329,
     ['B is correct because the',
      'areas above and below the',
      'time axis are not equal, so',
      'the ball does not return to',
      'its starting height, and C',
      'and D are wrong because',
      'the graph starts from zero']),
    (5, 60.5, [638.4, 662.4, 686.4, 710.4], 2, 737,
     ['C is correct because its',
      'gradient changes smoothly,',
      'matching the velocity',
      'changes in Q9, while B',
      'and D are straight lines',
      'and A would need the',
      'displacement to jump']),
]
for pno, bx, tops, idx, cap, reason in MCQ:
    page = doc[pno]
    cross(page, bx + 4.4, tops[idx] + 4.4)
    if reason:
        mcq_reason(page, tops[0], reason, cap=cap)

# =====================================================================
# SECTION B - ink sentences from the mark scheme
# =====================================================================

# ---- p7 / Q11(a) (2) show P input about 70 kW ----
p = 6
ink_line(p, Rb(p, 198.6, 0), [t_('energy released by the fuel = 32 \u00d7 10'), sup('6'), t_(' J \u00d7 65 = 2.08 \u00d7 10'), sup('9'), t_(' J')])
ink_line(p, Rb(p, 198.6, 1), [t_('P = energy \u00f7 time = 2.08 \u00d7 10'), sup('9'), t_(' J \u00f7 28 800 s = 72.2 kW')])
note(p, Rb(p, 198.6, 2), 'about 70 kW as required')

# ---- p7 / Q11(b) (3) show P output about 50 kW ----
ink_line(p, Rb(p, 397.2, 0), [t_('\u0394W = F\u0394s = 2.1 \u00d7 10'), sup('3'), t_(' N \u00d7 730 \u00d7 10'), sup('3'), t_(' m = 1.53 \u00d7 10'), sup('9'), t_(' J')])
ink_line(p, Rb(p, 397.2, 1), [t_('P = \u0394W \u00f7 t = 1.53 \u00d7 10'), sup('9'), t_(' J \u00f7 28 800 s = 53.2 kW')])
note(p, Rb(p, 397.2, 2), 'about 50 kW as required')

# ---- p7 / Q11(c) (2) efficiency ----
ink_line(p, Rb(p, 604.2, 0), [t_('efficiency = useful power output \u00f7 total power input')])
ink_line(p, Rb(p, 604.2, 1), [t_('efficiency = 53.2 kW \u00f7 72.2 kW = 0.737')])
ink_line(p, Rb(p, 604.2, 2), [t_('efficiency = 0.74 (74 %)')])
tail_value(p, 716.9, [t_('0.74 (74 %)')], 380)

# ---- p8 / Q12(a) (3) are R and W a Newton third law pair ----
p = 7
ink_line(p, Rb(p, 451.3, 0), [t_('W is the weight of the rider (and unicycle) and R is the push')])
ink_line(p, Rb(p, 451.3, 1), [t_('(reaction force) from the ground on the unicycle')])
ink_line(p, Rb(p, 451.3, 2), [t_('they are different types of force and both act on the same')])
ink_line(p, Rb(p, 451.3, 3), [t_('object, so they are not a Newton\u2019s third law pair')])
ink_line(p, Rb(p, 451.3, 4), [t_('the third-law partner of R is the push of the unicycle on')])
ink_line(p, Rb(p, 451.3, 5), [t_('the ground (and of W is the pull of the Earth on the rider)')])

# ---- p8 / Q12(b) (2) explain the motion ----
ink_line(p, Rb(p, 672.3, 0), [t_('vertically, R balances W, so the resultant vertical force is')])
ink_line(p, Rb(p, 672.3, 1), [t_('zero, giving zero vertical acceleration (constant height)')])
ink_line(p, Rb(p, 672.3, 2), [t_('horizontally, forward friction balances backward drag, so')])
ink_line(p, Rb(p, 672.3, 3), [t_('the resultant horizontal force is zero and the speed is constant')])

# ---- p10 / Q13(a) (3) identify X, Y, Z ----
p = 9
ink_line(p, 603.7, [t_('the tension (pull) of the wire on the flagpole')], x=55)
ink_line(p, 631.9, [t_('the push (reaction) of the hinge on the flagpole')], x=55)
ink_line(p, 660.1, [t_('the weight of the flagpole (force of gravity on it)')], x=55)

# ---- p11 / Q13(b) (3) will the wire break ----
p = 10
ink_line(p, Rb(p, 246.7, 0), [t_('the wire pulls at 20\u00b0 to the pole, so its perpendicular')])
ink_line(p, Rb(p, 246.7, 1), [t_('component is T sin 20\u00b0, acting 0.8 m from O')])
ink_line(p, Rb(p, 246.7, 2), [t_('the pole is uniform, so its weight acts at 0.6 m from O')])
ink_line(p, Rb(p, 246.7, 3), [t_('moment of the weight = 15 kg \u00d7 9.81 N kg'), sup('\u22121'), t_(' \u00d7 0.6 m = 88.3 N m')])
ink_line(p, Rb(p, 246.7, 4), [t_('principle of moments about O gives  T sin 20\u00b0 \u00d7 0.8 = 88.3')])
ink_line(p, Rb(p, 246.7, 5), [t_('T = 88.3 \u00f7 (0.8 \u00d7 sin 20\u00b0) = 322.7 N')])
ink_line(p, Rb(p, 246.7, 6), [t_('322.7 N < 350 N, so the wire will not break')])
note(p, Rb(p, 246.7, 7), 'the greatest moment the wire could give is 95.8 N m, above 88.3 N m')

# ---- p12 / Q14 (6, starred) shape of the acceleration-time graph ----
p = 11
lines14 = [
    [t_('at the start the only force on the skydiver is her weight, so')],
    [t_('the initial acceleration is a maximum (a = g)')],
    [t_('as her velocity increases, the air resistance (drag) increases')],
    [t_('the resultant force (weight \u2212 drag) decreases, so the')],
    [t_('acceleration falls towards zero')],
    [t_('eventually the drag equals the weight, the resultant force is')],
    [t_('zero and she falls at the first (higher) terminal velocity')],
    [t_('at t'), sub('1'), t_(' she opens the parachute, and the air resistance suddenly')],
    [t_('increases to become greater than her weight')],
    [t_('the resultant force is now upwards, so she decelerates (the')],
    [t_('acceleration on the graph is negative)')],
    [t_('as her speed falls, the drag falls until it again equals the')],
    [t_('weight, giving the second, lower terminal velocity before t'), sub('2')],
]
for i, segs in enumerate(lines14):
    ink_line(p, Rb(p, 328.1, i), segs)

# ---- p14 / Q15(a)(i) (2) why the top band sits below the surface ----
p = 13
ink_line(p, Rb(p, 435.7, 0), [t_('just below the surface the sphere is still accelerating,')])
ink_line(p, Rb(p, 435.7, 1), [t_('because the drag on it is still smaller than its weight')])
ink_line(p, Rb(p, 435.7, 2), [t_('the sphere needs some distance through the oil to reach')])
ink_line(p, Rb(p, 435.7, 3), [t_('terminal velocity, so timing must start below the surface')])

# ---- p14 / Q15(a)(ii) (2) benefit of the third band ----
ink_line(p, Rb(p, 624.3, 0), [t_('the extra band lets the student time the fall over more than')])
ink_line(p, Rb(p, 624.3, 1), [t_('one distance')])
ink_line(p, Rb(p, 624.3, 2), [t_('the times (or speeds) over the two distances can then be')])
ink_line(p, Rb(p, 624.3, 3), [t_('compared, to check that terminal velocity has been reached')])

# ---- p15 / Q15(b) (1 each) the three quantities ----
p = 14
ink_line(p, 287.7, [t_('the weight of the solid sphere')])
ink_line(p, 353.9, [t_('the weight of the oil displaced by the sphere (the upthrust)')])
ink_line(p, 420.0, [t_('the viscous drag force of the oil on the sphere')])

# ---- p15 / Q15(b)(iv) (1) why the viscosity came out low ----
ink_line(p, 562.2, [t_('the temperature of the oil was higher than 24 \u00b0C, so its')])
ink_line(p, 590.3, [t_('viscosity was lower than the accepted value')])

# ---- p16 / Q16(a)(i) (1) significance of K ----
p = 15
ink_line(p, Rb(p, 642.0, 0), [t_('K is the limit of proportionality')])
ink_line(p, Rb(p, 642.0, 1), [t_('beyond K the force is no longer proportional to the extension')])

# ---- p17 / Q16(a)(ii) (2) significance of L ----
p = 16
ink_line(p, Rb(p, 112.9, 0), [t_('L is the elastic limit')])
ink_line(p, Rb(p, 112.9, 1), [t_('beyond L the spring behaves plastically and will no longer')])
ink_line(p, Rb(p, 112.9, 2), [t_('return to its original length when the deforming force is')])
ink_line(p, Rb(p, 112.9, 3), [t_('removed (below L the spring returns to its original length)')])

# ---- p17 / Q16(a)(iii) (1) why the unloading gradient differs ----
ink_line(p, Rb(p, 287.5, 0), [t_('the spring has deformed plastically, so its spring constant')])
ink_line(p, Rb(p, 287.5, 1), [t_('(stiffness) is now smaller, giving the smaller gradient')])

# ---- p17 / Q16(b) (1) sketch without subtracting the original length ----
pg = doc[16]
pg.draw_line((274.0, 563.0), (377.0, 487.0), color=INK, width=1.4)

# ---- p18 / Q16(c) (4) two springs in series ----
p = 17
ink_line(p, Rb(p, 320.6, 0), [t_('with the springs in series the same load (force) acts through')])
ink_line(p, Rb(p, 320.6, 1), [t_('both springs')])
ink_line(p, Rb(p, 320.6, 2), [t_('the springs are identical, so each stretches by the same')])
ink_line(p, Rb(p, 320.6, 3), [t_('extension \u0394x, and the total extension of the pair is 2\u0394x')])
ink_line(p, Rb(p, 320.6, 4), [t_('from F = k\u0394x, the same force now gives double the extension,')])
ink_line(p, Rb(p, 320.6, 5), [t_('so the combined spring constant is half of one spring (k \u00f7 2)')])

# ---- p20 / Q17(a)(i) (1) parabolic path from the launch cross ----
p = 19
pg = doc[p]
x0, y0 = 225.9, 252.6          # just above the printed launch cross
k = 0.0027778                  # apex about 30 pt above the launch point
land = 234.3                   # reaches the sea top edge (y = 270.2)
pts = []
for i in range(37):
    d = land * i / 36
    pts.append((x0 + d, y0 - 0.5774 * d + k * d * d))
pg.draw_polyline(pts, color=INK, width=1.4)

# ---- p20 / Q17(a)(ii) (3) show u about 60 m/s ----
ink_line(p, Rb(p, 395.3, 0), [t_('at the maximum height the vertical velocity is zero, so for')])
ink_line(p, Rb(p, 395.3, 1), [t_('the vertical motion,  0'), sup('2'), t_(' = (u sin 30\u00b0)'), sup('2'), t_(' + 2 \u00d7 (\u22129.81) \u00d7 42')])
ink_line(p, Rb(p, 395.3, 2), [t_('(u sin 30\u00b0)'), sup('2'), t_(' = 2 \u00d7 9.81 \u00d7 42 = 824 m'), sup('2'), t_(' s'), sup('\u22122')])
ink_line(p, Rb(p, 395.3, 3), [t_('u sin 30\u00b0 = 28.7 m s'), sup('\u22121'), t_(' (the initial vertical component)')])
ink_line(p, Rb(p, 395.3, 4), [t_('u = 28.7 \u00f7 sin 30\u00b0 = 57.4 m s'), sup('\u22121')])
note(p, Rb(p, 395.3, 5), 'about 60 m s\u207b\u00b9 as required')

# ---- p21 / Q17(a)(iii) (4) is the range enough ----
p = 20
ink_line(p, Rb(p, 178.8, 0), [t_('horizontal component of the launch velocity, u cos 30\u00b0 =')])
ink_line(p, Rb(p, 178.8, 1), [t_('57.4 \u00d7 cos 30\u00b0 = 49.7 m s'), sup('\u22121')])
ink_line(p, Rb(p, 178.8, 2), [t_('time of flight from  0 = (u sin 30\u00b0) t \u2212 \u00bd g t'), sup('2'), t_(', so')])
ink_line(p, Rb(p, 178.8, 3), [t_('t = 2 \u00d7 28.7 \u00f7 9.81 = 5.85 s')])
ink_line(p, Rb(p, 178.8, 4), [t_('horizontal distance, s = velocity \u00d7 time = 49.7 \u00d7 5.85')])
ink_line(p, Rb(p, 178.8, 5), [t_('s = 291 m')])
ink_line(p, Rb(p, 178.8, 6), [t_('the rescue boat is 8.2 km away, far greater than 291 m, so')])
ink_line(p, Rb(p, 178.8, 7), [t_('the flare does not travel far enough to be seen from')])
ink_line(p, Rb(p, 178.8, 8), [t_('the rescue boat')])

# ---- p21 / Q17(b) (1) one assumption ----
ink_line(p, Rb(p, 526.7, 0), [t_('air resistance (drag) on the flare is ignored, so the')])
ink_line(p, Rb(p, 526.7, 1), [t_('horizontal component of the velocity stays constant')])

# ---- p22 / Q18(a) (3) velocity of the disc ----
p = 21
ink_line(p, Rb(p, 372.8, 0), [t_('momentum is conserved (frictional forces are negligible), so')])
ink_line(p, Rb(p, 372.8, 1), [t_('0.17 \u00d7 1.6 = 0.17 \u00d7 0.3 + 0.035 \u00d7 v')])
ink_line(p, Rb(p, 372.8, 2), [t_('0.272 = 0.051 + 0.035 v')])
ink_line(p, Rb(p, 372.8, 3), [t_('v = (0.272 \u2212 0.051) \u00f7 0.035 = 6.31 m s'), sup('\u22121')])
note(p, Rb(p, 372.8, 4), 'use of p = mv for each body earns the first mark')
tail_value(p, 513.7, [t_('6.3 m s'), sup('\u22121')], 407)

# ---- p23 / Q18(b) (6) frictional force on the ramp ----
p = 22
ink_line(p, Rb(p, 164.8, 0), [t_('kinetic energy at the bottom of the ramp,')])
ink_line(p, Rb(p, 164.8, 1), [t_('E'), sub('k'), t_(' = \u00bd m v'), sup('2'), t_(' = \u00bd \u00d7 0.035 kg \u00d7 (5.0 m s'), sup('\u22121'), t_(')'), sup('2'), t_(' = 0.4375 J')])
ink_line(p, Rb(p, 164.8, 2), [t_('vertical height gained, h = 6.5 cm \u00d7 sin 30\u00b0 = 3.25 cm')])
ink_line(p, Rb(p, 164.8, 3), [t_('gain in gravitational potential energy,')])
ink_line(p, Rb(p, 164.8, 4), [t_('\u0394E'), sub('grav'), t_(' = m g h = 0.035 \u00d7 9.81 \u00d7 0.0325 = 1.12 \u00d7 10'), sup('\u22122'), t_(' J')])
ink_line(p, Rb(p, 164.8, 5), [t_('energy conservation,  E'), sub('k'), t_(' = \u0394E'), sub('grav'), t_(' + work done against friction')])
ink_line(p, Rb(p, 164.8, 6), [t_('work done against friction = 0.4375 \u2212 0.0112 = 0.4263 J')])
ink_line(p, Rb(p, 164.8, 7), [t_('work done = F \u00d7 d along the ramp, so F = 0.4263 \u00f7 0.065')])
ink_line(p, Rb(p, 164.8, 8), [t_('F = 6.56 N')])
note(p, Rb(p, 164.8, 9), 'the same value follows from \u03a3F = ma along the ramp')
tail_value(p, 502.9, [t_('6.6 N')], 411)

# ---- p24 / Q19(a)(i) (1) one further factor ----
p = 23
ink_line(p, Rb(p, 365.3, 0), [t_('the distance between the pylons (the length of cable between')])
ink_line(p, Rb(p, 365.3, 1), [t_('them), or the mass (weight) of the cable per metre')])

# ---- p24 / Q19(a)(ii) (3) why tension falls as sag grows ----
ink_line(p, Rb(p, 484.0, 0), [t_('the cable is in equilibrium, so the vertical components of the')])
ink_line(p, Rb(p, 484.0, 1), [t_('tension at the two supports together carry its weight,')])
ink_line(p, Rb(p, 484.0, 2), [t_('Mg = 2 T sin \u03b8')])
ink_line(p, Rb(p, 484.0, 3), [t_('the weight Mg is fixed, so T sin \u03b8 is fixed')])
ink_line(p, Rb(p, 484.0, 4), [t_('a larger sag means the cable hangs at a larger angle \u03b8')])
ink_line(p, Rb(p, 484.0, 5), [t_('to the horizontal, so sin \u03b8 is larger')])
ink_line(p, Rb(p, 484.0, 6), [t_('and T = Mg \u00f7 (2 sin \u03b8) is smaller')])

# ---- p25 / Q19(b)(i) (2) show Young modulus about 2 x 10^11 ----
p = 24
ink_line(p, Rb(p, 507.0, 0), [t_('the Young modulus is the gradient of the linear part of the')])
ink_line(p, Rb(p, 507.0, 1), [t_('graph, read in the region up to about 300 MPa')])
ink_line(p, Rb(p, 507.0, 2), [t_('about 200 MPa is reached at a strain of about 0.0013')])
ink_line(p, Rb(p, 507.0, 3), [t_('E = 200 \u00d7 10'), sup('6'), t_(' \u00f7 0.0013 = 1.5 \u00d7 10'), sup('11'), t_(' Pa, about 2 \u00d7 10'), sup('11'), t_(' Pa')])

# ---- p26 / Q19(b)(ii) (2) show stress about 70 MPa ----
p = 25
ink_line(p, Rb(p, 170.4, 0), [t_('tension carried by the strand, F = 0.62 N m'), sup('\u22121'), t_(' \u00d7 270 m = 167.4 N')])
ink_line(p, Rb(p, 170.4, 1), [t_('stress = F \u00f7 A = 167.4 N \u00f7 2.3 \u00d7 10'), sup('\u22126'), t_(' m'), sup('2')])
ink_line(p, Rb(p, 170.4, 2), [t_('stress = 7.28 \u00d7 10'), sup('7'), t_(' Pa = 72.8 MPa')])
ink_line(p, Rb(p, 170.4, 3), [t_('about 70 MPa as required')])

# ---- p26 / Q19(b)(iii) (3) steel core and aluminium strands ----
ink_line(p, Rb(p, 375.9, 0), [t_('aluminium strand, strain = extension \u00f7 length = 0.95 \u00f7 270')])
ink_line(p, Rb(p, 375.9, 1), [t_('strain = 3.5 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 375.9, 2), [t_('steel strand at the same stress of 70 MPa, the graph gives a')])
ink_line(p, Rb(p, 375.9, 3), [t_('strain of about 0.0005, so the extension is only')])
ink_line(p, Rb(p, 375.9, 4), [t_('0.0005 \u00d7 270 m = 0.14 m')])
ink_line(p, Rb(p, 375.9, 5), [t_('the extension (and the strain) of the aluminium is about seven')])
ink_line(p, Rb(p, 375.9, 6), [t_('times larger than that of the steel')])
ink_line(p, Rb(p, 375.9, 7), [t_('so the steel core limits the total extension (the sag) while')])
ink_line(p, Rb(p, 375.9, 8), [t_('the aluminium strands provide the conducting path')])

# ---------------------------------------------------------------- save
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
