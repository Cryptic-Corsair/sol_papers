"""
WPH11/01 January 2023 - solved paper generator.
Layer: original vector QP pages (P71864A, official Pearson print, reseller
corner stamp covered) + LXGW WenKai 'ink' aligned to the printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Jan 2023),
    with the scheme's points linked using because / so / and
  * no invented explanations; alternatives and examiner notes quote the MS
  * light-blue lines = MS "Or ..." / allow / ecf lines
  * selective diagram ink where the MS awards it:
      Q13(b)(i) weight arrow and force from the step (MS 13(b)(i)),
      Q14(b)(i) gradient triangle with the 4.2 reading (MS "determines gradient"),
      Q15(b)(i) vertical component T sin 14 = 68 N on the spring diagram
Space policy: answers fit the printed rows; unused rows stay empty.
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
# SECTION A - crosses + side reasons (MS: "A/B/C/D is not the correct
# answer because ..." lines, linked)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [182.5, 206.5, 230.5, 254.5], 2,
     ['displacement, moment and',
      'weight all have a direction,',
      'so they are vectors and the',
      'scalar is power, giving C']),
    (1, 60.6, [338.5, 362.5, 386.5, 410.5], 0,
     ['gravitational field strength',
      'is the weight per unit mass,',
      'so A, because the others use',
      'acceleration or g.p.e.']),
    (2, 65.1, [350.5, 386.5, 422.5, 458.5], 1,
     ['the elastic energy stored is',
      '\u00bdF\u0394x and g.p.e. is added,',
      'not subtracted, so B, while',
      'C and D use F\u0394x, not \u00bdF\u0394x']),
    (3, 60.6, [146.5, 170.5, 194.5, 218.5], 3,
     ['to get g from s = \u00bdt\u00b2 the',
      'only force may be weight, so',
      'air resistance and upthrust',
      'must be negligible, giving D']),
    (3, 60.6, [506.5, 542.5, 566.5, 590.5], 2,
     ['uniform acceleration means',
      'the average velocity is used,',
      '0.5 \u00d7 (35 + 50) \u00d7 5, so C,',
      'with no g in horizontal motion']),
    (4, 65.1, [662.5, 686.5, 710.5, 734.5], 1,
     ['F is the vector sum of P and',
      'the resultant of W and U,',
      '(W \u2212 U) downwards, so the',
      'arrows add nose to tail in B']),
    (5, 60.6, [554.5, 578.5, 602.5, 626.5], 1,
     ['only gravity acts, so the',
      'acceleration is constant and',
      'downwards, giving one flat',
      'line below the axis, so B']),
    (6, 65.1, [146.5, 182.5, 218.5, 254.5], 1,
     ['t = E \u00f7 P and E = m g \u0394h, so',
      't = 50000 \u00d7 9.81 \u00d7 25 \u00f7',
      '700000, which gives B']),
    (6, 65.1, [410.5, 434.5, 458.5, 482.5], 1,
     ['E = FL \u00f7 (A \u0394x) needs the',
      'diameter (for A) and the',
      'original length L, so B, as',
      'the mass is not needed']),
    (7, 60.6, [110.5, 134.5, 158.5, 182.5], 1,
     ['an N3 pair is the same type',
      'of force with equal size and',
      'opposite direction, acting on',
      'two different bodies, so B']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 7-14)
# =====================================================================

# ---- p9 / Q11 (3): stone projected horizontally ----
# MS: use of s = ut + 1/2 at^2 with u = 0, a = g for flight time; with a = 0
# for horizontal displacement; distance = 5.9 m (t = 1.56 s, s = 5.94 m)
p = 8
ink_line(p, Rb(p, 432.2, 0), [t_('vertical, with u = 0 and a = g, so s = u t + \u00bd a t'), sup('2'), t_(' gives 12 = 0.5 \u00d7 9.81 \u00d7 t'), sup('2')])
ink_line(p, Rb(p, 432.2, 1), [t_('t = 1.56 s')])
ink_line(p, Rb(p, 432.2, 2), [t_('horizontal, a = 0, so the velocity stays 3.8 m s'), sup('\u22121'), t_(' and s = u t')])
ink_line(p, Rb(p, 432.2, 3), [t_('s = 3.8 \u00d7 1.56 = 5.9 m')])
tail_value(p, T_(p, 0), [t_('5.9 m')])

# ---- p10 / Q12 (6): falling-ball viscosity ----
# MS 12(a): mass by g (or balance set to newtons); diameter to determine
# volume; upthrust = weight of fluid displaced; displaced weight = V x rho x g
p = 9
ink_line(p, Rb(p, 247.1, 0), [t_('use the balance to measure the mass of the ball and multiply the mass by g')])
ink_line(p, Rb(p, 247.1, 1), [t_('to determine the weight, or use the balance set to read newtons')])
ink_line(p, Rb(p, 247.1, 2), [t_('measure the diameter of the ball with the calliper, to determine the')])
ink_line(p, Rb(p, 247.1, 3), [t_('volume of the ball,  V = '), fr([t_('4')], [t_('3')]), t_(' \u03c0 r'), sup('3')])
ink_line(p, Rb(p, 247.1, 4), [t_('the upthrust is the weight of liquid displaced, and the weight of liquid')])
ink_line(p, Rb(p, 247.1, 5), [t_('displaced is the volume of the ball multiplied by the density of the')])
ink_line(p, Rb(p, 247.1, 6), [t_('liquid and by g')])
# MS 12(b): use of F = 6 pi eta r v, eta = 2.2 x 10^2 Pa s (216 Pa s)
ink_line(p, Rb(p, 638.6, 0), [t_('laminar flow around a sphere gives Stokes\u2019 law,  F = 6 \u03c0 \u03b7 r v, so')])
ink_line(p, Rb(p, 638.6, 1), [t_('\u03b7 = F \u00f7 (6 \u03c0 r v) = 1.1 \u00d7 10'), sup('\u22122'), t_(' \u00f7 (6\u03c0 \u00d7 0.50 \u00d7 10'), sup('\u22122'), t_(' \u00d7 5.4 \u00d7 10'), sup('\u22124'), t_(')')])
ink_line(p, Rb(p, 638.6, 2), [t_('\u03b7 = 1.1 \u00d7 10'), sup('\u22122'), t_(' \u00f7 5.1 \u00d7 10'), sup('\u22125'), t_(' = 216 Pa s = 2.2 \u00d7 10'), sup('2'), t_(' Pa s')])
tail_value(p, T_(p, 0), [t_('2.2 \u00d7 10'), sup('2'), t_(' Pa s')])

# ---- p12 / Q13 (8): stone on a step ----
# MS 13(a)(i): zero resultant force; zero turning moment. 13(a)(ii): the point
# through which the weight may be taken to act
p = 11
ink_line(p, Rb(p, 371.8, 0), [t_('the resultant (net) force on the body is zero, in any direction, and the')])
ink_line(p, Rb(p, 371.8, 1), [t_('turning moment about any point is also zero')])
ink_line(p, Rb(p, 550.7, 0), [t_('The point through which the weight of the object may be taken to act.')])
# MS 13(b)(ii): moments about the right hand edge of the step,
# 0.40 P = 0.05 x 415 = 20.8, P = 51.9 N = 52 N
p = 12
ink_line(p, Rb(p, 591.9, 0), [t_('the centre of gravity is 0.50 \u2212 0.45 = 0.05 m beyond the right hand edge of')])
ink_line(p, Rb(p, 591.9, 1), [t_('the step, and P acts 0.90 \u2212 0.50 = 0.40 m from the edge on the other side')])
ink_line(p, Rb(p, 591.9, 2), [t_('taking moments about the edge of the step, the principle of moments gives')])
ink_line(p, Rb(p, 591.9, 3), [t_('0.40 \u00d7 P = 0.05 \u00d7 415 = 20.8 N m')])
ink_line(p, Rb(p, 591.9, 4), [t_('P = 20.8 \u00f7 0.40 = 51.9 N = 52 N')])
tail_value(p, T_(p, 0), [t_('52 N')])
# diagram ink: W at the centre of gravity + upward force from the step between CoG and P
# (MS 13(b)(i): downward arrow at CoG labelled weight, upward arrow between
# CoG and P labelled force from step)
pg = doc[p]
arrow(pg, 287.4, 193, 287.4, 238, INK, 1.2)
note(pg, 293, 248, 'W', color=INK)
arrow(pg, 270, 200.6, 270, 172, INK, 1.2)
note(pg, 192, 170, 'force from step', color=INK)

# ---- p14-15 / Q14 (7): compressive Young modulus ----
# MS 14(a): material returns to original shape/size when stress removed
p = 13
ink_line(p, Rb(p, 264.0, 0), [t_('elastic deformation means the rod returns to its original shape and size')])
ink_line(p, Rb(p, 264.0, 1), [t_('when the compressive force (stress) is removed')])
# MS 14(b)(i): gradient using more than half the drawn line, E = 2.1 x 10^11 Pa
p = 14
ink_line(p, Rb(p, 115.3, 0), [t_('the Young modulus is the gradient of the straight-line graph, using a')])
ink_line(p, Rb(p, 115.3, 1), [t_('triangle over more than half the drawn line')])
ink_line(p, Rb(p, 115.3, 2), [t_('reading the marked triangle, gradient = 4.2 \u00f7 2.0 = 2.1, so E = 2.1 \u00d7 10'), sup('11'), t_(' Pa')])
# MS 14(b)(ii): sigma = F/A, E from (b)(i), eps = sigma/E, dx = eps x,
# 0.79 mm > 0.60 mm so no
ink_line(p, Rb(p, 343.9, 0), [t_('stress under the working force,  \u03c3 = F \u00f7 A = 9.5 \u00d7 10'), sup('5'), t_(' \u00f7 4.8 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 343.9, 1), [t_('\u03c3 = 1.98 \u00d7 10'), sup('8'), t_(' Pa')])
ink_line(p, Rb(p, 343.9, 2), [t_('strain with E = 2.1 \u00d7 10'), sup('11'), t_(' Pa from (b)(i),  \u03b5 = \u03c3 \u00f7 E = 1.98 \u00d7 10'), sup('8'), t_(' \u00f7 2.1 \u00d7 10'), sup('11')])
ink_line(p, Rb(p, 343.9, 3), [t_('\u03b5 = 9.4 \u00d7 10'), sup('\u22124')])
ink_line(p, Rb(p, 343.9, 4), [t_('compression,  \u0394x = \u03b5 x = 9.4 \u00d7 10'), sup('\u22124'), t_(' \u00d7 0.84 = 7.9 \u00d7 10'), sup('\u22124'), t_(' m = 0.79 mm')])
ink_line(p, Rb(p, 343.9, 5), [t_('the part must not compress more than 0.60 mm, but 0.79 mm > 0.60 mm, so')])
ink_line(p, Rb(p, 343.9, 6), [t_('the metal is not suitable for the part')])
light_line(p, Rb(p, 343.9, 6) + 28.2, 'allow ecf from (b)(i)')
# graph ink: gradient triangle with the 4.2 x 10^8 Pa reading (graph is printed on the previous page)
pg = doc[13]
dash(pg, 434.6, 472.2, 434.6, 712.3)
dash(pg, 207, 472.2, 434.6, 472.2)
note(pg, 213, 466, '\u03c3 = 4.2 \u00d7 10\u2078 Pa', color=LIGHT)

# ---- p16-18 / Q15 (14): gymnast on a trampoline ----
# MS 15(a): W = mg; resultant = push - weight; SigmaF = ma; P = 1.4 x 10^3 N
p = 15
ink_line(p, Rb(p, 380.6, 0), [t_('the trampoline\u2019s push is greatest at the bottom of the bounce, where her')])
ink_line(p, Rb(p, 380.6, 1), [t_('upward acceleration reaches its maximum of 14.2 m s'), sup('\u22122')])
ink_line(p, Rb(p, 380.6, 2), [t_('weight,  W = m g = 58 \u00d7 9.81 = 569 N')])
ink_line(p, Rb(p, 380.6, 3), [t_('the resultant force is the push from the trampoline minus the weight,')])
ink_line(p, Rb(p, 380.6, 4), [t_('\u03a3F = P \u2212 W, and Newton\u2019s second law gives \u03a3F = m a')])
ink_line(p, Rb(p, 380.6, 5), [t_('P \u2212 W = m a   so   P = m(a + g) = 58 \u00d7 (14.2 + 9.81) = 1393 N')])
ink_line(p, Rb(p, 380.6, 6), [t_('P = 1.4 \u00d7 10'), sup('3'), t_(' N')])
tail_value(p, T_(p, 0), [t_('1.4 \u00d7 10'), sup('3'), t_(' N')])
# MS 15(b)(i): T = 68 / sin 14 = 281 N (about 300 N)
p = 16
ink_line(p, Rb(p, 384.8, 0), [t_('only the vertical component of the tension supports the load (marked on')])
ink_line(p, Rb(p, 384.8, 1), [t_('the diagram),  T sin 14\u00b0 = 68 N')])
ink_line(p, Rb(p, 384.8, 2), [t_('T = 68 \u00f7 sin 14\u00b0 = 68 \u00f7 0.2419 = 281 N, which is about 300 N')])
# MS 15(b)(ii): F = k dx with T from (b)(i), k = 6.1 x 10^3 N m-1
ink_line(p, Rb(p, 559.4, 0), [t_('Hooke\u2019s law for the spring,  F = k \u0394x, with T = 281 N from (b)(i)')])
ink_line(p, Rb(p, 559.4, 1), [t_('k = 2.81 \u00d7 10'), sup('2'), t_(' \u00f7 4.6 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 559.4, 2), [t_('k = 6.1 \u00d7 10'), sup('3'), t_(' N m'), sup('\u22121')])
tail_value(p, T_(p, 0), [t_('6.1 \u00d7 10'), sup('3'), t_(' N m'), sup('\u22121')])
# diagram ink: vertical component of the tension constructed on the spring
pg = doc[p]
dash(pg, 355.3, 224.2, 416, 224.2)
arrow(pg, 409.9, 224.2, 409.9, 201, INK, 1.0, 5)
note(pg, 416, 219, 'T sin 14\u00b0 = 68 N', color=INK)
# MS 15(c)* indicative content: weight acts downwards; normal contact force
# acts upwards; N zero on contact / maximum at bottom; N increases downwards
# and decreases upwards; resultant is the difference; N<W gives downward
# acceleration, N>W gives upward acceleration
p = 17
ink_line(p, Rb(p, 202.8, 0), [t_('two forces act on the gymnast, her weight acting downwards and the normal')])
ink_line(p, Rb(p, 202.8, 1), [t_('contact force from the trampoline acting upwards')])
ink_line(p, Rb(p, 202.8, 2), [t_('the normal contact force is zero when she makes contact with the')])
ink_line(p, Rb(p, 202.8, 3), [t_('trampoline and it is maximum at the bottom of the bounce')])
ink_line(p, Rb(p, 202.8, 4), [t_('as she moves downwards the normal contact force increases, and as she')])
ink_line(p, Rb(p, 202.8, 5), [t_('moves upwards it decreases')])
ink_line(p, Rb(p, 202.8, 6), [t_('the resultant force is the difference between the weight and the normal')])
ink_line(p, Rb(p, 202.8, 7), [t_('contact force,  \u03a3F = N \u2212 W')])
ink_line(p, Rb(p, 202.8, 8), [t_('when the normal contact force is less than the weight the acceleration is')])
ink_line(p, Rb(p, 202.8, 9), [t_('downwards, and when it is greater than the weight the acceleration is upwards')])

# ---- p20-21 / Q16 (10): separating spaceship modules ----
# MS 16(a): p = mv, momentum conservation, v = 0.04 m s-1 towards O
p = 19
ink_line(p, Rb(p, 602.3, 0), [t_('no external horizontal force acts, so momentum is conserved and the total')])
ink_line(p, Rb(p, 602.3, 1), [t_('momentum before separation equals the total momentum after separation')])
ink_line(p, Rb(p, 602.3, 2), [t_('p = m v gives  1350 \u00d7 0.82 + 2950 v \u2212 2100 \u00d7 0.58 = 0')])
ink_line(p, Rb(p, 602.3, 3), [t_('v = (1218 \u2212 1107) \u00f7 2950 = 0.0376 m s'), sup('\u22121')])
ink_line(p, Rb(p, 602.3, 4), [t_('v = 0.04 m s'), sup('\u22121'), t_(' towards O, away from S')])
# two printed tails share one row ('Magnitude of v = ...' and 'Direction of v = ...'),
# so both values are placed explicitly (tail_value would grab the last '=' on the row)
draw_seg(doc[p], 230.4, T_(p, 0) - 1.5, [t_('0.04 m s'), sup('\u22121')], 11.5, INK)
draw_seg(doc[p], 440, T_(p, 1) - 1.5, [t_('towards O (left)')], 11.5, INK)
# MS 16(b)(i): motor exerts force on gases so gases exert force on motor,
# equal and opposite (N3), so resultant force accelerates the module (N2)
p = 20
ink_line(p, Rb(p, 188.8, 0), [t_('the rocket motor exerts a force on the gases, so the gases exert a force on')])
ink_line(p, Rb(p, 188.8, 1), [t_('the rocket motor')])
ink_line(p, Rb(p, 188.8, 2), [t_('the forces are equal and opposite according to Newton\u2019s third law')])
ink_line(p, Rb(p, 188.8, 3), [t_('so there is a resultant force on the descent module, which accelerates')])
ink_line(p, Rb(p, 188.8, 4), [t_('according to Newton\u2019s second law, so its velocity changes')])
# MS 16(b)(ii): v = u + at gives a = 0.116, SigmaF = ma = 342 N, and the
# force on the gas is the N3 partner with the same magnitude
ink_line(p, Rb(p, 457.8, 0), [t_('the module\u2019s velocity changes by 0.58 m s'), sup('\u22121'), t_(' in 5.0 s, so v = u + a t gives')])
ink_line(p, Rb(p, 457.8, 1), [t_('a = 0.58 \u00f7 5.0 = 0.116 m s'), sup('\u22122'), t_(', and \u03a3F = m a = 2950 \u00d7 0.116 = 342 N')])
ink_line(p, Rb(p, 457.8, 2), [t_('the force on the hot gas is the Newton\u2019s-third-law partner of this force')])
ink_line(p, Rb(p, 457.8, 3), [t_('with the same magnitude of 3.4 \u00d7 10'), sup('2'), t_(' N')])
tail_value(p, T_(p, 0), [t_('3.4 \u00d7 10'), sup('2'), t_(' N')])

# ---- p22-23 / Q17 (10): High Striker ----
# MS 17(a): head not in free fall / person exerts a force; work done on the
# head by the person; additional energy transferred to kinetic energy
p = 21
ink_line(p, Rb(p, 431.8, 0), [t_('the hammer head is not in free fall, because the person is exerting a force')])
ink_line(p, Rb(p, 431.8, 1), [t_('on the hammer')])
ink_line(p, Rb(p, 431.8, 2), [t_('work is done on the hammer head by the person')])
ink_line(p, Rb(p, 431.8, 3), [t_('so additional energy is transferred to kinetic energy, which makes the')])
ink_line(p, Rb(p, 431.8, 4), [t_('kinetic energy greater than the g.p.e. change')])
# MS 17(b): dW = Fds = 69.6 J, useful 0.040 x 69.6 = 2.78 J, dEgrav = mgdh,
# dh = 1.9 m, conclusion 1.9 < 2.7 so no
p = 22
ink_line(p, Rb(p, 226.8, 0), [t_('work done on the hammer head,  \u0394W = F \u0394s = 58 \u00d7 1.2 = 69.6 J')])
ink_line(p, Rb(p, 226.8, 1), [t_('the useful energy output is 4.0% of the input,  \u0394E = 0.040 \u00d7 69.6 = 2.78 J')])
ink_line(p, Rb(p, 226.8, 2), [t_('the useful energy is stored as g.p.e. of the cylinder,  \u0394E = m g \u0394h')])
ink_line(p, Rb(p, 226.8, 3), [t_('2.78 = 0.15 \u00d7 9.81 \u00d7 \u0394h = 1.47 \u0394h')])
ink_line(p, Rb(p, 226.8, 4), [t_('\u0394h = 2.78 \u00f7 1.47 = 1.9 m')])
ink_line(p, Rb(p, 226.8, 5), [t_('the cylinder won\u2019t hit the bell because 1.9 m < 2.7 m')])
light_line(p, Rb(p, 226.8, 5) + 28.2, 'or the useful output is 2.8 J but the energy needed to hit the bell is 4.0 J, so it won\u2019t hit')
# MS 17(c): Ek proportional to v^2, doubles v gives four times the energy,
# so four times the distance
ink_line(p, Rb(p, 584.5, 0), [t_('E = \u00bd m v'), sup('2'), t_(', so the kinetic energy is proportional to the square of the velocity,')])
ink_line(p, Rb(p, 584.5, 1), [t_('and if v doubles the kinetic energy multiplies by four')])
ink_line(p, Rb(p, 584.5, 2), [t_('so the cylinder could move through four times the distance, about 4 \u00d7 1.9 m')])

# ---- p24-25 / Q18 (12): object falling to the seabed ----
# MS 18(a)(i): upthrust = weight of fluid displaced, W = mg, D = W - U,
# U = 162 N, W = 343 N, D = 181 N (about 200 N)
p = 23
ink_line(p, Rb(p, 212.8, 0), [t_('at terminal velocity the acceleration is zero, so the forces balance and the')])
ink_line(p, Rb(p, 212.8, 1), [t_('drag is  D = W \u2212 U')])
ink_line(p, Rb(p, 212.8, 2), [t_('the upthrust is the weight of fluid displaced,  U = \u03c1 V g = 1030 \u00d7 1.60 \u00d7 10'), sup('\u22122'), t_(' \u00d7 9.81')])
ink_line(p, Rb(p, 212.8, 3), [t_('U = 162 N')])
ink_line(p, Rb(p, 212.8, 4), [t_('the weight of the object is  W = m g = 35 \u00d7 9.81 = 343 N')])
ink_line(p, Rb(p, 212.8, 5), [t_('D = W \u2212 U = 343 \u2212 162 = 181 N \u2248 1.8 \u00d7 10'), sup('2'), t_(' N, which is about 200 N')])
# MS 18(a)(ii): D = kv^2, v = 9.1 m s-1
ink_line(p, Rb(p, 637.3, 0), [t_('at terminal velocity the drag is the value found above,  D = 181 N')])
ink_line(p, Rb(p, 637.3, 1), [t_('D = k v'), sup('2'), t_('   gives   181 = 2.2 \u00d7 v'), sup('2')])
ink_line(p, Rb(p, 637.3, 2), [t_('v = '), rt('181 \u00f7 2.2'), t_(' = 9.1 m s'), sup('\u22121')])
tail_value(p, T_(p, 0), [t_('9.1 m s'), sup('\u22121')])
# MS 18(a)(iii): object might not be spherical; flow might not be laminar
p = 24
ink_line(p, Rb(p, 126.9, 0), [t_('the object might not be spherical')])
ink_line(p, Rb(p, 126.9, 1), [t_('the flow might not be laminar')])
# MS 18(b): drag increases as velocity increases, until drag + weight equals
# upthrust, resultant zero so the object stops accelerating
ink_line(p, Rb(p, 543.6, 0), [t_('the drag force increases as the velocity increases')])
ink_line(p, Rb(p, 543.6, 1), [t_('until the drag force plus the weight equals the upthrust')])
ink_line(p, Rb(p, 543.6, 2), [t_('the resultant force is then zero, so the object stops accelerating and its')])
ink_line(p, Rb(p, 543.6, 3), [t_('speed is at its maximum')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks =', CHECKS if CHECKS else 'none - all lines fit')
