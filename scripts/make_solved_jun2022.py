"""
WPH11/01 June 2022 - solved paper generator.
Layer: original vector QP pages (P70968A, clean Pearson print, reseller stamps
covered by clean_qp_jun22.py) + LXGW WenKai 'ink' aligned to the printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Jun 2022),
    with the scheme's points linked using because / so / and
  * no invented explanations; light-blue lines quote the MS allow / accept /
    ecf notes
  * selective diagram ink where the MS awards it:
      Q11(b)   completed free-body diagram of the magnetic base (F down, R up),
      Q13(a)   horizontal reaction arrow from the door (MS 13(a) label),
      Q16(a)   scaled vector triangle (1 cm : 10 N) constructed in the answer space
Space policy: answers fit the printed rows; unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-june-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2022-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue - student working
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue - alternatives / notes

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)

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

# ---------- ink helpers ----------
CHECKS = []

def ink_line(pno, row_y, segs, size=11.5, x=47):
    page = doc[pno]
    if x + W(segs, size) > 551:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, row_y - 2.2, segs, size, INK)

def light_line(pno, row_y, text, x=47, size=9.5):
    if x + F.text_length(text, size) > 551:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1)))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=LIGHT)

def mcq_reason(page, y0, lines, x=414, size=9.5):
    for i, ln in enumerate(lines):
        if x + F.text_length(ln, size) > 551:
            CHECKS.append((page.number + 1, round(x + F.text_length(ln, size), 1)))
        page.insert_text((x, y0 + 1 + i * 12.6), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def cross(page, bx, by):
    c = (bx + 3.4, by + 3.4); a = 3.05
    page.draw_line((c[0] - a, c[1] - a), (c[0] + a, c[1] + a), color=INK, width=1.25)
    page.draw_line((c[0] - a, c[1] + a), (c[0] + a, c[1] - a), color=INK, width=1.25)

def tail_value(pno, tail_y0, segs):
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip() == '=' and tail_y0 - 16 < s['origin'][1] < tail_y0 + 3:
                    x = s['bbox'][2] + 5
                    break
    if x is None:
        x = 442
    draw_seg(page, x, tail_y0 - 1.5, segs, 11.5, INK)

def arrow(page, x0, y0, x1, y1, color=INK, width=1.4, head=6.5):
    page.draw_line((x0, y0), (x1, y1), color=color, width=width)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    h = head * 0.42
    page.draw_polyline([(bx + px * h, by + py * h), (x1, y1), (bx - px * h, by - py * h)],
                       color=color, fill=color, width=0.5, closePath=True)

def dash(page, x0, y0, x1, y1, color=LIGHT, width=0.8):
    page.draw_line((x0, y0), (x1, y1), color=color, width=width, dashes='[3 3] 0')

def note(page, x, y, text, color=LIGHT, size=9.5):
    if x + F.text_length(text, size) > 551:
        CHECKS.append((page.number + 1, round(x + F.text_length(text, size), 1)))
    page.insert_text((x, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=color)

# ---------- dynamic row extraction ----------
def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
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

def T_(pno, i):
    return TAILS[pno][i]

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))
HALF = fr([t_('1')], [t_('2')])
MS1 = ('t', ' m s\u22121')

# =====================================================================
# SECTION A - crosses + side reasons (MS: "X is incorrect because ...")
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [218.5, 266.5, 314.5, 362.5], 2,
     ['t = E \u00f7 P with the kJ',
      'changed to J, so 150 \u00d7 1000',
      '\u00f7 750, which is C']),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 1,
     ['the upthrust is constant and',
      'the viscous drag increases',
      'with speed, so B']),
    (2, 65.1, [86.5, 110.5, 134.5, 158.5], 3,
     ['work is the scalar, so D,',
      'because force, momentum',
      'and velocity are vectors']),
    (2, 65.1, [458.5, 482.5, 506.5, 530.5], 2,
     ['E is stress \u00f7 strain, the',
      'gradient of the linear region,',
      'so C, because the areas give',
      'work done per unit volume']),
    (3, 60.6, [170.5, 194.5, 218.5, 242.5], 1,
     ['g = 2d \u00f7 t\u00b2, so a measured',
      'distance above the real one',
      'makes g too big, while air',
      'resistance would reduce a']),
    (3, 60.6, [650.5, 674.5, 698.5, 722.5], 1,
     ['with a constant resultant',
      'force the acceleration',
      'increases as the mass',
      'decreases, which is B']),
    (4, 65.1, [326.5, 350.5, 374.5, 398.5], 3,
     ['in series each spring takes F',
      'so P stores E + E = 2E, and',
      'in parallel each takes F/2, so',
      'Q stores E/4 + E/4 = E/2, D']),
    (4, 65.1, [674.5, 698.5, 722.5, 746.5], 3,
     ['displacement is the sum of',
      'the areas, taking the area',
      'below the t axis as negative,',
      'which gives D']),
    (5, 60.6, [278.5, 314.5, 350.5, 386.5], 3,
     ['the force moves along the',
      'slope, a distance s = \u0394h \u00f7',
      'sin \u03b8, so W = F\u0394h \u00f7 sin \u03b8, D']),
    (5, 60.6, [518.5, 566.5, 614.5, 662.5], 1,
     ['the spring constant is',
      '\u0394F \u00f7 \u0394x = (70 \u2212 50) \u00f7',
      '(12.0 \u2212 7.1) N cm\u207b\u00b9, so B']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 8-17)
# =====================================================================

# ---- p8 / Q11(a) (2): why not a Newton's 3rd law pair ----
# MS: the forces act on the same object; they are different types of force
p = 7
ink_line(p, Rb(p, 499, 0), [t_('the forces act on the same object (the disc)')])
ink_line(p, Rb(p, 499, 1), [t_('they are different types of force, one magnetic and one gravitational')])

# ---- p9 / Q11(b) (2): complete the free-body diagram of the base ----
# MS: downward arrow labelled magnetic force (from disc); upward arrow
# labelled (normal) reaction with length approximately F + W
p = 8
pg = doc[p]
arrow(pg, 285, 230, 285, 250, INK, 1.4)      # F down, short (pull of the disc)
arrow(pg, 310, 230, 310, 160, INK, 1.4)      # R up, length ~= F + W
note(pg, 128, 243, 'F, the magnetic force from the disc', color=INK)
note(pg, 320, 190, 'R, the normal reaction from the table', color=INK)
note(pg, 120, 305, 'R = W + F, so R is drawn longer than W, and F is the disc\u2019s downward pull on the base.')

# ---- p10 / Q12 (5): steel cable ----
# MS 12(a): the stress beyond which the cable does not return to its original
# length when the stress is removed
p = 9
ink_line(p, Rb(p, 150, 0), [t_('the elastic limit is the stress beyond which the cable does not return to')])
ink_line(p, Rb(p, 150, 1), [t_('its original length when the stress is removed')])
# MS 12(b)(i): eps = dx/x = 0.126/6.00 = 0.021
ink_line(p, Rb(p, 324, 0), [t_('strain is extension per unit original length,  \u03b5 = \u0394x \u00f7 x = 0.126 \u00f7 6.00')])
ink_line(p, Rb(p, 324, 1), [t_('\u03b5 = 0.021')])
tail_value(p, T_(p, 0), [t_('0.021')])
# MS 12(b)(ii): sigma = F/A = 1.34e6 / 9.6e-3 = 1.40 x 10^9 Pa
ink_line(p, Rb(p, 479, 0), [t_('stress is force per unit cross-sectional area,  \u03c3 = F \u00f7 A = 13.4 \u00d7 10'), sup('6'), t_(' \u00f7 9.60 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 479, 1), [t_('\u03c3 = 1.40 \u00d7 10'), sup('9'), t_(' Pa')])
tail_value(p, T_(p, 1), [t_('1.4 \u00d7 10'), sup('9'), t_(' Pa')])

# ---- p12 / Q13(a) (2): missing force on the coat hook ----
# MS: horizontal arrow to the left labelled reaction (force from the wall on
# the hook), drawn below the screw and not lower than the last contact point
p = 11
pg = doc[p]
arrow(pg, 250, 372, 206, 372, INK, 1.4)      # horizontal, to the left, below the screw,
note(pg, 96, 386, 'reaction (force from the', color=INK)   # above the lowest contact with the door
note(pg, 96, 398, 'wall on the hook)', color=INK)

# ---- p13 / Q13(b) (4): moments - deduce max coats ----
# MS: moment = Fx, principle of moments, W = mg,
# 150 x 0.009 = W x 0.025, W = 54.0 N, m = 5.50 kg, 5.50/2.6 = 2.12 so no
p = 12
ink_line(p, Rb(p, 398, 0), [t_('moment = F x, so taking moments about the pivot P, the weight of the coats')])
ink_line(p, Rb(p, 398, 1), [t_('turns the hook out and the horizontal force from the screw holds it')])
ink_line(p, Rb(p, 398, 2), [t_('largest screw moment = 150 N \u00d7 0.009 m = 1.35 N m')])
ink_line(p, Rb(p, 398, 3), [t_('at the limit the moments balance, so W \u00d7 0.025 = 1.35 N m')])
ink_line(p, Rb(p, 398, 4), [t_('W = 1.35 \u00f7 0.025 = 54.0 N, and W = m g gives m = 54.0 \u00f7 9.81 = 5.50 kg')])
ink_line(p, Rb(p, 398, 5), [t_('5.50 kg \u00f7 2.6 kg = 2.12, so two coats maximum')])
ink_line(p, Rb(p, 398, 6), [t_('three coats would exceed it, so no')])

# ---- p14 / Q14(a) (3): efficiency of regenerative braking ----
# MS: Ek = 1/2 mv^2 = 1.32 x 10^5 J, efficiency = useful/total = 0.56
p = 13
ink_line(p, Rb(p, 222, 0), [t_('kinetic energy before braking,  E'), sub('k'), t_(' = '), HALF, t_(' m v'), sup('2'), t_(' = '), HALF, t_(' \u00d7 1560 \u00d7 (13.0)'), sup('2')])
ink_line(p, Rb(p, 222, 1), [t_('E'), sub('k'), t_(' = 1.32 \u00d7 10'), sup('5'), t_(' J, which is the total energy input to the braking system')])
ink_line(p, Rb(p, 222, 2), [t_('efficiency = useful energy output \u00f7 total energy input')])
ink_line(p, Rb(p, 222, 3), [t_('efficiency = 73.9 \u00d7 10'), sup('3'), t_(' \u00f7 1.32 \u00d7 10'), sup('5'), t_(' = 0.56')])
tail_value(p, T_(p, 0), [t_('0.56  (56%)')])

# ---- p15 / Q14(b)(i) (1) + (b)(ii) (4) ----
# MS 14(b)(i): as the velocity increases the drag forces increase
# MS 14(b)(ii): more work against air resistance, more energy dissipated,
# smaller proportion available to charge battery, hence lower efficiency
p = 14
ink_line(p, Rb(p, 130, 0), [t_('as the velocity increases the drag forces increase')])
ink_line(p, Rb(p, 505, 0), [t_('at higher speeds more work is done against air resistance')])
ink_line(p, Rb(p, 505, 1), [t_('so more energy is dissipated')])
ink_line(p, Rb(p, 505, 2), [t_('so a smaller proportion of the kinetic energy is available to charge')])
ink_line(p, Rb(p, 505, 3), [t_('the battery')])
ink_line(p, Rb(p, 505, 4), [t_('hence the efficiency of the system is lower, which is the fall shown by')])
ink_line(p, Rb(p, 505, 5), [t_('the graph as the initial velocity increases')])

# ---- p17 / Q15* (6): Galilean thermometer ----
# MS indicative content: upthrust = weight of liquid displaced; floats while
# upthrust equals/exceeds weight; weight of bulb constant; as temperature
# rises the weight of displaced liquid (upthrust) decreases; until weight
# exceeds upthrust; resultant force and bulb sinks
p = 16
lines15 = [
    [t_('the upthrust on a bulb is equal to the weight of liquid displaced')],
    [t_('when the upthrust equals or exceeds the weight of the bulb and disc,')],
    [t_('the bulb floats')],
    [t_('the weight of a bulb and its disc is constant')],
    [t_('as the temperature increases the density of the liquid decreases, so')],
    [t_('the weight of displaced liquid decreases, and so does the upthrust')],
    [t_('this continues until the weight of the bulb and disc exceeds the upthrust')],
    [t_('there is then a resultant downward force and the bulb will sink')],
    [t_('so each bulb floats only up to the temperature shown on its disc')],
]
for i, segs in enumerate(lines15):
    ink_line(p, Rb(p, 112, i), segs)

# ---- p18 / Q16(a) (4): scaled vector triangle ----
# MS: arrowed lines for 70 N and 24 N, labelled/scaled, tension closing the
# triangle, answer 55 +/- 2 N (trig-only value scores the final mark only)
p = 17
pg = doc[p]
A = (115.0, 760.0)
B = (A[0] + 135.3, A[1] - 145.1)     # 70 N at 43 deg to the vertical (7.0 cm)
C = (B[0], B[1] + 68.0)              # 24 N straight down (2.4 cm)
arrow(pg, A[0], A[1], B[0], B[1], INK, 1.4)
arrow(pg, B[0], B[1], C[0], C[1], INK, 1.4)
arrow(pg, C[0], C[1], A[0], A[1], INK, 1.4)   # T closes the triangle
dash(pg, A[0], A[1], A[0], 700, INK, 0.8)
note(pg, 205, 690, '70 N', color=INK)
note(pg, 258, 652, '24 N', color=INK)
note(pg, 150, 733, 'T', color=INK)
note(pg, 125, 735, '43\u00b0', color=INK)
note(pg, 100, 540, 'scale, 1 cm to 10 N', color=INK)
note(pg, 100, 556, 'accepted answer 55 \u00b1 2 N, and a trig-only value of 54.9 N scores the final mark only.')
tail_value(p, T_(p, 0), [t_('55 N')])

# ---- p19 / Q16(b) (5): finding T from a photograph ----
# MS: measure the angle of the string to the vertical with a protractor;
# weight of holder and masses from W = mg; vertical component of T equals W;
# vertical component is T cos theta, so T can be calculated
p = 18
ink_line(p, Rb(p, 477, 0), [t_('measure the angle \u03b8 that the string makes with the vertical,')])
ink_line(p, Rb(p, 477, 1), [t_('using a protractor')])
ink_line(p, Rb(p, 477, 2), [t_('calculate the weight of the mass holder and masses using W = m g')])
ink_line(p, Rb(p, 477, 3), [t_('the vertical component of the tension T is equal to W')])
ink_line(p, Rb(p, 477, 4), [t_('the vertical component is T cos \u03b8, so T can be calculated,')])
ink_line(p, Rb(p, 477, 5), [t_('T = W \u00f7 cos \u03b8 = m g \u00f7 cos \u03b8')])

# ---- p20 / Q17(a)(i) (3) + (a)(ii) (1) + (a)(iii) (3) ----
# MS 17(a)(i): p = mv, conservation of momentum, m = 151 kg
p = 19
ink_line(p, Rb(p, 311, 0), [t_('no external horizontal force acts, so momentum is conserved')])
ink_line(p, Rb(p, 311, 1), [t_('p = m v gives  250 \u00d7 2.10 + 0 = 250 \u00d7 1.15 + m'), sub('Q'), t_(' \u00d7 1.57')])
ink_line(p, Rb(p, 311, 2), [t_('525 = 287.5 + 1.57 m'), sub('Q')])
ink_line(p, Rb(p, 311, 3), [t_('m'), sub('Q'), t_(' = (525 \u2212 287.5) \u00f7 1.57 = 237.5 \u00f7 1.57')])
ink_line(p, Rb(p, 311, 4), [t_('m'), sub('Q'), t_(' = 151.3 kg \u2248 151 kg \u2248 150 kg, as stated')])
# MS 17(a)(ii): no external horizontal forces acted on either car
ink_line(p, Rb(p, 519, 0), [t_('no external horizontal forces acted on either car during the collision')])
# MS 17(a)(iii): a = dv/dt = 1.16, SigmaF = ma = 1.76 x 10^2 N (ecf)
ink_line(p, Rb(p, 638, 0), [t_('Q speeds up from rest to 1.57'), MS1, t_(' in 1.35 s, so a = \u0394v \u00f7 \u0394t = 1.57 \u00f7 1.35')])
ink_line(p, Rb(p, 638, 1), [t_('a = 1.16 m s'), sup('\u22122')])
ink_line(p, Rb(p, 638, 2), [t_('\u03a3F = m a = 151.3 \u00d7 1.16, with m from (a)(i)')])
ink_line(p, Rb(p, 638, 3), [t_('\u03a3F = 176 N = 1.76 \u00d7 10'), sup('2'), t_(' N')])
light_line(p, Rb(p, 638, 4), 'ecf with m = 150 kg, \u03a3F = 1.74 \u00d7 10\u00b2 N')
tail_value(p, T_(p, 0), [t_('1.76 \u00d7 10'), sup('2'), t_(' N')])

# ---- p21 / Q17(b) (3): why P decelerates (Newton's laws) ----
# MS: P exerts a force on Q so Q exerts a force on P; N3 equal and opposite;
# resultant on P opposite to motion so by N2 P decelerates
p = 20
ink_line(p, Rb(p, 126, 0), [t_('P exerts a force on Q, so Q exerts a force on P')])
ink_line(p, Rb(p, 126, 1), [t_('due to Newton\u2019s third law these forces are equal and opposite in direction')])
ink_line(p, Rb(p, 126, 2), [t_('so there is a resultant force on P opposite to its direction of motion')])
ink_line(p, Rb(p, 126, 3), [t_('so according to Newton\u2019s second law P decelerates')])

# ---- p22 / Q18(a) (2): vertical component ----
# MS: use of trigonometry, vertical component = 34 m s-1
p = 21
ink_line(p, Rb(p, 272, 0), [t_('resolving with trigonometry,  u'), sub('y'), t_(' = u sin \u03b8 = 52 \u00d7 sin 41\u00b0')])
ink_line(p, Rb(p, 272, 1), [t_('u'), sub('y'), t_(' = 34.1'), MS1, t_(' \u2248 34'), MS1])
light_line(p, Rb(p, 272, 2), 'the mark scheme accepts 34 m s\u207b\u00b9')

# ---- p23 / Q18(b) (3): time to reach the ground ----
# MS: s = ut + 1/2 at^2 with s = 11 m, a = -9.81; quadratic formula; t = 6.62 s
p = 22
ink_line(p, Rb(p, 273, 0), [t_('upwards positive, with s = 11 m, u = 34.1'), MS1, t_(' from (a) and a = \u22129.81 m s'), sup('\u22122'), t_(',')])
ink_line(p, Rb(p, 273, 1), [t_('s = u t + '), HALF, t_(' a t'), sup('2'), t_(' gives  11 = 34.1 t \u2212 4.905 t'), sup('2')])
ink_line(p, Rb(p, 273, 2), [t_('4.905 t'), sup('2'), t_(' \u2212 34.1 t + 11 = 0')])
ink_line(p, Rb(p, 273, 3), [t_('the quadratic formula gives  t = (34.1 \u00b1 '), rt('34.1 \u00d7 34.1 \u2212 4 \u00d7 11 \u00d7 4.905'), t_(') \u00f7 9.81')])
ink_line(p, Rb(p, 273, 4), [t_('t = (34.1 \u00b1 30.8) \u00f7 9.81')])
ink_line(p, Rb(p, 273, 5), [t_('t = 6.62 s, the 0.34 s root being the ball passing 11 m on the way up')])
ink_line(p, Rb(p, 273, 6), [t_('t = 6.6 s \u2248 7 s, as stated')])

# ---- p22 / Q18(c) (3): does it land within 5.0 m of the hole? ----
# MS: resolve horizontal component, s = vt, 260 m so no
p = 21
ink_line(p, Rb(p, 440, 0), [t_('horizontal component (constant, as air resistance is ignored),')])
ink_line(p, Rb(p, 440, 1), [t_('u'), sub('x'), t_(' = 52 \u00d7 cos 41\u00b0 = 39.2'), MS1])
ink_line(p, Rb(p, 440, 2), [t_('s = u'), sub('x'), t_(' \u00d7 t with t = 6.62 s from (b), so s = 39.2 \u00d7 6.62 = 260 m')])
ink_line(p, Rb(p, 440, 3), [t_('to land within 5.0 m of the hole the ball must land between 245 m and')])
ink_line(p, Rb(p, 440, 4), [t_('255 m from the start')])
ink_line(p, Rb(p, 440, 5), [t_('260 m > 255 m, so no, the ball lands about 10 m past the hole')])

# ---- p24 / Q19(a) (1) + (b)(i) (4) ----
# MS 19(a): the viscosity decreases with temperature
p = 23
ink_line(p, Rb(p, 168, 0), [t_('the viscosity decreases as the temperature rises, which would change the')])
ink_line(p, Rb(p, 168, 1), [t_('terminal velocity and so the result')])
# MS 19(b)(i): V = 4/3 pi r^3, rho = m/V, W = mg, W = 4.76 x 10^-3 N
ink_line(p, Rb(p, 342, 0), [t_('r = d \u00f7 2 = 3.50 \u00d7 10'), sup('\u22123'), t_(' m, and  V = '), fr([t_('4')], [t_('3')]), t_(' \u03c0 r'), sup('3'), t_(' = '), fr([t_('4')], [t_('3')]), t_(' \u03c0 (3.50 \u00d7 10'), sup('\u22123'), t_(')'), sup('3')])
ink_line(p, Rb(p, 342, 1), [t_('V = 1.80 \u00d7 10'), sup('\u22127'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 342, 2), [t_('\u03c1 = m \u00f7 V gives m = \u03c1 V = 2.70 \u00d7 10'), sup('3'), t_(' \u00d7 1.80 \u00d7 10'), sup('\u22127'), t_(' = 4.85 \u00d7 10'), sup('\u22124'), t_(' kg')])
ink_line(p, Rb(p, 342, 3), [t_('W = m g = 4.85 \u00d7 10'), sup('\u22124'), t_(' \u00d7 9.81')])
ink_line(p, Rb(p, 342, 4), [t_('W = 4.76 \u00d7 10'), sup('\u22123'), t_(' N \u2248 4.8 \u00d7 10'), sup('\u22123'), t_(' N, as stated')])

# ---- p25 / Q19(b)(ii) (3) + (b)(iii) (1) ----
# MS 19(b)(ii): F = 6 pi eta r v, U = weight of fluid displaced,
# compare F with W - U, conclusion consistent with values
p = 24
ink_line(p, Rb(p, 180, 0), [t_('at terminal velocity the resultant force is zero, so the drag balances')])
ink_line(p, Rb(p, 180, 1), [t_('the weight minus the upthrust,  D = W \u2212 U')])
ink_line(p, Rb(p, 180, 2), [t_('Stokes\u2019 drag,  D = 6 \u03c0 \u03b7 r v = 6\u03c0 \u00d7 0.950 \u00d7 3.50 \u00d7 10'), sup('\u22123'), t_(' \u00d7 4.05 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 180, 3), [t_('D = 2.54 \u00d7 10'), sup('\u22123'), t_(' N')])
ink_line(p, Rb(p, 180, 4), [t_('the upthrust is the weight of glycerol displaced,  U = \u03c1'), sub('glyc'), t_(' V g')])
ink_line(p, Rb(p, 180, 5), [t_('U = 1.26 \u00d7 10'), sup('3'), t_(' \u00d7 1.80 \u00d7 10'), sup('\u22127'), t_(' \u00d7 9.81 = 2.22 \u00d7 10'), sup('\u22123'), t_(' N, with V from (b)(i)')])
ink_line(p, Rb(p, 180, 6), [t_('W \u2212 U = 4.76 \u00d7 10'), sup('\u22123'), t_(' \u2212 2.22 \u00d7 10'), sup('\u22123'), t_(' = 2.54 \u00d7 10'), sup('\u22123'), t_(' N = D, so Stokes\u2019 law does apply')])
# MS 19(b)(iii): laminar flow / low speed / small sphere / wide cylinder
ink_line(p, Rb(p, 443, 0), [t_('the flow around the sphere must be laminar, which needs a low speed and')])
ink_line(p, Rb(p, 443, 1), [t_('a small sphere in a wide cylinder')])

# ---- p26 / Q19(c) (5): smaller sphere for blood ----
# MS: viscosity of blood much lower; drag lower for given velocity
# (proportional to diameter); weight falls as cube of diameter; forces
# balance at lower speed; laminar flow needs low speed
p = 25
ink_line(p, Rb(p, 202, 0), [t_('the viscosity of blood is much lower than that of glycerol')])
ink_line(p, Rb(p, 202, 1), [t_('so the drag on the sphere would be much lower for a given velocity,')])
ink_line(p, Rb(p, 202, 2), [t_('since the drag is proportional to the diameter')])
ink_line(p, Rb(p, 202, 3), [t_('reducing the diameter gives much less weight, because the weight is')])
ink_line(p, Rb(p, 202, 4), [t_('proportional to the cube of the diameter but the drag only to the diameter')])
ink_line(p, Rb(p, 202, 5), [t_('so shrinking the sphere reduces its weight far more than its drag')])
ink_line(p, Rb(p, 202, 6), [t_('the forces then balance at a lower speed, so the terminal velocity is lower')])
ink_line(p, Rb(p, 202, 7), [t_('and laminar flow needs a low speed, which a small sphere provides')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks =', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size =', os.path.getsize(OUT))
