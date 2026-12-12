"""
WPH11/01 January 2020 — solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Jan 2020),
    with the scheme's points linked using because / so / and
  * no invented explanations; light-blue lines quote the MS allow / accept /
    ecf notes
  * selective diagram ink where the MS awards it:
      Q11    l against t-squared sketch through the origin (the MS answer),
      Q13(b) R against x graph, gradient positive, 1/2 W to W over l/2,
      Q19(a) free-body diagram, U and T up and W down (MS 19(a))
Space policy: answers fit the printed rows; unused rows stay empty.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)

def W(seg, size):
    """width of a segment list at base size"""
    w = 0.0
    for k, s in seg:
        if k == 't':
            w += F.text_length(s, size)
        elif k == 'sup' or k == 'sub':
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('√', size) + F.text_length(s, size)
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
            r = F.text_length('√', size)
            page.insert_text((x, base), '√', fontsize=size, fontname=fname, fontfile=ffile, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x, base), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, size)
        elif k == 'frac':
            num, den = s
            nw, dw = W(num, 8.6), W(den, 8.6)
            bw = max(nw, dw)
            nx = x + (bw - nw) / 2
            dx = x + (bw - dw) / 2
            draw_seg(page, nx, base - 6.6, num, 8.6, color, fname, ffile)
            draw_seg(page, dx, base + 5.4, den, 8.6, color, fname, ffile)
            page.draw_line((x - 1.5, base - 2.6), (x + bw + 1.5, base - 2.6), color=color, width=1.0)
            x += bw + 7
    return x

# ---------- ink helpers ----------
CHECKS = []
def ink_line(pno, row_y, segs, size=11.5, x=47):
    page = doc[pno]
    if x + W(segs, size) > 551:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    base = row_y - 2.2
    draw_seg(page, x, base, segs, size, INK)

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
    """write the final value after the printed '=' on the tail line"""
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
    """answer rows (x<60) and tails (x>=60), as baseline origins"""
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if len(s['text']) >= 8 and s['text'].count('.') / len(s['text']) > 0.8:
                    (tails if s['bbox'][0] >= 60 else rows).append(s['origin'][1])
    return sorted(rows), sorted(tails)

ROWS, TAILS = {}, {}
for p in range(len(doc)):
    r, t = rows_of(p)
    if r: ROWS[p] = r
    if t: TAILS[p] = t

R = lambda pno, i: ROWS[pno][i]
T = lambda pno, i: TAILS[pno][i]

def Rb(pno, y0, i=0):
    """i-th dotted row of the answer block on page pno starting at y >= y0."""
    ys = [y for y in ROWS.get(pno, []) if y >= y0]
    return ys[i]

# =====================================================================
# SECTION A — crosses and reasons (MS: "X is not the correct answer as ...")
# =====================================================================
MCQ = [
    # (page_idx, box_y, answer_index, reason lines)
    (1, [195.8, 219.8, 243.8, 267.8], 2,
     ['kg m\u00b2 s\u207b\u00b3 is the watt, so C,',
      'since A is kg m s\u207b\u00b2, B is',
      'kg m s\u207b\u00b9 and D is kg m\u00b2 s\u207b\u00b2']),
    (1, [363.8, 387.8, 411.8, 435.8], 1,
     ['field strength is the force',
      'per unit mass, so B, since C',
      'is the gravitational force and',
      'D is gravitational potential']),
    (2, [351.9, 375.9, 399.9, 423.9], 1,
     ['the magnitude is unchanged,',
      'so \u0394v runs from the tip of',
      'the before arrow to the tip',
      'of the after arrow, right']),
    (3, [123.8, 147.8, 171.8, 195.8], 3,
     ['when moving up, the weight',
      'and the drag both act down,',
      'so the resultant is not zero',
      'and mg + F = ma gives D']),
    (3, [459.8, 483.8, 507.8, 531.8], 3,
     ['P returns to the start, so at',
      'P the displacement is zero,',
      'and Q ends 4 m away, so the',
      'greatest separation is at D']),
    (4, [147.8, 195.8, 243.8, 291.8], 0,
     ['\u0394v = \u22125 \u2212 7 = \u221212 m s\u207b\u00b9, so',
      't = 12 \u00f7 300 = 0.04 s, which',
      'is A, since B uses 2 m s\u207b\u00b9 and',
      'C gives a negative time']),
    (4, [459.9, 483.9, 507.9, 531.9], 3,
     ['the forces of X on Y and Y on',
      'X are equal (N3), and the',
      'force of Y on X opposes the',
      'velocity of X, so D']),
    (5, [123.8, 171.8, 219.8, 267.8], 3,
     ['useful output = 350 \u00d7 25 J,',
      'so input = output \u00f7 0.68, D,',
      'since dividing by 68 gives',
      'units of J\u207b\u00b9 and 68 is not 68%']),
    (5, [567.8, 591.8, 615.8, 639.8], 2, None),  # Q9: one-line reason under the table, added below
    (6, [255.8, 279.8, 303.8, 327.9], 0,
     ['as v grows the drag grows,',
      'so the resultant force falls',
      'and the acceleration falls,',
      'while the weight is constant,',
      'which gives A']),
]
for pno, ys, idx, reason in MCQ:
    cross(doc[pno], 61.8 if pno != 2 else 66.0, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)
doc[5].insert_text((47, 661.5), 'R is the limit of proportionality, Q the elastic limit and P the yield point.',
                   fontsize=9.3, fontname='wkR', fontfile=REG, color=INK)

# =====================================================================
# SECTION B — written into the printed answer spaces (MS pages 7-17)
# =====================================================================
t = lambda s: ('t', s)
sup = lambda s: ('sup', s)
sub = lambda s: ('sub', s)
rt = lambda s: ('root', s)
fr = lambda n, d: ('frac', (n, d))
MS1 = ('t', ' m s' + '\u2212' + '1')

# ---- p8 / Q11 (5) ----
# MS: s = ut + 1/2 at^2 with u = 0; labelled axes giving a straight line
# through the origin; time in s and distance in m; straight line through
# origin; correct method to determine g
p = 7
ink_line(p, R(p, 0), [t('measure the length l of each fall with the ruler (l in m) and the time t')])
ink_line(p, R(p, 1), [t('of each fall with the timer (t in s), repeated for a range of values of l')])
ink_line(p, R(p, 2), [t('the ball falls from rest, so s = ut + \u00bdat\u00b2 with u = 0 gives l = \u00bdgt\u00b2')])
ink_line(p, R(p, 3), [t('plot l / m against t\u00b2 / s\u00b2 (see sketch), a straight line through the origin')])
ink_line(p, R(p, 4), [t('the gradient of this line is g \u00f7 2, so g = 2 \u00d7 the gradient of the graph')])
# sketch: straight line through origin on the printed axes + axis labels
pg = doc[p]
pg.draw_line((236.9, 470.0), (348, 384), color=INK, width=1.4)
pg.insert_text((196, 375), 'l / m', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
pg.insert_text((324, 487), 't\u00b2 / s\u00b2', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)

# ---- p9 / Q12 (6) ----
# MS 12(a): laminar/non-turbulent flow (or slow moving sphere)
# MS 12(b): W = mg, W = U + D, F = 6 pi r eta v, compare D with F, conclusion
p = 8
ink_line(p, R(p, 0), [t('the flow of the fluid past the sphere must be laminar (non-turbulent)')])
ink_line(p, R(p, 1), [t('at terminal velocity the resultant force is zero, so W = U + D and the')])
ink_line(p, R(p, 2), [t('drag is D = W \u2212 U')])
ink_line(p, R(p, 3), [t('W = mg = 9.1 \u00d7 10'), sup('\u22124'), t(' \u00d7 9.81 = 8.9 \u00d7 10'), sup('\u22123'), t(' N')])
ink_line(p, R(p, 4), [t('D = 8.9 \u00d7 10'), sup('\u22123'), t(' \u2212 1.1 \u00d7 10'), sup('\u22123'), t(' = 7.8 \u00d7 10'), sup('\u22123'), t(' N, the drag needed at 0.50'), MS1])
ink_line(p, R(p, 5), [t('Stokes\u2019 law gives F = 6\u03c0r\u03b7v')])
ink_line(p, R(p, 6), [t('F = 6\u03c0 \u00d7 3.0 \u00d7 10'), sup('\u22123'), t(' \u00d7 8.9 \u00d7 10'), sup('\u22124'), t(' \u00d7 0.50 = 2.5 \u00d7 10'), sup('\u22125'), t(' N')])
ink_line(p, R(p, 7), [t('the motion needs 7.8 \u00d7 10'), sup('\u22123'), t(' N of drag, but 2.5 \u00d7 10'), sup('\u22125'), t(' \u2260 7.8 \u00d7 10'), sup('\u22123'), t(',')])
ink_line(p, R(p, 8), [t('so Stokes\u2019 law does not apply and the flow cannot be laminar')])
light_line(p, R(p, 9), 'ecf, W = 9.0 \u00d7 10\u207b\u00b3 N gives D = 7.9 \u00d7 10\u207b\u00b3 N, the same conclusion')

# ---- p10 / Q13(a)(b) ----
# MS 13(a): point at which weight is taken to act
# MS 13(b): graph R against x, gradient positive, starts 1/2 W, stops W at l/2
p = 9
ink_line(p, R(p, 0), [t('the point at which the whole weight of the book may be taken to act')])
pg = doc[p]
pg.draw_line((224.2, 696.7), (344, 640.7), color=INK, width=1.4)
pg.draw_line((217.2, 640.7), (224.2, 640.7), color=INK, width=0.9)
pg.draw_line((217.2, 696.7), (224.2, 696.7), color=INK, width=0.9)
pg.insert_text((205, 644.5), 'W', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
pg.insert_text((192, 700.5), '\u00bdW', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)

# ---- p11 / Q13(c) (2) ----
# MS: centre of gravity not above the shelf (line of action of weight);
# net clockwise moment / no anticlockwise moment to balance
p = 10
ink_line(p, R(p, 0), [t('when x > l \u00f7 2 the centre of gravity of the book is beyond the edge, so')])
ink_line(p, R(p, 1), [t('the line of action of the weight does not pass through the shelf')])
ink_line(p, R(p, 2), [t('there is then a net clockwise moment about the edge, and no')])
ink_line(p, R(p, 3), [t('anticlockwise moment to balance it, so the book topples off')])

# ---- p13 / Q14 (6, starred) ----
# MS indicative content: no change in properties at low stress; energy
# absorbed greater (area under graph greater); stiffer / greater Young
# modulus (steeper graph at high stress); maximum stress greater (stronger)
p = 12
lines14 = [
    [t('at low stress there is no change in the properties, because the glue has')],
    [t('not been released and sample B behaves like the plain concrete')],
    [t('when a crack reaches the capsules they break and release glue, which')],
    [t('glues the faces together and stops the crack spreading')],
    [t('the energy absorbed by the capsule concrete can be greater than for the')],
    [t('plain concrete, because the area under its graph is greater')],
    [t('at greater stress the capsule concrete is stiffer, with a greater Young')],
    [t('modulus, since its graph is steeper at high stress')],
    [t('the maximum stress is greater for the capsule concrete, so it is also')],
    [t('stronger')],
]
for i, segs in enumerate(lines14):
    ink_line(p, R(p, i), segs)

# ---- p14 / Q15(a)(b) ----
# MS 15(a): v^2 = u^2 + 2as with u = 0, v = 3.4 m s-1
# MS 15(b): horizontal 3.4 x sin 70, vertical 3.4 x cos 70
p = 13
ink_line(p, R(p, 0), [t('falling from rest through s = 0.60 m, u = 0, so v\u00b2 = u\u00b2 + 2as gives')])
ink_line(p, R(p, 1), [t('v\u00b2 = 2 \u00d7 9.81 \u00d7 0.60 = 11.8 m\u00b2 s'), sup('\u22122')])
ink_line(p, R(p, 2), [t('v = '), rt('11.8'), t(' = 3.43'), MS1])
ink_line(p, R(p, 3), [t('v = 3.4'), MS1, t(', about 3'), MS1, t(' as required')])
tail_value(p, T(p, 0), [t('3.4 \u00d7 sin 70\u00b0 = 3.2'), MS1])
tail_value(p, T(p, 1), [t('3.4 \u00d7 cos 70\u00b0 = 1.2'), MS1])

# ---- p15 / Q15(c) (4) ----
# MS: v = s/t for the time to the end of the ramp (0.38 s); s = ut - 1/2 gt^2
# for the drop (0.27 m); ball does not bounce; conclusion 0.86 - 0.27 > 0
p = 14
ink_line(p, R(p, 0), [t('after the bounce, v'), sub('h'), t(' = 3.2'), MS1, t(' horizontally and v'), sub('v'), t(' = 1.2'), MS1, t(' up')])
ink_line(p, R(p, 1), [t('time to the end of the ramp,  v = s \u00f7 t gives t = 1.23 \u00f7 3.2 = 0.385 s')])
ink_line(p, R(p, 2), [t('drop in altitude in this time,  s = u t \u2212 \u00bd g t'), sup('2')])
ink_line(p, R(p, 3), [t('s = 1.2 \u00d7 0.385 \u2212 \u00bd \u00d7 9.81 \u00d7 (0.385)'), sup('2')])
ink_line(p, R(p, 4), [t('s = 0.45 \u2212 0.73 = \u22120.28 m, so the ball is 0.28 m lower than at A')])
ink_line(p, R(p, 5), [t('0.86 \u2212 0.28 = 0.58 m > 0, so the ball is still above the ground at the')])
ink_line(p, R(p, 6), [t('end of the ramp and never comes back down onto it, so it does not')])
ink_line(p, R(p, 7), [t('bounce a second time')])

# ---- p16 / Q16(a)(i) (2) ----
# MS: use of measurement and scaling factor, h = 3.4 cm; or s = 1/2 at^2
p = 15
ink_line(p, R(p, 0), [t('the 83 ms is the time from the pop to v = 0 at the top, and by symmetry')])
ink_line(p, R(p, 1), [t('it equals the time to fall from rest through the same height,  h = \u00bdgt'), sup('2')])
tail_value(p, T(p, 0), [t('3.4 cm (0.034 m)')])

# ---- p17 / Q16(a)(ii) (3) + Q16(b) (4) ----
# MS 16(a)(ii): s = ut + 1/2 at^2 with a = -g, u = 0.82 m s-1
# MS 16(b): 14% for the masses, p = mv, momentum conservation, v = -9.2
p = 16
ink_line(p, R(p, 0), [t('take upwards as positive, so a = \u2212g, and at the top v = 0. With')])
ink_line(p, R(p, 1), [t('s = 0.034 m and t = 0.083 s,  s = ut + \u00bdat\u00b2  gives')])
ink_line(p, R(p, 2), [t('0.034 = u \u00d7 0.083 \u2212 \u00bd \u00d7 9.81 \u00d7 (0.083)'), sup('2')])
ink_line(p, R(p, 3), [t('u = '), fr([t('0.034 + \u00bd \u00d7 9.81 \u00d7 (0.083)'), sup('2')], [t('0.083')]), t('  = 0.82'), MS1])
light_line(p, R(p, 4), 'check, u = g t = 9.81 \u00d7 0.083 = 0.81 m s\u207b\u00b9')
tail_value(p, T(p, 0), [t('0.82'), MS1])
ink_line(p, R(p, 5), [t('the 14% gives the masses,  m'), sub('s'), t(' = 0.14 \u00d7 0.11 g = 0.0154 g of steam')])
ink_line(p, R(p, 6), [t('and  m'), sub('k'), t(' = 0.11 \u2212 0.0154 = 0.0946 g for the kernel')])
ink_line(p, R(p, 7), [t('before popping everything is at rest, so p = mv and momentum is')])
ink_line(p, R(p, 8), [t('conserved, giving  0 = m'), sub('k'), t(' \u00d7 1.5 \u2212 m'), sub('s'), t(' \u00d7 v')])
ink_line(p, R(p, 9), [t('v = '), fr([t('0.0946 \u00d7 1.5')], [t('0.0154')]), t(' = 9.2'), MS1, t(', the steam leaving downwards')])
tail_value(p, T(p, 1), [t('9.2'), MS1])

# ---- p18 / Q17(a)(i) (4) ----
# MS: Eel = 1/2 k dx^2 (or 1/2 F dx with F = k dx); elastic PE transferred to
# KE (Eel = Ek); 1/2 mv^2 = 1/2 k dx^2; m and k constant so v is proportional to dx
p = 17
lines17a = [
    [t('pulling the glider back stores elastic energy,  E'), sub('el'), t(' = \u00bdF\u0394x with F = k\u0394x,')],
    [t('so  E'), sub('el'), t(' = \u00bdk\u0394x'), sup('2')],
    [t('on release this elastic energy is transferred into kinetic energy,')],
    [t('E'), sub('el'), t(' = E'), sub('k'), t(',  so  \u00bdmv'), sup('2'), t(' = \u00bdk\u0394x'), sup('2')],
    [t('so v\u00b2 = (k \u00f7 m)\u0394x'), sup('2'), t(' and  v = '), rt('k \u00f7 m'), t(' \u00d7 \u0394x')],
    [t('m and k are constant, so v \u221d \u0394x, a straight line through the origin')],
]
for i, segs in enumerate(lines17a):
    ink_line(p, R(p, i), segs)

# ---- p19 / Q17(a)(ii) (3) + Q17(b) (2) ----
# MS 17(a)(ii): gradient calculated, k = m x gradient^2, k in 22 to 26 N m-1
# MS 17(b): limit of proportionality exceeded, Hooke's law no longer applies
p = 18
ink_line(p, R(p, 0), [t('from the straight part of the graph take two well-separated points,')])
ink_line(p, R(p, 1), [t('(Δx, v) = (0.10, 2.2) and (0.40, 4.8), so the gradient is')])
ink_line(p, R(p, 2), [t('(4.8 \u2212 2.2) \u00f7 (0.40 \u2212 0.10) = 8.7 s'), sup('\u22121')])
ink_line(p, R(p, 3), [t('with v = '), rt('k \u00f7 m'), t(' \u00d7 \u0394x the gradient is '), rt('k \u00f7 m'), t(', so k = m \u00d7 gradient'), sup('2')])
ink_line(p, R(p, 4), [t('k = 0.300 \u00d7 (8.7)'), sup('2'), t(' = 22.6 N m'), sup('\u22121')])
light_line(p, R(p, 5), 'k = 23 N m\u207b\u00b9, values in the range 22 to 26 N m\u207b\u00b9 are accepted')
tail_value(p, T(p, 0), [t('23 N m'), sup('\u22121')])
ink_line(p, Rb(p, 450, 0), [t('beyond \u0394x \u2248 0.5 m the limit of proportionality is exceeded, so the')])
ink_line(p, Rb(p, 450, 1), [t('extension is no longer proportional to the force')])
ink_line(p, Rb(p, 450, 2), [t('the range of Hooke\u2019s law is exceeded, so \u00bdk\u0394x'), sup('2'), t(' no longer gives the')])
ink_line(p, Rb(p, 450, 3), [t('energy stored and the graph curves away from the straight line')])

# ---- p20 / Q18(a) (1) + Q18(b)(i) (3) ----
# MS 18(a): ratio of stress to strain (for a material)
# MS 18(b)(i): mean diameter 0.234 mm, A = pi r^2, A = 4.3e-8 m^2
p = 19
ink_line(p, R(p, 0), [t('the Young modulus of a material is the ratio of stress to strain')])
ink_line(p, Rb(p, 375, 0), [t('mean diameter = \u00bc \u00d7 (0.230 + 0.235 + 0.230 + 0.240) = 0.234 mm')])
ink_line(p, Rb(p, 375, 1), [t('A = \u03c0r\u00b2 = \u03c0 \u00d7 (0.117 \u00d7 10'), sup('\u22123'), t(')'), sup('2')])
ink_line(p, Rb(p, 375, 2), [t('A = 4.3 \u00d7 10'), sup('\u22128'), t(' m'), sup('2')])
tail_value(p, T(p, 0), [t('4.3 \u00d7 10'), sup('\u22128'), t(' m'), sup('2')])

# ---- p21 / Q18(b)(ii) (3) + Q18(b)(iii) (2) ----
# MS 18(b)(ii): W = mg, gradient = m/dx in the Young modulus formula,
# E = gradient x g x x / A = 1.6e11 Pa (ecf)
# MS 18(b)(iii): shorter wire gives greater gradient; Young modulus the same
p = 20
ink_line(p, R(p, 0), [t('the load F = mg, and the graph plots m against \u0394x, so m \u00f7 \u0394x = gradient')])
ink_line(p, R(p, 1), [t('E = stress \u00f7 strain = (F \u00f7 A) \u00f7 (\u0394x \u00f7 x) = gradient \u00d7 g \u00d7 x \u00f7 A')])
ink_line(p, R(p, 2), [t('E = 195 \u00d7 9.81 \u00d7 3.50 \u00f7 4.3 \u00d7 10'), sup('\u22128')])
ink_line(p, R(p, 3), [t('E = 1.56 \u00d7 10'), sup('11'), t(' Pa = 1.6 \u00d7 10'), sup('11'), t(' Pa')])
light_line(p, R(p, 4), 'ecf from (b)(i)')
tail_value(p, T(p, 0), [t('1.6 \u00d7 10'), sup('11'), t(' Pa')])
ink_line(p, R(p, 5), [t('a shorter wire gives a greater gradient, since \u0394x is smaller for the')])
ink_line(p, R(p, 6), [t('same load')])
ink_line(p, R(p, 7), [t('but E = gradient \u00d7 g \u00d7 x \u00f7 A uses the smaller x too, so the Young')])
ink_line(p, R(p, 8), [t('modulus is the same, a property of the material')])

# ---- p22 / Q19(a) (3): free-body diagram ----
# MS: upthrust U upwards, tension T upwards, weight W downwards
p = 21
pg = doc[p]
C = (297.6, 381.6)
pg.draw_circle(C, 2.4, color=None, fill=(0.137, 0.122, 0.125))
def arrow(x0, y0, x1, y1):
    import math
    ang = math.atan2(y1 - y0, x1 - x0)
    pg.draw_line((x0, y0), (x1, y1), color=INK, width=1.5)
    for da in (0.5, -0.5):
        pg.draw_line((x1, y1), (x1 - 7.5 * math.cos(ang + da), y1 - 7.5 * math.sin(ang + da)),
                     color=INK, width=1.5)
arrow(290.0, 379.0, 290.0, 320)   # T up
arrow(305.5, 379.0, 305.5, 334)   # U up
arrow(297.8, 386.8, 297.8, 444)   # W down
pg.insert_text((278, 317), 'T', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
pg.insert_text((309, 332), 'U', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
pg.insert_text((303, 452), 'W', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)

# ---- p23 / Q19(b) ----
# MS 19(b)(i): water exerts upward force (upthrust); sphere exerts downward
# force on water by N3; extra downward force increases the reading
# MS 19(b)(ii): mass of displaced water 150 g, V = m/rho, m = rho V = 0.30 kg
# MS 19(b)(iii): upthrust less in oil, so balance reading increases less
p = 22
ink_line(p, Rb(p, 115, 0), [t('the water exerts an upward force (upthrust) on the suspended sphere')])
ink_line(p, Rb(p, 115, 1), [t('by Newton\u2019s third law the sphere exerts an equal downward force on')])
ink_line(p, Rb(p, 115, 2), [t('the water, and this extra downward force increases the balance reading')])
ink_line(p, Rb(p, 355, 0), [t('the extra reading is 465 \u2212 315 = 150 g, the mass of water displaced')])
ink_line(p, Rb(p, 355, 1), [t('V = m \u00f7 \u03c1 for the water gives the volume of the sphere, 0.150 \u00f7 1000')])
ink_line(p, Rb(p, 355, 2), [t('V = 1.5 \u00d7 10'), sup('\u22124'), t(' m'), sup('3')])
ink_line(p, Rb(p, 355, 3), [t('m = \u03c1V for the sphere, with \u03c1 = 2000, gives  m = 0.30 kg')])
tail_value(p, T(p, 0), [t('0.30 kg')])
ink_line(p, Rb(p, 620, 0), [t('oil is less dense than water, so the upthrust is smaller and the')])
ink_line(p, Rb(p, 620, 1), [t('downward force of the sphere on the oil is less')])
ink_line(p, Rb(p, 620, 2), [t('therefore the increase in the balance reading is less than for water')])

# =====================================================================
# font subsetting + save
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('width overflows =', CHECKS if CHECKS else 'none')
print('saved', OUT)
import os
print('size =', os.path.getsize(OUT))
