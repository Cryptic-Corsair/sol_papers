"""
WPH11/01 June 2022 - solved paper generator.
Layer: original vector QP pages (P70968A, clean Pearson print, reseller stamps
covered by clean_qp_jun22.py) + LXGW WenKai 'ink' aligned to the printed answer grid.
Quality standard (same as Jan 2023):
  * coherent, linked worked solutions (principle -> equation -> substitution -> result with unit)
  * explicit cross-part links ("with u from (a)", "m from (a)(i)", "V from (b)(i)")
  * light-blue lines = MS alternatives / accepted ranges / examiner notes
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q11(b)   completed free-body diagram of the magnetic base (F down, R up),
      Q13(a)   horizontal reaction arrow from the door added to the coat-hook diagram,
      Q16(a)   scaled vector triangle (1 cm : 10 N) constructed in the answer space.
Space policy: answers are never shortened; every part fits its printed space,
with light notes in the spare rows where needed.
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
# SECTION A - crosses + side reasons (MS pages 6-7)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [218.5, 266.5, 314.5, 362.5], 2,
     ['t = E \u00f7 P;  kJ \u2192 J,',
      'so 150 \u00d7 1000 \u00f7 750.']),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 1,
     ['upthrust is constant',
      '(depth fixed); drag grows',
      'with speed \u2192 B.']),
    (2, 65.1, [86.5, 110.5, 134.5, 158.5], 3,
     ['work is a scalar;',
      'force, momentum, velocity',
      'all have direction.']),
    (2, 65.1, [458.5, 482.5, 506.5, 530.5], 2,
     ['E = stress \u00f7 strain =',
      'gradient of the linear',
      'part of the graph.']),
    (3, 60.6, [170.5, 194.5, 218.5, 242.5], 1,
     ['g = 2d \u00f7 t\u00b2 is too big:',
      'B gives a bigger distance;',
      'a bigger t (D) lowers g.']),
    (3, 60.6, [650.5, 674.5, 698.5, 722.5], 1,
     ['a = F \u00f7 m: constant F,',
      'falling m \u2192 rising a;',
      'only B increases.']),
    (4, 65.1, [326.5, 350.5, 374.5, 398.5], 3,
     ['P in series: F in each',
      'spring, so E + E = 2E;',
      'Q in parallel: F/2 each',
      '\u2192 E/4 + E/4 = E/2.']),
    (4, 65.1, [674.5, 698.5, 722.5, 746.5], 3,
     ['area under a v\u2013t graph',
      'gives displacement; any',
      'area below the axis is',
      'negative displacement.']),
    (5, 60.6, [278.5, 314.5, 350.5, 386.5], 3,
     ['W = F s with s along',
      'the slope: s = \u0394h \u00f7 sin \u03b8',
      '\u2192 F\u0394h \u00f7 sin \u03b8.']),
    (5, 60.6, [518.5, 566.5, 614.5, 662.5], 1,
     ['k = \u0394F \u00f7 \u0394x =',
      '(70 \u2212 50) \u00f7 (12.0 \u2212 7.1)',
      'N cm\u207b\u00b9.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 8-17)
# =====================================================================

# ---- p8 / Q11(a) (2): why not a Newton's 3rd law pair ----
p = 7
ink_line(p, Rb(p, 499, 0), [t_('Both forces act on the same object (the disc); a Newton\u2019s third-law pair')])
ink_line(p, Rb(p, 499, 1), [t_('must act on two different objects.')])
ink_line(p, Rb(p, 499, 2), [t_('They are also different types of force: F is magnetic, while mg is the')])
ink_line(p, Rb(p, 499, 3), [t_('gravitational force \u2014 a 3rd law pair must be two copies of the same force.')])

# ---- p9 / Q11(b) (2): complete the free-body diagram of the base ----
p = 8
pg = doc[p]
arrow(pg, 285, 230, 285, 250, INK, 1.4)      # F down, short (pull of the disc)
arrow(pg, 310, 230, 310, 160, INK, 1.4)      # R up, length ~= F + W
note(pg, 128, 243, 'F: magnetic force from the disc', color=INK)
note(pg, 320, 190, 'R: normal reaction from table', color=INK)
note(pg, 120, 305, 'R = W + F, so R is drawn longer than W; F is the disc\u2019s downward pull on the base.')

# ---- p10 / Q12 (5): steel cable ----
p = 9
ink_line(p, Rb(p, 150, 0), [t_('The elastic limit is the maximum stress (force) beyond which the cable no')])
ink_line(p, Rb(p, 150, 1), [t_('longer returns to its original length when the stress is removed.')])
ink_line(p, Rb(p, 324, 0), [t_('Strain is the extension per unit original length:  \u03b5 = \u0394x \u00f7 x')])
ink_line(p, Rb(p, 324, 1), [t_('\u03b5 = 0.126 \u00f7 6.00 = 0.021')])
tail_value(p, T_(p, 0), [t_('0.021')])
ink_line(p, Rb(p, 479, 0), [t_('Stress is force per unit cross-sectional area:  \u03c3 = F \u00f7 A')])
ink_line(p, Rb(p, 479, 1), [t_('\u03c3 = 13.4 \u00d7 10'), sup('6'), t_(' \u00f7 9.60 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 479, 2), [t_('\u03c3 = 1.40 \u00d7 10'), sup('9'), t_(' Pa')])
tail_value(p, T_(p, 1), [t_('1.4 \u00d7 10'), sup('9'), t_(' Pa')])

# ---- p12 / Q13(a) (2): missing force on the coat hook ----
p = 11
pg = doc[p]
arrow(pg, 250, 372, 206, 372, INK, 1.4)      # horizontal, to the left, below the screw,
note(pg, 96, 386, 'reaction force', color=INK)   # above the lowest contact with the door
note(pg, 96, 398, 'from door', color=INK)

# ---- p13 / Q13(b) (4): moments - deduce max coats ----
p = 12
ink_line(p, Rb(p, 398, 0), [t_('Taking moments about the pivot P: the weight of the coats turns the hook')])
ink_line(p, Rb(p, 398, 1), [t_('out of the door; the horizontal force from the screw holds it in place.')])
ink_line(p, Rb(p, 398, 2), [t_('Moment of the weight about P = W \u00d7 0.025 m (coats hang 2.5 cm from P).')])
ink_line(p, Rb(p, 398, 3), [t_('Largest screw moment = 150 N \u00d7 0.009 m = 1.35 N m (screw arm 0.9 cm).')])
ink_line(p, Rb(p, 398, 4), [t_('Balanced at the limit:  W \u00d7 0.025 = 1.35   \u2192   W = 1.35 \u00f7 0.025 = 54.0 N')])
ink_line(p, Rb(p, 398, 5), [t_('W = m g:   m = 54.0 \u00f7 9.81 = 5.50 kg')])
ink_line(p, Rb(p, 398, 6), [t_('5.50 kg \u00f7 2.6 kg = 2.1 coats')])
ink_line(p, Rb(p, 398, 7), [t_('Three coats would turn the hook out, so no \u2014 the maximum is two coats.')])

# ---- p14 / Q14(a) (3): efficiency of regenerative braking ----
p = 13
ink_line(p, Rb(p, 222, 0), [t_('Kinetic energy of the car before braking:  E'), sub('k'), t_(' = '), HALF, t_(' m v'), sup('2')])
ink_line(p, Rb(p, 222, 1), [t_('E'), sub('k'), t_(' = '), HALF, t_(' \u00d7 1560 \u00d7 (13.0)'), sup('2'), t_(' = 1.32 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 222, 2), [t_('This kinetic energy is the total energy input to the braking system.')])
ink_line(p, Rb(p, 222, 3), [t_('efficiency = useful energy output \u00f7 total energy input')])
ink_line(p, Rb(p, 222, 4), [t_('efficiency = 73.9 \u00d7 10'), sup('3'), t_(' \u00f7 1.32 \u00d7 10'), sup('5'), t_(' = 0.56')])
tail_value(p, T_(p, 0), [t_('0.56  (56%)')])

# ---- p15 / Q14(b)(i) (1) + (b)(ii) (4) ----
p = 14
ink_line(p, Rb(p, 130, 0), [t_('The drag forces on the car increase as its velocity increases.')])
ink_line(p, Rb(p, 130, 1), [t_('(Over this range of speeds the drag grows steadily with speed.)')])
ink_line(p, Rb(p, 505, 0), [t_('The graph shows the efficiency falling as the initial velocity increases.')])
ink_line(p, Rb(p, 505, 1), [t_('The drag forces grow with speed, so at higher speeds more work is done')])
ink_line(p, Rb(p, 505, 2), [t_('against air resistance during the deceleration.')])
ink_line(p, Rb(p, 505, 3), [t_('That work dissipates energy to the surroundings, so more of the car\u2019s')])
ink_line(p, Rb(p, 505, 4), [t_('kinetic energy is wasted at higher speeds.')])
ink_line(p, Rb(p, 505, 5), [t_('A smaller proportion of the kinetic energy is therefore left to be')])
ink_line(p, Rb(p, 505, 6), [t_('transferred to the battery as useful electrical energy.')])
ink_line(p, Rb(p, 505, 7), [t_('Hence the useful energy gained from each joule of kinetic energy is less:')])
ink_line(p, Rb(p, 505, 8), [t_('the efficiency of the system is lower \u2014 exactly the fall shown by the')])
ink_line(p, Rb(p, 505, 9), [t_('graph as the initial velocity increases.')])

# ---- p17 / Q15* (6): Galilean thermometer ----
p = 16
lines15 = [
    [t_('A bulb floats while the upthrust on it can balance its weight. The')],
    [t_('upthrust on a submerged bulb equals the weight of liquid displaced:')],
    [t_('U = \u03c1'), sub('liquid'), t_(' V g, where V is the fixed volume of the bulb.')],
    [t_('The weight of a bulb and its disc is constant: it does not depend on')],
    [t_('the temperature of the liquid.')],
    [t_('As the temperature increases, the density of the liquid decreases, so')],
    [t_('the weight of liquid displaced decreases \u2014 the upthrust falls.')],
    [t_('While the upthrust still equals (or exceeds) the weight, the resultant')],
    [t_('force is zero (or upwards), so the bulb stays floating.')],
    [t_('Once the temperature exceeds the value at which U = W, the weight is')],
    [t_('greater than the upthrust: a downward resultant force acts, and the')],
    [t_('bulb sinks. So each bulb floats only up to the temperature on its disc.')],
]
for i, segs in enumerate(lines15):
    ink_line(p, Rb(p, 112, i), segs)

# ---- p18 / Q16(a) (4): scaled vector triangle ----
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
note(pg, 100, 540, 'scale: 1 cm : 10 N', color=INK)
note(pg, 100, 556, 'accepted answer 55 \u00b1 2 N; trig-only (T = 54.9 N) scores the final mark only.')
tail_value(p, T_(p, 0), [t_('55 N')])

# ---- p19 / Q16(b) (5): finding T from a photograph ----
p = 18
ink_line(p, Rb(p, 477, 0), [t_('Print the photograph, then measure the angle \u03b8 that the angled part of')])
ink_line(p, Rb(p, 477, 1), [t_('the string makes with the vertical, using a protractor.')])
ink_line(p, Rb(p, 477, 2), [t_('The tension is the same all along the string, so the angled part pulls')])
ink_line(p, Rb(p, 477, 3), [t_('the mass holder with the same tension T that acts on the kite.')])
ink_line(p, Rb(p, 477, 4), [t_('The holder and masses hang in equilibrium: their weight W = m g is')])
ink_line(p, Rb(p, 477, 5), [t_('known from the total mass added (converted to kg).')])
ink_line(p, Rb(p, 477, 6), [t_('Resolving vertically for the holder:  T cos \u03b8 = W  (the vertical')])
ink_line(p, Rb(p, 477, 7), [t_('component of T balances the weight).')])
ink_line(p, Rb(p, 477, 8), [t_('So T = m g \u00f7 cos \u03b8 \u2014 substitute the measured m and \u03b8 to calculate T')])
ink_line(p, Rb(p, 477, 9), [t_('(with m in kg and g = 9.81 N kg'), sup('\u22121'), t_(').')])

# ---- p20 / Q17(a)(i) (3) + (a)(ii) (1) + (a)(iii) (3) ----
p = 19
ink_line(p, Rb(p, 311, 0), [t_('No external horizontal force acts on the cars, so momentum is conserved.')])
ink_line(p, Rb(p, 311, 1), [t_('total momentum before = total momentum after')])
ink_line(p, Rb(p, 311, 2), [t_('250 \u00d7 2.10 + 0 = 250 \u00d7 1.15 + m'), sub('Q'), t_(' \u00d7 1.57')])
ink_line(p, Rb(p, 311, 3), [t_('525 = 287.5 + 1.57 m'), sub('Q')])
ink_line(p, Rb(p, 311, 4), [t_('m'), sub('Q'), t_(' = (525 \u2212 287.5) \u00f7 1.57 = 237.5 \u00f7 1.57')])
ink_line(p, Rb(p, 311, 5), [t_('m'), sub('Q'), t_(' = 151.3 kg \u2248 150 kg, as stated.')])
ink_line(p, Rb(p, 519, 0), [t_('No external horizontal forces act on either car during the collision')])
ink_line(p, Rb(p, 519, 1), [t_('(friction and air resistance are negligible).')])
ink_line(p, Rb(p, 638, 0), [t_('Q speeds up from rest to 1.57'), MS1, t_(' in 1.35 s:')])
ink_line(p, Rb(p, 638, 1), [t_('a = \u0394v \u00f7 \u0394t = 1.57 \u00f7 1.35 = 1.16'), MS1, sup('2')])
ink_line(p, Rb(p, 638, 2), [t_('\u03a3F = m a = 151.3 \u00d7 1.16   (m from (a)(i))')])
ink_line(p, Rb(p, 638, 3), [t_('\u03a3F = 176 N')])
light_line(p, Rb(p, 638, 4), 'e.c.f. with m = 150 kg: \u03a3F = 1.74 \u00d7 10\u00b2 N.')
tail_value(p, T_(p, 0), [t_('1.76 \u00d7 10'), sup('2'), t_(' N')])

# ---- p21 / Q17(b) (3): why P decelerates (Newton's laws) ----
p = 20
ink_line(p, Rb(p, 126, 0), [t_('As P hits Q, P exerts a force on Q; by Newton\u2019s third law Q exerts an')])
ink_line(p, Rb(p, 126, 1), [t_('equal force on P in the opposite direction (backwards along the track).')])
ink_line(p, Rb(p, 126, 2), [t_('So a resultant force now acts on P, opposite to its direction of motion.')])
ink_line(p, Rb(p, 126, 3), [t_('By Newton\u2019s second law (\u03a3F = m a) this resultant gives P an acceleration')])
ink_line(p, Rb(p, 126, 4), [t_('in the backwards direction: P slows from 2.10'), MS1, t_(' to 1.15'), MS1, t_(' \u2014')])
ink_line(p, Rb(p, 126, 5), [t_('it decelerates during the collision.')])

# ---- p22 / Q18(a) (2): vertical component ----
p = 21
ink_line(p, Rb(p, 272, 0), [t_('The vertical component is found by resolving the initial velocity:')])
ink_line(p, Rb(p, 272, 1), [t_('u'), sub('y'), t_(' = u sin \u03b8 = 52 \u00d7 sin 41\u00b0')])
ink_line(p, Rb(p, 272, 2), [t_('u'), sub('y'), t_(' = 34.1'), MS1, t_(' \u2248 34'), MS1])
light_line(p, Rb(p, 272, 3), 'NB: the printed \u201cabout 30\u201d is a misprint: 52 \u00d7 sin 41\u00b0 = 34.1 m s\u207b\u00b9 (mark scheme accepts 34).')

# ---- p23 / Q18(b) (3): time to reach the ground ----
p = 22
ink_line(p, Rb(p, 273, 0), [t_('Upwards positive: the ball lands 11 m above the launch point, so s = +11 m.')])
ink_line(p, Rb(p, 273, 1), [t_('With u = 34.1'), MS1, t_(' (from (a)) and a = \u22129.81'), MS1, t_(':')])
ink_line(p, Rb(p, 273, 2), [t_('s = u t + '), HALF, t_(' a t'), sup('2'), t_(':   11 = 34.1 t \u2212 4.905 t'), sup('2')])
ink_line(p, Rb(p, 273, 3), [t_('4.905 t'), sup('2'), t_(' \u2212 34.1 t + 11 = 0')])
ink_line(p, Rb(p, 273, 4), [t_('Quadratic formula:  t = (34.1 \u00b1 '), rt('34.1 \u00d7 34.1 \u2212 4 \u00d7 4.905 \u00d7 11'), t_(') \u00f7 9.81')])
ink_line(p, Rb(p, 273, 5), [t_('t = (34.1 \u00b1 30.8) \u00f7 9.81')])
ink_line(p, Rb(p, 273, 6), [t_('t = 6.6 s   (the 0.34 s root is the ball passing 11 m on the way up).')])
ink_line(p, Rb(p, 273, 7), [t_('t = 6.6 s \u2248 7 s, as stated.  (e.c.f. from (a); any valid suvat route scores.)')])

# ---- p22 / Q18(c) (3): does it land within 5.0 m of the hole? ----
p = 21
ink_line(p, Rb(p, 440, 0), [t_('Horizontal component (constant, as air resistance is ignored):')])
ink_line(p, Rb(p, 440, 1), [t_('u'), sub('x'), t_(' = 52 \u00d7 cos 41\u00b0 = 39.2'), MS1])
ink_line(p, Rb(p, 440, 2), [t_('Horizontal distance:  s = u'), sub('x'), t_(' \u00d7 t with t = 6.6 s from (b):')])
ink_line(p, Rb(p, 440, 3), [t_('s = 39.2 \u00d7 6.6 = 259 m \u2248 260 m')])
ink_line(p, Rb(p, 440, 4), [t_('To land within 5.0 m of the hole, the ball must land between 245 m and')])
ink_line(p, Rb(p, 440, 5), [t_('255 m from the start.')])
ink_line(p, Rb(p, 440, 6), [t_('260 m > 255 m, so no \u2014 the ball lands about 10 m past the hole,')])
ink_line(p, Rb(p, 440, 7), [t_('more than 5.0 m away.')])

# ---- p24 / Q19(a) (1) + (b)(i) (4) ----
p = 23
ink_line(p, Rb(p, 168, 0), [t_('The viscosity of a liquid decreases as its temperature rises, so a rise')])
ink_line(p, Rb(p, 168, 1), [t_('in temperature would change the terminal velocity (and so the result).')])
ink_line(p, Rb(p, 342, 0), [t_('r = d \u00f7 2 = 3.50 \u00d7 10'), sup('\u22123'), t_(' m.  Volume:  V = '), fr([t_('4')], [t_('3')]), t_(' \u03c0 r'), sup('3')])
ink_line(p, Rb(p, 342, 1), [t_('V = '), fr([t_('4')], [t_('3')]), t_(' \u03c0 (3.50 \u00d7 10'), sup('\u22123'), t_(')'), sup('3'), t_(' = 1.80 \u00d7 10'), sup('\u22127'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 342, 2), [t_('Density:  \u03c1 = m \u00f7 V   \u2192   m = \u03c1 V = 2.70 \u00d7 10'), sup('3'), t_(' \u00d7 1.80 \u00d7 10'), sup('\u22127')])
ink_line(p, Rb(p, 342, 3), [t_('m = 4.85 \u00d7 10'), sup('\u22124'), t_(' kg')])
ink_line(p, Rb(p, 342, 4), [t_('Weight:  W = m g = 4.85 \u00d7 10'), sup('\u22124'), t_(' \u00d7 9.81')])
ink_line(p, Rb(p, 342, 5), [t_('W = 4.76 \u00d7 10'), sup('\u22123'), t_(' N \u2248 4.8 \u00d7 10'), sup('\u22123'), t_(' N, as stated.')])

# ---- p25 / Q19(b)(ii) (3) + (b)(iii) (1) ----
p = 24
ink_line(p, Rb(p, 180, 0), [t_('At terminal velocity the resultant force is zero, so the drag D balances')])
ink_line(p, Rb(p, 180, 1), [t_('the weight minus the upthrust:  D = W \u2212 U.')])
ink_line(p, Rb(p, 180, 2), [t_('Stokes\u2019 drag:  D = 6 \u03c0 \u03b7 r v = 6\u03c0 \u00d7 0.950 \u00d7 3.50 \u00d7 10'), sup('\u22123'), t_(' \u00d7 4.05 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 180, 3), [t_('D = 2.54 \u00d7 10'), sup('\u22123'), t_(' N')])
ink_line(p, Rb(p, 180, 4), [t_('Upthrust = weight of glycerol displaced:  U = \u03c1'), sub('glyc'), t_(' V g')])
ink_line(p, Rb(p, 180, 5), [t_('U = 1.26 \u00d7 10'), sup('3'), t_(' \u00d7 1.80 \u00d7 10'), sup('\u22127'), t_(' \u00d7 9.81 = 2.22 \u00d7 10'), sup('\u22123'), t_(' N   (V from (b)(i))')])
ink_line(p, Rb(p, 180, 6), [t_('W \u2212 U = 4.76 \u00d7 10'), sup('\u22123'), t_(' \u2212 2.22 \u00d7 10'), sup('\u22123'), t_(' = 2.54 \u00d7 10'), sup('\u22123'), t_(' N')])
ink_line(p, Rb(p, 180, 7), [t_('D = W \u2212 U (2.54 = 2.54): the forces balance, so Stokes\u2019 law does apply.')])
ink_line(p, Rb(p, 443, 0), [t_('The flow around the sphere must be laminar \u2014 which needs a low speed,')])
ink_line(p, Rb(p, 443, 1), [t_('a small sphere and a cylinder wide enough not to disturb the flow.')])

# ---- p26 / Q19(c) (5): smaller sphere for blood ----
p = 25
ink_line(p, Rb(p, 202, 0), [t_('Blood is far less viscous than glycerol (\u2248 4 \u00d7 10'), sup('\u22123'), t_(' against 0.950 Pa s).')])
ink_line(p, Rb(p, 202, 1), [t_('At any given speed the drag on the sphere in blood would be much smaller')])
ink_line(p, Rb(p, 202, 2), [t_('(drag \u221d \u03b7), so the forces would only balance at a much higher speed: the')])
ink_line(p, Rb(p, 202, 3), [t_('terminal velocity would be far too large for laminar flow, so Stokes\u2019')])
ink_line(p, Rb(p, 202, 4), [t_('law would not apply and the measurement would fail.')])
ink_line(p, Rb(p, 202, 5), [t_('Using a much smaller sphere solves this: the weight is proportional to')])
ink_line(p, Rb(p, 202, 6), [t_('r'), sup('3'), t_(', but the Stokes drag is proportional only to r \u2014 so shrinking the')])
ink_line(p, Rb(p, 202, 7), [t_('sphere reduces its weight far more than it reduces the drag.')])
ink_line(p, Rb(p, 202, 8), [t_('The balance of forces then happens at a low speed: a small, measurable')])
ink_line(p, Rb(p, 202, 9), [t_('terminal velocity with laminar flow, as Stokes\u2019 law requires.')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size:', os.path.getsize(OUT))
