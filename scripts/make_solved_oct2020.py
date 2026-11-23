"""
WPH11/01 October 2020 - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Every answer point is taken from the published mark scheme (WPH11_01_ms_20210, Pearson).
Quality upgrades vs January 2020:
  * answers explicitly linked across parts ("From (a) ...", "Using (b)(ii) ...")
  * band-scoped row indices everywhere (no part-boundary overruns)
  * selective diagram annotations where the answer itself is graphical:
    Q16(b) shifted loading curve, Q17(a)(i) flare trajectory, Q19(b)(i) graph-reading guides
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-oct-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2020-oct-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue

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
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=LIGHT)

def mcq_reason(page, y0, lines, x=414, size=9.5):
    for i, ln in enumerate(lines):
        if x + W([('t', ln)], size) > 551:
            CHECKS.append((page.number + 1, round(x + W([('t', ln)], size), 1)))
        page.insert_text((x, y0 + 1 + i * 12.6), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def cross(page, bx, by):
    c = (bx + 3.4, by + 3.4); a = 3.05
    page.draw_line((c[0] - a, c[1] - a), (c[0] + a, c[1] + a), color=INK, width=1.25)
    page.draw_line((c[0] - a, c[1] + a), (c[0] + a, c[1] - a), color=INK, width=1.25)

def tail_value(pno, tail_y0, segs):
    page = doc[pno]
    x = None
    for wd in page.get_text('words'):
        if wd[4] == '=' and tail_y0 - 9 < wd[1] < tail_y0 + 3:
            x = wd[2] + 6
            break
    if x is None:
        x = 386
    draw_seg(page, x, tail_y0 + 3.6, segs, 11.5, INK)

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
    """i-th dotted row of the answer block on page pno starting at y >= y0.
    Band-scoped on purpose: multi-part pages must never index across parts."""
    ys = [y for y in ROWS.get(pno, []) if y >= y0]
    return ys[i]

T = lambda pno, i: TAILS[pno][i]

# =====================================================================
# SECTION A - crosses + reasons (answers from MS pages 6-7)
# =====================================================================
MCQ = [
    # (page, box_x, box_tops, answer_idx, reason lines)
    (1, 61.8, [195.8, 219.8, 243.8, 267.8], 2,
     ['N (force) is only used',
      'for vectors. J, m, W are',
      'scalar units too. \u2192 C']),
    (1, 61.8, [579.8, 603.8, 627.8, 651.8], 1,
     ['F, R are the ramp\u2019s forces on',
      'the box; their N3 partners',
      'act on the ramp \u2192 B.']),
    (2, 66.0, [315.9, 339.9, 363.9, 387.9], 3,
     ['drop = 75 \u2212 30 = 45 m;',
      'v\u00b2 = 2g\u00d745 = 90g \u2192 v = \u221a90g',
      '\u2192 D (C out by a factor \u221a2).']),
    (2, 66.0, [507.9, 531.9, 555.9, 579.9], 1,
     ['\u0394v = v_final \u2212 v_initial =',
      '20 \u2212 50 = \u221230 m s\u207b\u00b9 \u2192 B',
      '(slowing north; +ve north).']),
    (3, 61.8, [651.8, 675.8, 699.9, 723.9], 3,
     ['tip-to-tail: R joins tail of P to',
      'head of Q \u2192 D. A, B wrong',
      'direction; C wrong diagonal.']),
    (4, 66.0, [111.8, 135.8, 171.8, 207.8], 3,
     ['efficiency = useful \u00f7 input:',
      '0.68 = 120/E \u2192 E = 120/0.68',
      '\u2192 D. \u00d7100 in A, C spurious;',
      'B gives less than the input.']),
    (4, 66.0, [351.9, 375.9, 399.9, 423.9], 1,
     ['from rest: s = \u00bdgt\u00b2 gives',
      'g = 2s/t\u00b2 \u2014 only s and t.',
      '\u2192 B; velocity needs 2 values.']),
    (4, 66.0, [567.9, 603.9, 639.9, 675.9], 2,
     ['W = \u00bdF\u0394x and F = \u03c3A \u2192',
      'W = \u00bd\u03c3A\u0394x \u2192 C.',
      '\u03c3/A (A, B) is not a force;']),
    (5, 61.8, [231.8, 255.8, 279.8, 303.8], 1,
     ['v starts at 0 \u2192 dropped,',
      'not thrown (C, D out).',
      'Fall lobe > rebound lobe \u2192',
      'lower bounce \u2192 B.']),
    (5, 61.8, [639.8, 663.8, 687.8, 711.9], 2,
     ['a varies \u2192 s\u2013t must curve;',
      'B, D straight \u2192 out.',
      'A drops almost instantly \u2014',
      'needs huge v \u2192 C.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B - written into the printed answer spaces (MS pages 7-17)
# =====================================================================
def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(n, d): return ('frac', (n, d))
MS1 = ('t', ' m s' + '\u2212' + '1')

# ---- p7 / Q11 (7): car journey, linked chain (a) -> (b) -> (c) ----
p = 6
ink_line(p, Rb(p, 190, 0), [t_('Energy used: 32 MJ per litre \u00d7 65 litres = 2080 MJ.')])
ink_line(p, Rb(p, 190, 1), [t_('Journey time: 8 h = 8 \u00d7 3600 = 28 800 s.')])
ink_line(p, Rb(p, 190, 2), [t_('P = E/t = 2080 \u00d7 10'), sup('6'), t_(' \u00f7 28 800 = 72 kW')])
ink_line(p, Rb(p, 190, 3), [t_('\u2248 70 kW, as the question states.')])
ink_line(p, Rb(p, 390, 0), [t_('Using the 28 800 s journey time from (a):  \u0394W = F\u0394s = 2100 N \u00d7 730 \u00d7 10'), sup('3'), t_(' m')])
ink_line(p, Rb(p, 390, 1), [t_('\u0394W = 1.53 \u00d7 10'), sup('9'), t_(' J')])
ink_line(p, Rb(p, 390, 2), [t_('P = \u0394W/t = 1.53 \u00d7 10'), sup('9'), t_(' \u00f7 28 800 = 53 kW')])
ink_line(p, Rb(p, 390, 3), [t_('\u2248 50 kW, as the question states.')])
ink_line(p, Rb(p, 598, 0), [t_('efficiency = useful power output \u00f7 total power input')])
ink_line(p, Rb(p, 598, 1), [t_('Using (a) and (b):  E = 53 \u00f7 72 = 0.74')])
light_line(p, Rb(p, 598, 2), 'e.c.f. from (a) and (b); 0.71\u20130.76 accepted.')
tail_value(p, T(p, 0), [t_('0.74')])

# ---- p8 / Q12 (5): unicycle, R vs W ----
p = 7
ink_line(p, Rb(p, 445, 0), [t_('R is the normal contact force: the push of the ground on the rider')])
ink_line(p, Rb(p, 445, 1), [t_('and unicycle.  W is their weight: the gravitational pull of the Earth')])
ink_line(p, Rb(p, 445, 2), [t_('on them.  They act on the same body, and they are different types')])
ink_line(p, Rb(p, 445, 3), [t_('of force (contact vs gravitational), so each has its third-law partner')])
ink_line(p, Rb(p, 445, 4), [t_('somewhere else: R\u2019s partner is the unicycle pushing down on the ground,')])
ink_line(p, Rb(p, 445, 5), [t_('W\u2019s partner pulls up on the Earth.  So R and W are not a N3 pair.')])
ink_line(p, Rb(p, 665, 0), [t_('Vertically: R = W, so the resultant vertical force is zero \u2014 no vertical')])
ink_line(p, Rb(p, 665, 1), [t_('acceleration, the unicycle stays at the same height.')])
ink_line(p, Rb(p, 665, 2), [t_('Horizontally: the forward friction from the ground balances the backward')])
ink_line(p, Rb(p, 665, 3), [t_('air resistance, so the resultant is zero: constant speed (Newton\u2019s 1st law).')])

# ---- p10 / Q13(a) (3): identify X, Y, Z ----
p = 9
ink_line(p, 603.7, [t_('tension (pull) of the aluminium wire on the flagpole')], x=62)
ink_line(p, 631.9, [t_('force (push) of the hinge on the flagpole')], x=62)
ink_line(p, 660.1, [t_('weight of the flagpole and flag (gravitational force on it)')], x=62)

# ---- p11 / Q13(b) (3): will the wire break? ----
p = 10
ink_line(p, Rb(p, 240, 0), [t_('Take moments about the hinge O. The weight acts at the centre, 0.6 m from O:')])
ink_line(p, Rb(p, 240, 1), [t_('W = 15 \u00d7 9.81 = 147 N, so clockwise moment = 147 \u00d7 0.6 = 88.3 N m.')])
ink_line(p, Rb(p, 240, 2), [t_('The wire acts at B, 0.8 m from O at 20\u00b0 to the pole; only its component')])
ink_line(p, Rb(p, 240, 3), [t_('T sin 20\u00b0 (perpendicular to the pole) has a moment about O:')])
ink_line(p, Rb(p, 240, 4), [t_('T sin 20\u00b0 \u00d7 0.8 = 88.3  \u2192  T = 88.3 \u00f7 (0.8 \u00d7 sin 20\u00b0) = 323 N')])
ink_line(p, Rb(p, 240, 5), [t_('323 N < 350 N, so the wire will not break.')])
light_line(p, Rb(p, 240, 6), 'check: max moment the wire could supply = 350 \u00d7 0.8 \u00d7 sin 20\u00b0 = 95.8 N m > 88.3 N m')

# ---- p12 / Q14 (6, starred): skydiver a-t graph, fully linked ----
p = 11
lines14 = [
    [t_('Just after the jump the only force on her is her weight, so a = g \u2014 the graph')],
    [t_('starts at 9.8 m s'), sup('\u22122'), t_('.')],
    [t_('As she speeds up, the air resistance (drag) on her increases,')],
    [t_('so the resultant force (weight \u2212 drag) gets smaller \u2014 the graph falls.')],
    [t_('When the drag has grown to equal her weight the resultant force is zero,')],
    [t_('so the acceleration reaches 0: she is at the first (higher) terminal velocity.')],
    [t_('At t'), sub('1'), t_(' she opens the parachute: its huge area makes the drag suddenly')],
    [t_('much bigger than the weight, so the resultant force now acts upwards \u2014 she')],
    [t_('decelerates, and the graph dips below the zero line.')],
    [t_('As her speed drops, the drag drops with it, so the resultant force (and the')],
    [t_('acceleration) shrink back towards zero \u2014 the graph climbs back to 0.')],
    [t_('She then falls at the second, lower terminal velocity: drag = weight, but at a')],
    [t_('much smaller speed than before (a bigger area gives the same drag at lower v).')],
]
for i, segs in enumerate(lines14):
    ink_line(p, Rb(p, 320, i), segs)

# ---- p14 / Q15(a) (4): rubber bands ----
p = 13
ink_line(p, Rb(p, 430, 0), [t_('Just after entering the oil the sphere is still accelerating (drag + upthrust')])
ink_line(p, Rb(p, 430, 1), [t_('are smaller than the weight), so its speed is not constant yet.')])
ink_line(p, Rb(p, 430, 2), [t_('The top band is placed below the surface so that the sphere has fallen')])
ink_line(p, Rb(p, 430, 3), [t_('far enough to reach terminal velocity before the timing begins.')])
ink_line(p, Rb(p, 620, 0), [t_('The third band splits the fall into two timed distances. Timing them')])
ink_line(p, Rb(p, 620, 1), [t_('separately lets her compare the two average speeds: equal speeds show')])
ink_line(p, Rb(p, 620, 2), [t_('terminal velocity has really been reached (a difference shows it has not).')])
ink_line(p, Rb(p, 620, 3), [t_('It also gives a repeat value to average, improving reliability.')])

# ---- p15 / Q15(b) (5): Stokes' terms ----
p = 14
ink_line(p, Rb(p, 280, 0), [t_('The weight of the solid sphere.')])
ink_line(p, Rb(p, 345, 0), [t_('The weight of the oil displaced by the sphere \u2014 the upthrust on it.')])
ink_line(p, Rb(p, 415, 0), [t_('The viscous drag force on the sphere (Stokes\u2019 law).')])
ink_line(p, Rb(p, 555, 0), [t_('\u03b7 comes out too small when the measured terminal speed v is too large \u2014')])
ink_line(p, Rb(p, 555, 1), [t_('e.g. the oil was warmer than 24 \u00b0C: viscosity falls as temperature rises.')])
light_line(p, 604, 'also accepted: diameter too small; time too short; band distance too long.')

# ---- p16 / Q16(a)(i) (1): point K ----
p = 15
ink_line(p, Rb(p, 635, 0), [t_('K is the limit of proportionality: up to K force \u221d extension (Hooke\u2019s law),')])
ink_line(p, Rb(p, 635, 1), [t_('beyond K the force is no longer proportional to the extension.')])

# ---- p17 / Q16(a)(ii)(iii) (3) + sketch (b) ----
p = 16
ink_line(p, Rb(p, 105, 0), [t_('L is the elastic limit: beyond L the spring deforms plastically,')])
ink_line(p, Rb(p, 105, 1), [t_('so it will not return to its original length when the load is removed')])
ink_line(p, Rb(p, 105, 2), [t_('(it is permanently stretched).')])
ink_line(p, Rb(p, 280, 0), [t_('The unloading line is less steep than the loading line, so the same force')])
ink_line(p, Rb(p, 280, 1), [t_('now gives a bigger extension: the spring constant (stiffness) has decreased.')])
# (b) sketch: loading curve shifted to start at extension > 0
pg = doc[p]
pg.draw_line((287.0, 565.7), (334.0, 492.0), color=INK, width=1.4)
pg.draw_line((334.0, 492.0), (362.0, 455.0), color=INK, width=1.4)

# ---- p18 / Q16(c) (4): springs in series ----
p = 17
ink_line(p, Rb(p, 315, 0), [t_('In series the same load F pulls on both springs (tension is the same')])
ink_line(p, Rb(p, 315, 1), [t_('throughout a series chain).')])
ink_line(p, Rb(p, 315, 2), [t_('Each spring is identical, so under that same force each one extends by')])
ink_line(p, Rb(p, 315, 3), [t_('the same \u0394x a single spring would have \u2014 the total extension is 2\u0394x.')])
ink_line(p, Rb(p, 315, 4), [t_('From F = k\u0394x:  k'), sub('pair'), t_(' = F/(2\u0394x) = \u00bd \u00d7 (F/\u0394x) = \u00bdk,')])
ink_line(p, Rb(p, 315, 5), [t_('half the spring constant of one spring.')])

# ---- p20 / Q17(a)(i): draw trajectory; (a)(ii) launch speed ----
p = 19
pg = doc[p]
x0, y0 = 225.9, 254.8           # the printed launch cross
x_land, y_sea = 460.0, 302.4    # sea line y = 302.4
d_ = x_land - x0
b = (y_sea - y0 + math.tan(math.radians(30)) * d_) / d_ ** 2
N = 16
pts = [(x0 + d_ * i / N, y0 - math.tan(math.radians(30)) * (d_ * i / N) + b * (d_ * i / N) ** 2)
       for i in range(N + 1)]
for i in range(N):
    pg.draw_line(pts[i], pts[i + 1], color=INK, width=1.4)
pg.draw_line((x0, y0), (x0 + 42, y0), color=LIGHT, width=0.8, dashes='[2 2] 0')
pg.draw_line((x0 + 26, y0), (x0 + 26 * math.cos(math.radians(30)), y0 - 26 * math.sin(math.radians(30))),
             color=LIGHT, width=0.8)
pg.insert_text((x0 + 32, y0 + 2), '30\u00b0', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
ink_line(p, Rb(p, 390, 0), [t_('At the top the vertical velocity is zero:  0 = (u sin 30\u00b0)\u00b2 \u2212 2g \u00d7 42')])
ink_line(p, Rb(p, 390, 1), [t_('(u sin 30\u00b0)\u00b2 = 2 \u00d7 9.81 \u00d7 42 = 824  \u2192  u sin 30\u00b0 = 28.7'), MS1])
ink_line(p, Rb(p, 390, 2), [t_('u = 28.7 \u00f7 sin 30\u00b0 = 57.4'), MS1])
ink_line(p, Rb(p, 390, 3), [t_('\u2248 60'), MS1, t_(', as the question states.')])

# ---- p21 / Q17(a)(iii) (4) + (b) (1) ----
p = 20
ink_line(p, Rb(p, 170, 0), [t_('From (a)(ii) the launch speed is 57.4'), MS1, t_(', so the horizontal component is')])
ink_line(p, Rb(p, 170, 1), [t_('u cos 30\u00b0 = 57.4 \u00d7 cos 30\u00b0 = 49.7'), MS1, t_(' (constant: no air resistance).')])
ink_line(p, Rb(p, 170, 2), [t_('Time of flight, using the vertical component from (a)(ii):')])
ink_line(p, Rb(p, 170, 3), [t_('0 = 28.7 t \u2212 \u00bd \u00d7 9.81 \u00d7 t\u00b2  \u2192  t = 2 \u00d7 28.7 \u00f7 9.81 = 5.85 s')])
ink_line(p, Rb(p, 170, 4), [t_('Horizontal range:  s = 49.7 \u00d7 5.85 = 291 m')])
ink_line(p, Rb(p, 170, 5), [t_('The rescue boat is 8.2 km from the launch point and the flare travels 0.29 km')])
ink_line(p, Rb(p, 170, 6), [t_('towards it, so the closest the flare gets to the boat is 8.2 \u2212 0.29 = 7.91 km.')])
ink_line(p, Rb(p, 170, 7), [t_('7.91 km < 8.0 km, so the flare can just be seen from the rescue boat.')])
ink_line(p, Rb(p, 520, 0), [t_('That air resistance on the flare is negligible, so g is the only acceleration')])
ink_line(p, Rb(p, 520, 1), [t_('and the horizontal velocity stays constant (as used in (a)(iii)).')])

# ---- p22 / Q18(a) (3): momentum ----
p = 21
ink_line(p, Rb(p, 368, 0), [t_('No external horizontal forces, so momentum is conserved: p before = p after.')])
ink_line(p, Rb(p, 368, 1), [t_('p before = 0.17 \u00d7 1.6 = 0.272 kg m s'), sup('\u22121')])
ink_line(p, Rb(p, 368, 2), [t_('p after = 0.17 \u00d7 0.3 + 0.035 \u00d7 v = 0.051 + 0.035 v')])
ink_line(p, Rb(p, 368, 3), [t_('0.272 = 0.051 + 0.035 v  \u2192  v = 0.221 \u00f7 0.035 = 6.3'), MS1])
tail_value(p, T(p, 0), [t_('6.3'), MS1])

# ---- p23 / Q18(b) (6): friction on the ramp ----
p = 22
ink_line(p, Rb(p, 160, 0), [t_('At the bottom of the ramp the disc\u2019s kinetic energy is')])
ink_line(p, Rb(p, 160, 1), [t_('E'), sub('k'), t_(' = \u00bd \u00d7 0.035 \u00d7 5.0\u00b2 = 0.44 J.')])
ink_line(p, Rb(p, 160, 2), [t_('It climbs 6.5 cm along the 30\u00b0 ramp, so the height gained is')])
ink_line(p, Rb(p, 160, 3), [t_('h = 0.065 \u00d7 sin 30\u00b0 = 0.0325 m, and  \u0394E'), sub('grav'), t_(' = 0.035 \u00d7 9.81 \u00d7 0.0325 = 0.011 J.')])
ink_line(p, Rb(p, 160, 4), [t_('Energy conservation:  E'), sub('k'), t_(' = \u0394E'), sub('grav'), t_(' + work done against friction (W = F'), sub('f'), t_(' d)')])
ink_line(p, Rb(p, 160, 5), [t_('0.44 = 0.011 + F'), sub('f'), t_(' \u00d7 0.065')])
ink_line(p, Rb(p, 160, 6), [t_('F'), sub('f'), t_(' = (0.44 \u2212 0.011) \u00f7 0.065 = 6.6 N')])
light_line(p, Rb(p, 160, 7), 'check via N2: a = v\u00b2/2s = 192 m s\u207b\u00b2; F_res = ma = 6.7 N; minus mg sin 30\u00b0 = 0.2 N \u2192 6.5 N \u2713')
tail_value(p, T(p, 0), [t_('6.6 N')])

# ---- p24 / Q19(a) (4): sag ----
p = 23
ink_line(p, Rb(p, 360, 0), [t_('The distance between the pylons: a longer span lets the cable hang further')])
ink_line(p, Rb(p, 360, 1), [t_('and the sag grows. (A heavier cable, e.g. with ice, would sag more too.)')])
ink_line(p, Rb(p, 480, 0), [t_('The weight of the half-span of cable is supported by the tensions at the')])
ink_line(p, Rb(p, 480, 1), [t_('two pylons, so vertically:  Mg = 2T sin \u03b8.')])
ink_line(p, Rb(p, 480, 2), [t_('Mg is fixed (same cable), so the product T sin \u03b8 must stay constant.')])
ink_line(p, Rb(p, 480, 3), [t_('A bigger sag means the cable leaves the pylon at a steeper angle: \u03b8 increases.')])
ink_line(p, Rb(p, 480, 4), [t_('With T sin \u03b8 constant while sin \u03b8 gets bigger, T itself must decrease.')])

# ---- p25 / Q19(b)(i) (2): Young modulus from graph ----
p = 24
ink_line(p, Rb(p, 500, 0), [t_('On the straight part of the steel graph, a stress of 100 MPa gives a strain')])
ink_line(p, Rb(p, 500, 1), [t_('of 0.0006 (see guides on the graph).')])
ink_line(p, Rb(p, 500, 2), [t_('E = stress/strain = 100 \u00d7 10'), sup('6'), t_(' \u00f7 0.0006 = 1.7 \u00d7 10'), sup('11'), t_(' Pa')])
ink_line(p, Rb(p, 500, 3), [t_('\u2248 2 \u00d7 10'), sup('11'), t_(' Pa, as required.')])
light_line(p, 618, 'accepted range 1.5\u20131.8 \u00d7 10\u00b9\u00b9 Pa.')
# graph-reading guides: dashed lines from (0.0006, 100 MPa) to both axes + point
pg = doc[p]
gx = 165.9 + 56.68 * (0.0006 / 0.005)
gy = 400.3 - 0.2834 * 100
pg.draw_line((gx, 400.3), (gx, gy), color=LIGHT, width=0.8, dashes='[2 2] 0')
pg.draw_line((165.9, gy), (gx, gy), color=LIGHT, width=0.8, dashes='[2 2] 0')
pg.draw_circle((gx, gy), 1.3, color=None, fill=INK)
pg.insert_text((166, 430), '0.0006', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p26 / Q19(b)(ii)(iii) (5): stress + steel core comment ----
p = 25
ink_line(p, Rb(p, 165, 0), [t_('Each metre of cable pulls with 0.62 N, so the tension in a 270 m span is')])
ink_line(p, Rb(p, 165, 1), [t_('F = 0.62 \u00d7 270 = 167 N.')])
ink_line(p, Rb(p, 165, 2), [t_('\u03c3 = F/A = 167 \u00f7 (2.3 \u00d7 10'), sup('\u22126'), t_(') = 7.3 \u00d7 10'), sup('7'), t_(' Pa = 73 MPa')])
ink_line(p, Rb(p, 165, 3), [t_('\u2248 70 MPa, as required.')])
ink_line(p, Rb(p, 370, 0), [t_('Both steel and aluminium strands carry the same stress, 73 MPa from (b)(ii).')])
ink_line(p, Rb(p, 370, 1), [t_('From the graphs, steel at 73 MPa strains only about 5 \u00d7 10'), sup('\u22124'), t_(', so a steel')])
ink_line(p, Rb(p, 370, 2), [t_('strand would extend  \u0394e = 5 \u00d7 10'), sup('\u22124'), t_(' \u00d7 270 \u2248 0.14 m.')])
ink_line(p, Rb(p, 370, 3), [t_('The aluminium strands are given as extending 0.95 m \u2014 strain 0.95/270 =')])
ink_line(p, Rb(p, 370, 4), [t_('3.5 \u00d7 10'), sup('\u22123'), t_(', about 7 \u00d7 the steel strain for the same stress.')])
ink_line(p, Rb(p, 370, 5), [t_('So aluminium on its own (a good conductor, but stretchy) would let the')])
ink_line(p, Rb(p, 370, 6), [t_('cable sag far too much; the stiff steel core limits the total extension,')])
ink_line(p, Rb(p, 370, 7), [t_('keeping the sag small and the ground clearance safe.')])

# =====================================================================
# font subsetting + save
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('width overflows:', CHECKS if CHECKS else 'none')
print('saved', OUT)
import os
print('size:', os.path.getsize(OUT))
