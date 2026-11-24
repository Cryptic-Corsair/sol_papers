"""
WPH11/01 January 2023 - solved paper generator.
Layer: original vector QP pages (P71864A, official Pearson print, reseller
corner stamp covered) + LXGW WenKai 'ink' aligned to the printed answer grid.
Quality standard (same as Jan 2022):
  * coherent, linked worked solutions (principle -> equation -> substitution -> result with unit)
  * explicit cross-part links ("with E from (b)(i)", "T from (b)(i)")
  * light-blue lines = MS alternatives / accepted ranges / examiner notes
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q13(b)(i) weight W and the force from the step added to the stone diagram,
      Q14(b)(i) gradient triangle on the stress-strain graph with the 4.2 reading,
      Q15(b)(i) vertical component T sin 14 = 68 N constructed on the spring diagram.
Space policy: answers are never shortened; every part fits its printed space,
with light notes in the spare rows where needed.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2023-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2023-jan-solved.pdf'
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

# =====================================================================
# SECTION A - crosses + side reasons (MS pages 6-7)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [182.5, 206.5, 230.5, 254.5], 2,
     ['power = energy \u00f7 time \u2014 no',
      'direction: the only scalar;',
      'displacement, moment and',
      'weight are all vectors.']),
    (1, 60.6, [338.5, 362.5, 386.5, 410.5], 0,
     ['g is defined as the weight',
      'per unit mass \u2014 W \u00f7 m;',
      'not an acceleration per unit',
      'mass or per unit weight.']),
    (2, 65.1, [350.5, 386.5, 422.5, 458.5], 1,
     ['energy stored is \u00bdF\u0394x, not',
      'F\u0394x; the ball leaves the',
      'spring with K.E. + m g \u0394x',
      'of g.p.e. together \u2192 B.']),
    (3, 60.6, [146.5, 170.5, 194.5, 218.5], 3,
     ['s = \u00bdt\u00b2 is only valid if',
      'weight is the only force:',
      'air resistance and upthrust',
      'must be negligible \u2192 D.']),
    (3, 60.6, [506.5, 542.5, 566.5, 590.5], 2,
     ['uniform acceleration: use',
      'the average velocity,',
      '(35+50)/2, for 5 s \u2014 no g',
      'in horizontal motion \u2192 C.']),
    (4, 65.1, [662.5, 686.5, 710.5, 734.5], 1,
     ['a drifting bubble has U > W,',
      'so net vertical is (U \u2212 W) up:',
      'F is the vector sum of P and',
      '(U \u2212 W) upwards \u2192 B.']),
    (5, 60.6, [554.5, 578.5, 602.5, 626.5], 1,
     ['only gravity acts, so the',
      'acceleration is constant and',
      'downwards: one flat line',
      'below the zero axis \u2192 B.']),
    (6, 65.1, [146.5, 182.5, 218.5, 254.5], 1,
     ['t = E \u00f7 P = m g \u0394h \u00f7 P =',
      '50000 \u00d7 9.81 \u00d7 25 \u00f7',
      '700000 \u2192 B.']),
    (6, 65.1, [410.5, 434.5, 458.5, 482.5], 1,
     ['E = FL \u00f7 (A \u0394x): she must',
      'measure the diameter (for A)',
      'and the original length L;',
      'the mass is irrelevant \u2192 B.']),
    (7, 60.6, [110.5, 134.5, 158.5, 182.5], 1,
     ['an N3 pair: same type of',
      'force, equal size, opposite',
      'sense, acting on two',
      'different bodies \u2192 B.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 7-14)
# =====================================================================

# ---- p9 / Q11 (3): stone projected horizontally ----
p = 8
ink_line(p, Rb(p, 432.2, 0), [t_('Vertical (down positive): the stone drops 12 m from rest, so')])
ink_line(p, Rb(p, 432.2, 1), [t_('12 = '), HALF, t_(' g t'), sup('2'), t_('   \u2192   t = '), rt('2 \u00d7 12 \u00f7 9.81'), t_(' = 1.56 s')])
ink_line(p, Rb(p, 432.2, 2), [t_('The horizontal velocity is unchanged (no air resistance): 3.8 m s'), sup('\u22121'), t_(' for')])
ink_line(p, Rb(p, 432.2, 3), [t_('the whole flight, so the horizontal distance is')])
ink_line(p, Rb(p, 432.2, 4), [t_('s = u t = 3.8 \u00d7 1.56')])
ink_line(p, Rb(p, 432.2, 5), [t_('s = 5.9 m')])
light_line(p, Rb(p, 432.2, 6), 'Range 5.8\u20136.0 m accepted (t rounded to 1.5\u20131.6 s).')
tail_value(p, T_(p, 0), [t_('5.9 m')])

# ---- p10 / Q12 (6): falling-ball viscosity ----
p = 9
ink_line(p, Rb(p, 247.1, 0), [t_('At terminal velocity the drag equals the weight minus the upthrust, so she')])
ink_line(p, Rb(p, 247.1, 1), [t_('needs the weight of the ball and the upthrust on it.')])
ink_line(p, Rb(p, 247.1, 2), [t_('The balance gives the mass m of the ball:  weight W = m g.')])
ink_line(p, Rb(p, 247.1, 3), [t_('The calliper gives the diameter d, so the radius is r = d \u00f7 2 and the')])
ink_line(p, Rb(p, 247.1, 4), [t_('volume of the spherical ball is  V = '), fr([t_('4')], [t_('3')]), t_(' \u03c0 r'), sup('3')])
ink_line(p, Rb(p, 247.1, 5), [t_('Upthrust = weight of liquid displaced (the ball is fully submerged), so')])
ink_line(p, Rb(p, 247.1, 6), [t_('U = \u03c1'), sub('liquid'), t_(' V g \u2014 the density is known and g = 9.81 N kg'), sup('\u22121')])
ink_line(p, Rb(p, 247.1, 7), [t_('Drag force:  D = W \u2212 U = m g \u2212 \u03c1'), sub('liquid'), t_(' V g, all from her measurements.')])
light_line(p, Rb(p, 247.1, 8), 'The balance may be set to read newtons directly for the weight.')
ink_line(p, Rb(p, 638.6, 0), [t_('Laminar flow around a sphere: Stokes\u2019 law applies,  F = 6 \u03c0 \u03b7 r v')])
ink_line(p, Rb(p, 638.6, 1), [t_('\u03b7 = F \u00f7 (6 \u03c0 r v) = 1.1 \u00d7 10'), sup('\u22122'), t_(' \u00f7 (6\u03c0 \u00d7 0.50 \u00d7 10'), sup('\u22122'), t_(' \u00d7 5.4 \u00d7 10'), sup('\u22124'), t_(')')])
ink_line(p, Rb(p, 638.6, 2), [t_('\u03b7 = 1.1 \u00d7 10'), sup('\u22122'), t_(' \u00f7 5.1 \u00d7 10'), sup('\u22125'), t_(' = 216 Pa s')])
ink_line(p, Rb(p, 638.6, 3), [t_('\u03b7 \u2248 2.2 \u00d7 10'), sup('2'), t_(' Pa s')])
tail_value(p, T_(p, 0), [t_('2.2 \u00d7 10'), sup('2'), t_(' Pa s')])

# ---- p12 / Q13 (8): stone on a step ----
p = 11
ink_line(p, Rb(p, 371.8, 0), [t_('Equilibrium: the resultant (net) force on the body is zero, and the')])
ink_line(p, Rb(p, 371.8, 1), [t_('resultant turning moment about any point is also zero.')])
ink_line(p, Rb(p, 550.7, 0), [t_('The point through which the weight of the body may be taken to act.')])
p = 12
ink_line(p, Rb(p, 591.9, 0), [t_('Take moments about the edge of the step (the pivot). The centre of gravity')])
ink_line(p, Rb(p, 591.9, 1), [t_('is 0.50 \u2212 0.45 = 0.05 m beyond the edge, so the weight tips the stone with')])
ink_line(p, Rb(p, 591.9, 2), [t_('415 \u00d7 0.05 = 20.8 N m')])
ink_line(p, Rb(p, 591.9, 3), [t_('P acts 0.90 \u2212 0.50 = 0.40 m from the edge on the other side. Equilibrium:')])
ink_line(p, Rb(p, 591.9, 4), [t_('P \u00d7 0.40 = 415 \u00d7 0.05   \u2192   P = 20.8 \u00f7 0.40 = 51.9 N')])
tail_value(p, T_(p, 0), [t_('52 N')])
# diagram ink: W at the centre of gravity + upward force from the step between CoG and P
pg = doc[p]
arrow(pg, 287.4, 193, 287.4, 238, INK, 1.2)
note(pg, 293, 248, 'W', color=INK)
arrow(pg, 270, 200.6, 270, 172, INK, 1.2)
note(pg, 192, 170, 'force from step', color=INK)

# ---- p14-15 / Q14 (7): compressive Young modulus ----
p = 13
ink_line(p, Rb(p, 264.0, 0), [t_('Elastic deformation: the rod returns to its original shape and length when')])
ink_line(p, Rb(p, 264.0, 1), [t_('the compressive force (stress) is removed.')])
p = 14
ink_line(p, Rb(p, 115.3, 0), [t_('The Young modulus is the gradient of the straight-line graph.')])
ink_line(p, Rb(p, 115.3, 1), [t_('Reading the marked triangle: stress 4.2 \u00d7 10'), sup('8'), t_(' Pa at strain 2.0 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 115.3, 2), [t_('E = \u03c3 \u00f7 \u03b5 = 4.2 \u00d7 10'), sup('8'), t_(' \u00f7 2.0 \u00d7 10'), sup('\u22123'), t_(' = 2.1 \u00d7 10'), sup('11'), t_(' Pa')])
ink_line(p, Rb(p, 115.3, 3), [t_('E \u2248 2 \u00d7 10'), sup('11'), t_(' Pa, as stated.')])
ink_line(p, Rb(p, 343.9, 0), [t_('Stress under the working force:  \u03c3 = F \u00f7 A = 9.5 \u00d7 10'), sup('5'), t_(' \u00f7 4.8 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 343.9, 1), [t_('\u03c3 = 1.98 \u00d7 10'), sup('8'), t_(' Pa')])
ink_line(p, Rb(p, 343.9, 2), [t_('Strain this produces (with E = 2.1 \u00d7 10'), sup('11'), t_(' Pa from (b)(i)):')])
ink_line(p, Rb(p, 343.9, 3), [t_('\u03b5 = \u03c3 \u00f7 E = 1.98 \u00d7 10'), sup('8'), t_(' \u00f7 2.1 \u00d7 10'), sup('11'), t_(' = 9.4 \u00d7 10'), sup('\u22124')])
ink_line(p, Rb(p, 343.9, 4), [t_('Compression:  \u0394x = \u03b5 x = 9.4 \u00d7 10'), sup('\u22124'), t_(' \u00d7 0.84 = 7.9 \u00d7 10'), sup('\u22124'), t_(' m')])
ink_line(p, Rb(p, 343.9, 5), [t_('\u0394x = 0.79 mm')])
ink_line(p, Rb(p, 343.9, 6), [t_('The part must not compress more than 0.60 mm, but 0.79 mm > 0.60 mm:')])
ink_line(p, Rb(p, 343.9, 7), [t_('the metal is not suitable for the part.')])
light_line(p, Rb(p, 343.9, 7) + 28.2, 'e.c.f.: E = 2.0 \u00d7 10\u00b9\u00b9 Pa gives \u0394x = 0.83 mm.')
# graph ink: gradient triangle with the 4.2 x 10^8 Pa reading (graph is printed on the previous page)
pg = doc[13]
dash(pg, 434.6, 472.2, 434.6, 712.3)
dash(pg, 207, 472.2, 434.6, 472.2)
note(pg, 213, 466, '\u03c3 = 4.2 \u00d7 10\u2078 Pa', color=LIGHT)

# ---- p16-18 / Q15 (14): gymnast on a trampoline ----
p = 15
ink_line(p, Rb(p, 380.6, 0), [t_('The trampoline\u2019s push is greatest at the bottom of the bounce \u2014 that is')])
ink_line(p, Rb(p, 380.6, 1), [t_('where her upward acceleration reaches its maximum of 14.2 m s'), sup('\u22122'), t_('.')])
ink_line(p, Rb(p, 380.6, 2), [t_('Weight:  W = m g = 58 \u00d7 9.81 = 569 N')])
ink_line(p, Rb(p, 380.6, 3), [t_('Resultant force (up positive):  \u03a3F = P \u2212 W;   Newton\u2019s 2nd law:  \u03a3F = m a')])
ink_line(p, Rb(p, 380.6, 4), [t_('P \u2212 W = m a   \u2192   P = m(a + g)')])
ink_line(p, Rb(p, 380.6, 5), [t_('P = 58 \u00d7 (14.2 + 9.81) = 58 \u00d7 24.01')])
ink_line(p, Rb(p, 380.6, 6), [t_('P = 1393 N \u2248 1.4 \u00d7 10'), sup('3'), t_(' N')])
tail_value(p, T_(p, 0), [t_('1.4 \u00d7 10'), sup('3'), t_(' N')])
p = 16
ink_line(p, Rb(p, 384.8, 0), [t_('Only the vertical component of the tension supports the load (marked on')])
ink_line(p, Rb(p, 384.8, 1), [t_('the diagram):  T sin 14\u00b0 = 68 N')])
ink_line(p, Rb(p, 384.8, 2), [t_('T = 68 \u00f7 sin 14\u00b0 = 68 \u00f7 0.2419')])
ink_line(p, Rb(p, 384.8, 3), [t_('T = 281 N \u2248 300 N, as stated.')])
ink_line(p, Rb(p, 559.4, 0), [t_('Hooke\u2019s law for the spring:  F = k \u0394x, with T = 281 N from (b)(i)')])
ink_line(p, Rb(p, 559.4, 1), [t_('k = 281 \u00f7 4.6 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 559.4, 2), [t_('k = 6.1 \u00d7 10'), sup('3'), t_(' N m'), sup('\u22121')])
tail_value(p, T_(p, 0), [t_('6.1 \u00d7 10'), sup('3'), t_(' N m'), sup('\u22121')])
# diagram ink: vertical component of the tension constructed on the spring
pg = doc[p]
dash(pg, 355.3, 224.2, 416, 224.2)
arrow(pg, 409.9, 224.2, 409.9, 201, INK, 1.0, 5)
note(pg, 416, 219, 'T sin 14\u00b0 = 68 N', color=INK)
p = 17
ink_line(p, Rb(p, 202.8, 0), [t_('While she is in contact with the trampoline, two forces act on the gymnast:')])
ink_line(p, Rb(p, 202.8, 1), [t_('her weight W, vertically downwards, and the normal contact force N from')])
ink_line(p, Rb(p, 202.8, 2), [t_('the trampoline bed, vertically upwards (air resistance is ignored).')])
ink_line(p, Rb(p, 202.8, 3), [t_('N depends on how far the bed and its springs are stretched: it is zero at')])
ink_line(p, Rb(p, 202.8, 4), [t_('the moment she lands, grows as she descends, is greatest at the bottom of')])
ink_line(p, Rb(p, 202.8, 5), [t_('the bounce, then falls back to zero as she leaves the bed.')])
ink_line(p, Rb(p, 202.8, 6), [t_('Her acceleration follows the resultant force, and the resultant is the')])
ink_line(p, Rb(p, 202.8, 7), [t_('difference between the two:  \u03a3F = N \u2212 W.')])
ink_line(p, Rb(p, 202.8, 8), [t_('On the way down, at first N < W, so \u03a3F is downwards (her downward')])
ink_line(p, Rb(p, 202.8, 9), [t_('motion still speeds up); once N > W the resultant is upwards and she')])
ink_line(p, Rb(p, 202.8, 10), [t_('decelerates, with the greatest upward acceleration \u2014 14.2 m s'), sup('\u22122'), t_(' \u2014')])
ink_line(p, Rb(p, 202.8, 11), [t_('where N is greatest, at the bottom. On the way up the pattern reverses.')])

# ---- p20-21 / Q16 (10): separating spaceship modules ----
p = 19
ink_line(p, Rb(p, 602.3, 0), [t_('No external horizontal force acts, so horizontal momentum is conserved:')])
ink_line(p, Rb(p, 602.3, 1), [t_('total momentum before separation = total momentum after = 0.')])
ink_line(p, Rb(p, 602.3, 2), [t_('Taking towards O (left) as positive, O carries 1350 \u00d7 0.82 = 1107 N s and')])
ink_line(p, Rb(p, 602.3, 3), [t_('S carries 2100 \u00d7 0.58 = 1218 N s the opposite way (\u22121218 N s).')])
ink_line(p, Rb(p, 602.3, 4), [t_('1107 \u2212 1218 + 2950 v = 0   \u2192   v = 111 \u00f7 2950')])
ink_line(p, Rb(p, 602.3, 5), [t_('v = 0.038 m s'), sup('\u22121'), t_(' \u2248 0.04 m s'), sup('\u22121'), t_(', drifting towards O')])
# two printed tails share one row ('Magnitude of v = ...' and 'Direction of v = ...'),
# so both values are placed explicitly (tail_value would grab the last '=' on the row)
draw_seg(doc[p], 230.4, T_(p, 0) - 1.5, [t_('0.04 m s'), sup('\u22121')], 11.5, INK)
draw_seg(doc[p], 440, T_(p, 1) - 1.5, [t_('towards O (left)')], 11.5, INK)
p = 20
ink_line(p, Rb(p, 188.8, 0), [t_('Newton\u2019s second law: to change the momentum of the hot gases, the rocket')])
ink_line(p, Rb(p, 188.8, 1), [t_('motor must exert a force on them, ejecting them backwards.')])
ink_line(p, Rb(p, 188.8, 2), [t_('Newton\u2019s third law: the gases exert an equal force in the opposite direction')])
ink_line(p, Rb(p, 188.8, 3), [t_('back on the motor \u2014 so on the descent module.')])
ink_line(p, Rb(p, 188.8, 4), [t_('The module now has a resultant force on it, so by Newton\u2019s second law it')])
ink_line(p, Rb(p, 188.8, 5), [t_('accelerates: its velocity changes.')])
ink_line(p, Rb(p, 457.8, 0), [t_('The module\u2019s velocity changes by 0.58 m s'), sup('\u22121'), t_(' in 5.0 s, so')])
ink_line(p, Rb(p, 457.8, 1), [t_('a = \u0394v \u00f7 \u0394t = 0.58 \u00f7 5.0 = 0.116 m s'), sup('\u22122')])
ink_line(p, Rb(p, 457.8, 2), [t_('Resultant force on the module:  F = m a = 2950 \u00d7 0.116 = 342 N')])
ink_line(p, Rb(p, 457.8, 3), [t_('The force on the gas is the Newton\u2019s-third-law partner of this force:')])
tail_value(p, T_(p, 0), [t_('3.4 \u00d7 10'), sup('2'), t_(' N')])

# ---- p22-23 / Q17 (10): High Striker ----
p = 21
ink_line(p, Rb(p, 431.8, 0), [t_('The hammer head is not in free fall: the person swings it, exerting a')])
ink_line(p, Rb(p, 431.8, 1), [t_('force on it throughout the downward stroke.')])
ink_line(p, Rb(p, 431.8, 2), [t_('That force does work on the head, transferring extra energy to it from')])
ink_line(p, Rb(p, 431.8, 3), [t_('the person\u2019s muscles.')])
ink_line(p, Rb(p, 431.8, 4), [t_('So K.E. gained = g.p.e. lost + work done by the person,')])
ink_line(p, Rb(p, 431.8, 5), [t_('which makes the kinetic energy greater than the g.p.e. change.')])
p = 22
ink_line(p, Rb(p, 226.8, 0), [t_('Work done on the hammer head (force \u00d7 distance moved):')])
ink_line(p, Rb(p, 226.8, 1), [t_('\u0394W = F \u0394s = 58 \u00d7 1.2 = 69.6 J')])
ink_line(p, Rb(p, 226.8, 2), [t_('Only 4.0% of this reaches the cylinder:  \u0394E'), sub('useful'), t_(' = 0.040 \u00d7 69.6 = 2.78 J')])
ink_line(p, Rb(p, 226.8, 3), [t_('That useful energy is stored as g.p.e. of the cylinder:  \u0394E = m g \u0394h')])
ink_line(p, Rb(p, 226.8, 4), [t_('2.78 = 0.15 \u00d7 9.81 \u00d7 \u0394h = 1.47 \u00d7 \u0394h')])
ink_line(p, Rb(p, 226.8, 5), [t_('\u0394h = 2.78 \u00f7 1.47 = 1.9 m')])
ink_line(p, Rb(p, 226.8, 6), [t_('The bell needs a rise of 2.7 m, but the energy only lifts it 1.9 m:')])
ink_line(p, Rb(p, 226.8, 7), [t_('1.9 m < 2.7 m, so the cylinder does not hit the bell (about 0.8 m short).')])
light_line(p, Rb(p, 226.8, 8), 'Check: reaching the bell needs 0.15 \u00d7 9.81 \u00d7 2.7 = 4.0 J \u2014 more than the 2.8 J supplied.')
ink_line(p, Rb(p, 584.5, 0), [t_('K.E. = '), HALF, t_(' m v'), sup('2'), t_(', so doubling v multiplies the kinetic energy by 2'), sup('2'), t_(' = 4,')])
ink_line(p, Rb(p, 584.5, 1), [t_('not by 2.')])
ink_line(p, Rb(p, 584.5, 2), [t_('Four times the useful energy raises the cylinder four times as far')])
ink_line(p, Rb(p, 584.5, 3), [t_('\u2248 4 \u00d7 1.9 m \u2014 the height gained does not simply double.')])

# ---- p24-25 / Q18 (12): object falling to the seabed ----
p = 23
ink_line(p, Rb(p, 212.8, 0), [t_('At terminal velocity the acceleration is zero, so the forces balance:')])
ink_line(p, Rb(p, 212.8, 1), [t_('drag = weight \u2212 upthrust.')])
ink_line(p, Rb(p, 212.8, 2), [t_('Upthrust = weight of seawater displaced:  U = \u03c1 V g = 1.03 \u00d7 10'), sup('3'), t_(' \u00d7 1.60 \u00d7 10'), sup('\u22122'), t_(' \u00d7 9.81')])
ink_line(p, Rb(p, 212.8, 3), [t_('U = 162 N')])
ink_line(p, Rb(p, 212.8, 4), [t_('Weight of the object:  W = m g = 35 \u00d7 9.81 = 343 N')])
ink_line(p, Rb(p, 212.8, 5), [t_('D = W \u2212 U = 343 \u2212 162 = 181 N \u2248 1.8 \u00d7 10'), sup('2'), t_(' N \u2248 200 N, as stated.')])
ink_line(p, Rb(p, 637.3, 0), [t_('At terminal velocity the drag is the value found above:  D = 181 N')])
ink_line(p, Rb(p, 637.3, 1), [t_('D = k v'), sup('2'), t_('   \u2192   181 = 2.2 \u00d7 v'), sup('2')])
ink_line(p, Rb(p, 637.3, 2), [t_('v = '), rt('181 \u00f7 2.2'), t_(' = '), rt('82.3')])
ink_line(p, Rb(p, 637.3, 3), [t_('v = 9.1 m s'), sup('\u22121')])
tail_value(p, T_(p, 0), [t_('9.1 m s'), sup('\u22121')])
p = 24
ink_line(p, Rb(p, 126.9, 0), [t_('Stokes\u2019 law holds for a small sphere: this object is large and irregular,')])
ink_line(p, Rb(p, 126.9, 1), [t_('and probably not spherical.')])
ink_line(p, Rb(p, 126.9, 2), [t_('The law also assumes laminar flow: a body this size falling through')])
ink_line(p, Rb(p, 126.9, 3), [t_('seawater leaves a turbulent wake, so the flow around it is not laminar.')])
ink_line(p, Rb(p, 543.6, 0), [t_('Three forces act on the bag and object: upthrust (up), weight (down) and')])
ink_line(p, Rb(p, 543.6, 1), [t_('drag (down, against the motion). Upthrust and weight are fixed.')])
ink_line(p, Rb(p, 543.6, 2), [t_('Drag grows with speed, so the resultant U \u2212 W \u2212 D \u2014 and with it the')])
ink_line(p, Rb(p, 543.6, 3), [t_('upward acceleration \u2014 shrinks as they move faster and faster.')])
ink_line(p, Rb(p, 543.6, 4), [t_('Once D has grown until D + W = U, the resultant is zero: acceleration')])
ink_line(p, Rb(p, 543.6, 5), [t_('is zero and the speed stops increasing \u2014 its maximum value.')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
