"""
WPH11/01 January 2022 - solved paper generator.
Layer: original vector QP pages (*P67154A*, clean Pearson print) + LXGW WenKai
'ink' aligned to the printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Jan 2022),
    with the scheme's points linked using because / so / and
  * no invented explanations; light-blue lines quote the MS allow / accept /
    ecf notes
  * selective diagram ink where the MS awards it:
      Q13(a) vertical component of T marked on the free-body diagram,
      Q14    R and W force arrows on the student + what the reading is,
      Q16(d) the velocity-length sketch itself (the MS answer),
      Q18(a) velocity components v_x, v_y constructed on the ramp diagram
Space policy: answers fit the printed rows; unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2022-jan-solved.pdf'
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
# SECTION A - crosses + side reasons (MS: "X is incorrect because ...")
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [446.5, 470.5, 494.5, 518.5], 0,
     ['velocity is 3 m \u00f7 6 s, not',
      '6 m \u00f7 3 s, and displacement',
      'is measured from 0, not \u22121,',
      'so A']),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 3,
     ['mass is a scalar while force',
      'and acceleration are vectors,',
      'so only row D fits all three']),
    (2, 65.1, [566.5, 590.5, 614.5, 638.5], 0,
     ['the velocity changes from',
      'positive to negative, so the',
      'displacement rises, flattens',
      'and then falls, which is A']),
    (3, 60.6, [410.5, 458.5, 506.5, 554.5], 2,
     ['the magnitude adds squares,',
      'v = \u221a(8\u00b2 + 5\u00b2), and the angle',
      'comes from a tangent, with',
      'tan \u03b8 = 8/5, so C']),
    (4, 65.1, [134.5, 170.5, 206.5, 242.5], 2,
     ['from rest, s = \u00bdat\u00b2 gives',
      'a = 2s/t\u00b2, with the 2 above',
      'the line and 0.63 squared,',
      'which is C']),
    (4, 65.1, [542.5, 566.5, 590.5, 614.5], 1,
     ['a greater viscosity reduces',
      'the terminal velocity, giving',
      'a lower gradient, which is B']),
    (5, 60.6, [350.5, 374.5, 398.5, 422.5], 1,
     ['in A, P and R act on the same',
      'object, in C, Q and S do, and',
      'P and S are not the same type',
      'of force, so B is the pair']),
    (5, 60.6, [554.5, 578.5, 614.5, 650.5], 0,
     ['the same stress needs four',
      'times the tension when the',
      'diameter doubles, because',
      'the area is four times, so A']),
    (6, 65.1, [266.5, 290.5, 314.5, 338.5], 2,
     ['moments balance about the',
      'centre of mass, giving C, and',
      'the total reaction equals W']),
    (6, 65.1, [458.5, 482.5, 506.5, 530.5], 1,
     ['one watt is one joule per',
      'second and 1 N = 1 kg m s\u207b\u00b2,',
      'so A, C and D are equivalent,',
      'which leaves B']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 5-13)
# =====================================================================

# ---- p8 / Q11 (7): asteroids, momentum ----
# MS 11(a): total momentum before = total momentum after, provided no
# external resultant force acts
p = 7
ink_line(p, Rb(p, 340.5, 0), [t_('the total momentum before a collision equals the total momentum after it,')])
ink_line(p, Rb(p, 340.5, 1), [t_('provided no external resultant force acts on the system')])
# MS 11(b)(i): p = mv, m = 8.22 x 10^13 kg
ink_line(p, Rb(p, 529.2, 0), [t_('p = m v gives 1.80 \u00d7 10'), sup('17'), t_(' = m \u00d7 2.19 \u00d7 10'), sup('3'), t_(', so m = 1.80 \u00d7 10'), sup('17'), t_(' \u00f7 2.19 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 529.2, 1), [t_('m = 8.22 \u00d7 10'), sup('13'), t_(' kg, as stated')])
# MS 11(b)(ii): p = mv with combined mass, momentum conservation,
# v = 2.685e17 / 8.81e13 = 3.05 x 10^3 m s-1 (ecf)
p = 8
ink_line(p, Rb(p, 148.4, 0), [t_('momentum before = 1.80 \u00d7 10'), sup('17'), t_(' + (5.90 \u00d7 10'), sup('12'), t_(' \u00d7 15.0 \u00d7 10'), sup('3'), t_('), and the rocket')])
ink_line(p, Rb(p, 148.4, 1), [t_('adds momentum, so 1.80 \u00d7 10'), sup('17'), t_(' + 0.885 \u00d7 10'), sup('17'), t_(' = 2.685 \u00d7 10'), sup('17'), t_(' N s')])
ink_line(p, Rb(p, 148.4, 2), [t_('after the collision the total mass is 8.22 \u00d7 10'), sup('13'), t_(' + 5.90 \u00d7 10'), sup('12')])
ink_line(p, Rb(p, 148.4, 3), [t_('= 8.81 \u00d7 10'), sup('13'), t_(' kg, with m from (b)(i)')])
ink_line(p, Rb(p, 148.4, 4), [t_('momentum conservation gives  2.685 \u00d7 10'), sup('17'), t_(' = 8.81 \u00d7 10'), sup('13'), t_(' \u00d7 v')])
ink_line(p, Rb(p, 148.4, 5), [t_('v = 2.685 \u00d7 10'), sup('17'), t_(' \u00f7 8.81 \u00d7 10'), sup('13')])
ink_line(p, Rb(p, 148.4, 6), [t_('v = 3.05 \u00d7 10'), sup('3'), t_(' m s'), sup('\u22121')])
light_line(p, Rb(p, 148.4, 7), 'ecf from (b)(i)')
tail_value(p, T_(p, 0), [t_('3.05 \u00d7 10'), sup('3'), t_(' m s'), sup('\u22121')])

# ---- p10-11 / Q12 (8): lift + counterweight ----
# MS 12(a): work from the motor is reduced, because there is energy transfer
# between the counterweight and the lift (or it reduces the required force)
p = 9
ink_line(p, Rb(p, 450.2, 0), [t_('the amount of work from the electric motor is reduced, because there is')])
ink_line(p, Rb(p, 450.2, 1), [t_('energy transfer between the counterweight and the lift')])
light_line(p, Rb(p, 450.2, 2), 'or the counterweight reduces the force required from the motor')
# MS 12(b): dEgrav for lift and counterweight, conservation of energy,
# P = W/t = 3.728e5 / 30 = 12.4 kW; or resultant force method
p = 10
ink_line(p, Rb(p, 172.3, 0), [t_('energy to raise the lift and people,  \u0394E'), sub('1'), t_(' = m g \u0394h = 2250 \u00d7 9.81 \u00d7 40.0')])
ink_line(p, Rb(p, 172.3, 1), [t_('\u0394E'), sub('1'), t_(' = 8.83 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 2), [t_('the falling counterweight gives back \u0394E'), sub('2'), t_(' = 1300 \u00d7 9.81 \u00d7 40.0 = 5.10 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 3), [t_('by conservation of energy the motor supplies 8.83 \u00d7 10'), sup('5'), t_(' \u2212 5.10 \u00d7 10'), sup('5')])
ink_line(p, Rb(p, 172.3, 4), [t_('= 3.73 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 5), [t_('P = W \u00f7 t = 3.73 \u00d7 10'), sup('5'), t_(' \u00f7 30.0 = 1.24 \u00d7 10'), sup('4'), t_(' W = 12.4 kW')])
light_line(p, Rb(p, 172.3, 6), 'or the resultant force is (2250 \u2212 1300) \u00d7 9.81 = 9.32 kN and P = Fv with v = 40.0 \u00f7 30.0')
# MS 12(c): efficiency = useful output / total input = 12.4 / 16.0 = 0.775
ink_line(p, Rb(p, 459.7, 0), [t_('efficiency = useful power output \u00f7 total power input = 12.4 \u00f7 (12.4 + 3.6)')])
ink_line(p, Rb(p, 459.7, 1), [t_('efficiency = 0.775 = 0.78')])
light_line(p, Rb(p, 459.7, 2), '0.775 to 0.78 accepted (ecf from (b))')
tail_value(p, T_(p, 0), [t_('0.78')])

# ---- p12 / Q13(a) (3): Tyrolean traverse tension ----
# MS: vertical component = T cos 76; 650 = 2 x vertical component;
# T = 1.34 x 10^3 N
p = 11
ink_line(p, Rb(p, 612.3, 0), [t_('the climber is in equilibrium, so the vertical components of the two')])
ink_line(p, Rb(p, 612.3, 1), [t_('tensions together balance the weight, and each is T cos 76\u00b0')])
ink_line(p, Rb(p, 612.3, 2), [t_('650 N = 2 \u00d7 T cos 76\u00b0')])
ink_line(p, Rb(p, 612.3, 3), [t_('T = \u00bd \u00d7 650 \u00f7 cos 76\u00b0 = 1343 N')])
ink_line(p, Rb(p, 612.3, 4), [t_('T = 1.34 \u00d7 10'), sup('3'), t_(' N, as stated')])
# diagram ink: vertical component of T marked on the free-body diagram
pg = doc[p]
arrow(pg, 309, 450, 309, 402, INK, 1.0, 5)
draw_seg(pg, 315, 412, [t_('T cos 76\u00b0 from each rope')], 9.5, INK, 'wkR', REG)

# ---- p13 / Q13(b) (6): strain + Young modulus ----
# MS 13(b)(i): sin 76 gives the stretched length, eps = dx/x = 0.031
p = 12
ink_line(p, Rb(p, 297.5, 0), [t_('the climber hangs at the mid-point, so sin 76\u00b0 gives the stretched length')])
ink_line(p, Rb(p, 297.5, 1), [t_('of each half,  (x + \u0394x) \u00f7 2 = 60 \u00f7 sin 76\u00b0 = 61.8 m')])
ink_line(p, Rb(p, 297.5, 2), [t_('\u0394x = 2 \u00d7 61.8 \u2212 120 = 3.7 m')])
ink_line(p, Rb(p, 297.5, 3), [t_('\u03b5 = \u0394x \u00f7 x = 3.7 \u00f7 120')])
ink_line(p, Rb(p, 297.5, 4), [t_('\u03b5 = 0.031  (about 3%)')])
tail_value(p, T_(p, 0), [t_('0.031')])
# MS 13(b)(ii): sigma = F/A with T from (a), E = sigma/eps with eps from (b)(i)
ink_line(p, Rb(p, 556.7, 0), [t_('\u03c3 = F \u00f7 A = 1343 \u00f7 3.14 \u00d7 10'), sup('\u22124'), t_(', with the tension T from (a)')])
ink_line(p, Rb(p, 556.7, 1), [t_('\u03c3 = 4.28 \u00d7 10'), sup('6'), t_(' Pa')])
ink_line(p, Rb(p, 556.7, 2), [t_('E = \u03c3 \u00f7 \u03b5, with \u03b5 from (b)(i)')])
ink_line(p, Rb(p, 556.7, 3), [t_('E = 4.28 \u00d7 10'), sup('6'), t_(' \u00f7 0.031')])
ink_line(p, Rb(p, 556.7, 4), [t_('E = 1.38 \u00d7 10'), sup('8'), t_(' Pa')])
light_line(p, Rb(p, 556.7, 5), '1.3 to 1.4 \u00d7 10\u2078 Pa accepted (ecf from (a) and (b)(i))')
tail_value(p, T_(p, 1), [t_('1.4 \u00d7 10'), sup('8'), t_(' Pa')])

# ---- p14 / Q14* (6): scales in a lift, structured ----
# MS indicative content: the force of the scales on the student is the
# reading; at constant speed resultant is zero, reading 600 N; as the lift
# decelerates reaction < weight because there is a resultant downward force;
# reading less than 600 N, returns to 600 N at rest
p = 13
ink_line(p, Rb(p, 377.3, 0), [t_('the force of the scales on the student is the reading on the scales, so')])
ink_line(p, Rb(p, 377.3, 1), [t_('each stage is decided by comparing that force R with his 600 N weight W')])
ink_line(p, Rb(p, 377.3, 2), [t_('at constant speed the resultant force on the student is zero, so R = W')])
ink_line(p, Rb(p, 377.3, 3), [t_('and the reading on the scales would be 600 N')])
ink_line(p, Rb(p, 377.3, 4), [t_('as the lift decelerates the reaction is less than the weight')])
ink_line(p, Rb(p, 377.3, 5), [t_('because there is a resultant downward force on the student')])
ink_line(p, Rb(p, 377.3, 6), [t_('so the reading on the scales is less than 600 N, because the upward')])
ink_line(p, Rb(p, 377.3, 7), [t_('force on the student is less than his weight')])
ink_line(p, Rb(p, 377.3, 8), [t_('and the reading returns to 600 N once the lift is at rest')])
# diagram ink: R and W on the student + what the reading is
pg = doc[p]
arrow(pg, 316, 274, 316, 228, INK, 1.2)
note(pg, 320, 236, 'R', color=INK)
arrow(pg, 331, 232, 331, 276, INK, 1.2)
note(pg, 335, 262, 'W', color=INK)
note(pg, 250, 302, 'reading = R (force of the scales on the student)')

# ---- p16-17 / Q15 (10): floating hollow cylinder ----
# MS 15(a): upthrust = weight of water displaced; upthrust = weight of the
# cylinder when partially submerged; overall density less than water
p = 15
ink_line(p, Rb(p, 358.9, 0), [t_('there is an upthrust equal to the weight of water displaced, and the')])
ink_line(p, Rb(p, 358.9, 1), [t_('upthrust equals the weight of the cylinder when partially submerged')])
ink_line(p, Rb(p, 358.9, 2), [t_('because the overall density of the cylinder is less than that of water')])
# MS 15(b)(i): V = pi r^2 l, 63% submerged, rho = m/V, m = 8.8e-3 kg
ink_line(p, Rb(p, 533.5, 0), [t_('volume of the cylinder,  V = \u03c0r'), sup('2'), t_('l = \u03c0 \u00d7 (1.05 \u00d7 10'), sup('\u22122'), t_(')'), sup('2'), t_(' \u00d7 4.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 533.5, 1), [t_('V = 1.39 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 533.5, 2), [t_('63% is submerged, so the volume of water displaced is 0.63 \u00d7 1.39 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 533.5, 3), [t_('V'), sub('disp'), t_(' = 8.76 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 533.5, 4), [t_('floating, so the mass of the cylinder equals the mass of water displaced,')])
ink_line(p, Rb(p, 533.5, 5), [t_('m = \u03c1V = 1.0 \u00d7 10'), sup('3'), t_(' \u00d7 8.76 \u00d7 10'), sup('\u22126')])
ink_line(p, Rb(p, 533.5, 6), [t_('m = 8.76 \u00d7 10'), sup('\u22123'), t_(' kg \u2248 8.8 \u00d7 10'), sup('\u22123'), t_(' kg, as stated')])
# MS 15(b)(ii): volume of brass from rho = m/V, mass of same volume of gold,
# volume of water needed to float, comparison and conclusion
p = 16
ink_line(p, Rb(p, 162.4, 0), [t_('the volume of metal is the same for gold and brass, so V'), sub('m'), t_(' = m \u00f7 \u03c1'), sub('brass')])
ink_line(p, Rb(p, 162.4, 1), [t_('V'), sub('m'), t_(' = 8.76 \u00d7 10'), sup('\u22123'), t_(' \u00f7 8.7 \u00d7 10'), sup('3'), t_(' = 1.0 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 162.4, 2), [t_('the mass of the same volume of gold is  m'), sub('gold'), t_(' = \u03c1'), sub('gold'), t_('V'), sub('m'), t_(' = 19.3 \u00d7 10'), sup('3'), t_(' \u00d7 1.0 \u00d7 10'), sup('\u22126')])
ink_line(p, Rb(p, 162.4, 3), [t_('m'), sub('gold'), t_(' = 1.93 \u00d7 10'), sup('\u22122'), t_(' kg')])
ink_line(p, Rb(p, 162.4, 4), [t_('to float it would need to displace 1.93 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3'), t_(' of water, but even')])
ink_line(p, Rb(p, 162.4, 5), [t_('fully submerged it displaces only 1.39 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3'), t_(', so the gold sinks')])

# ---- p18-19 / Q16 (10): pinball launcher ----
# MS 16(a): Ek = 1/2 mv^2 = 3.84 x 10^-5 J
p = 17
ink_line(p, Rb(p, 471.0, 0), [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2'), t_(' = '), HALF, t_(' \u00d7 12 \u00d7 10'), sup('\u22123'), t_(' \u00d7 (8.0 \u00d7 10'), sup('\u22122'), t_(')'), sup('2')])
ink_line(p, Rb(p, 471.0, 1), [t_('E'), sub('k'), t_(' = 3.84 \u00d7 10'), sup('\u22125'), t_(' J \u2248 3.8 \u00d7 10'), sup('\u22125'), t_(' J, as stated')])
# MS 16(b): dEel = 1/2 F dx with dEel = Ek, F = 1.54 x 10^-3 N (ecf)
ink_line(p, Rb(p, 621.6, 0), [t_('all the stored elastic energy becomes kinetic energy,')])
ink_line(p, Rb(p, 621.6, 1), [t_('\u0394E'), sub('el'), t_(' = '), HALF, t_('F\u0394x = 3.84 \u00d7 10'), sup('\u22125'), t_(' J,  with \u0394x = 5.0 \u00d7 10'), sup('\u22122'), t_(' m')])
ink_line(p, Rb(p, 621.6, 2), [t_('F = 3.84 \u00d7 10'), sup('\u22125'), t_(' \u00f7 0.025')])
ink_line(p, Rb(p, 621.6, 3), [t_('F = 1.54 \u00d7 10'), sup('\u22123'), t_(' N')])
tail_value(p, T_(p, 0), [t_('1.54 \u00d7 10'), sup('\u22123'), t_(' N')])
# MS 16(c): F = k dx, k = 0.031 N m-1 (ecf)
p = 18
ink_line(p, Rb(p, 110.4, 0), [t_('Hooke\u2019s law gives F = k \u0394x, with F and \u0394x from (b)')])
ink_line(p, Rb(p, 110.4, 1), [t_('k = 1.54 \u00d7 10'), sup('\u22123'), t_(' \u00f7 5.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 110.4, 2), [t_('k = 0.031 N m'), sup('\u22121')])
light_line(p, Rb(p, 110.4, 3), '\u2248 0.03 N m\u207b\u00b9 (ecf from (b))')
tail_value(p, T_(p, 0), [t_('0.031 N m'), sup('\u22121')])
# (d) sketch: velocity against length of spring (the MS answer itself:
# decreasing positive gradient, starts at v = 0 and non-zero length, levels
# off horizontal at length = L, final velocity 8.0 cm/s and L - 5 marked)
pg = doc[p]
pg.draw_line((315, 443.5), (315, 449.5), color=INK, width=1.0)          # L-5 tick
note(pg, 300, 459.6, 'L \u2212 5', color=INK)
N = 16
P0, P1, P2, P3 = (315, 446.5), (326, 410), (331, 372), (347.4, 372)
pts = []
for i in range(N + 1):
    u = i / N
    xq = (1 - u) ** 3 * P0[0] + 3 * u * (1 - u) ** 2 * P1[0] + 3 * u ** 2 * (1 - u) * P2[0] + u ** 3 * P3[0]
    yq = (1 - u) ** 3 * P0[1] + 3 * u * (1 - u) ** 2 * P1[1] + 3 * u ** 2 * (1 - u) * P2[1] + u ** 3 * P3[1]
    pts.append((xq, yq))
for i in range(N):
    pg.draw_line(pts[i], pts[i + 1], color=INK, width=1.3)
pg.draw_line((347.4, 372), (390, 372), color=INK, width=1.3)            # levels off at L
dash(pg, 204, 372, 345, 372)
draw_seg(pg, 206, 368, [t_('8.0 cm s'), sup('\u22121')], 9.5, INK, 'wkR', REG)

# ---- p20-21 / Q17 (11): Stokes' law ----
# MS 17(a): small sphere, low speed, laminar flow (max 2)
p = 19
ink_line(p, Rb(p, 158.3, 0), [t_('Stokes\u2019 law is valid for a small sphere, moving at low speed,')])
ink_line(p, Rb(p, 158.3, 1), [t_('through laminar (steady, non-turbulent) flow.')])
# MS 17(b)(i): F = 6 pi eta r v = 1.6e-5 N, subtraction of two forces,
# resultant = 0.7 x 10^-5 N
ink_line(p, Rb(p, 366.8, 0), [t_('r = 4.5 \u00d7 10'), sup('\u22123'), t_(' \u00f7 2 = 2.25 \u00d7 10'), sup('\u22123'), t_(' m, and the drag is F = 6\u03c0\u03b7rv')])
ink_line(p, Rb(p, 366.8, 1), [t_('F = 6\u03c0 \u00d7 7.1 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.25 \u00d7 10'), sup('\u22123'), t_(' \u00d7 5.2 \u00d7 10'), sup('\u22123'), t_(' = 1.6 \u00d7 10'), sup('\u22125'), t_(' N')])
ink_line(p, Rb(p, 366.8, 2), [t_('the driving force and drag are opposite, so the resultant is their')])
ink_line(p, Rb(p, 366.8, 3), [t_('difference,  2.3 \u00d7 10'), sup('\u22125'), t_(' \u2212 1.6 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 366.8, 4), [t_('resultant = 0.7 \u00d7 10'), sup('\u22125'), t_(' N = 7 \u00d7 10'), sup('\u22126'), t_(' N')])
tail_value(p, T_(p, 0), [t_('7 \u00d7 10'), sup('\u22126'), t_(' N')])
# MS 17(b)(ii): F = 6 pi eta rv with F = 2.3e-5 N, v = 7.6 x 10^-3 m s-1
ink_line(p, Rb(p, 602.0, 0), [t_('at the maximum speed the resultant force is zero, so the drag is 2.3 \u00d7 10'), sup('\u22125'), t_(' N')])
ink_line(p, Rb(p, 602.0, 1), [t_('2.3 \u00d7 10'), sup('\u22125'), t_(' = 6\u03c0 \u00d7 7.1 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.25 \u00d7 10'), sup('\u22123'), t_(' \u00d7 v'), sub('max')])
ink_line(p, Rb(p, 602.0, 2), [t_('v'), sub('max'), t_(' = 2.3 \u00d7 10'), sup('\u22125'), t_(' \u00f7 3.01 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 602.0, 3), [t_('v'), sub('max'), t_(' = 7.6 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])
tail_value(p, T_(p, 1), [t_('7.6 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])
# MS 17(c): larger diameter gives larger drag at given speed; lower
# temperature so viscosity greater, greater viscosity larger drag; maximum
# speed decreases
p = 20
ink_line(p, Rb(p, 148.3, 0), [t_('a larger diameter gives a larger drag force at a given speed')])
ink_line(p, Rb(p, 148.3, 1), [t_('a lower temperature makes the liquid more viscous, so a greater')])
ink_line(p, Rb(p, 148.3, 2), [t_('viscosity gives a larger drag force at a given speed')])
ink_line(p, Rb(p, 148.3, 3), [t_('with the same constant driving force the larger drag is balanced at a')])
ink_line(p, Rb(p, 148.3, 4), [t_('lower speed')])
ink_line(p, Rb(p, 148.3, 5), [t_('so the maximum speed will decrease')])

# ---- p22-23 / Q18 (9): motorcyclist projectile ----
# MS 18(a): trigonometry, vx = 31.7 and vy = 14.8 m s-1
p = 21
ink_line(p, Rb(p, 342.4, 0), [t_('using trigonometry on the 35 m s'), sup('\u22121'), t_(' velocity at 25\u00b0 to the horizontal')])
ink_line(p, Rb(p, 342.4, 1), [t_('(marked on the diagram),  v'), sub('x'), t_(' = 35 cos 25\u00b0,  v'), sub('y'), t_(' = 35 sin 25\u00b0')])
tail_value(p, T_(p, 0), [t_('31.7 m s'), sup('\u22121')])
tail_value(p, T_(p, 1), [t_('14.8 m s'), sup('\u22121')])
# diagram ink: components constructed on the ramp diagram
pg = doc[p]
arrow(pg, 209.3, 127.7, 269.7, 127.7, INK, 1.0, 5)
arrow(pg, 269.7, 127.7, 269.7, 111.7, INK, 1.0, 5)
draw_seg(pg, 214, 142, [t_('v'), sub('x'), t_(' = 31.7 m s'), sup('\u22121')], 9.5, INK, 'wkR', REG)
draw_seg(pg, 275, 122, [t_('v'), sub('y'), t_(' = 14.8 m s'), sup('\u22121')], 9.5, INK, 'wkR', REG)
# MS 18(b): s = ux t for the 100 m crossing, s = uy t + 1/2 at^2 with a = -g,
# distance fallen 2.1 m, conclusion 2.1 < 3.0 so lands on the other side
p = 22
ink_line(p, Rb(p, 134.3, 0), [t_('horizontal, v'), sub('x'), t_(' is constant, so the time to cross the 100 m river is')])
ink_line(p, Rb(p, 134.3, 1), [t_('t = 100 \u00f7 31.7 = 3.15 s,  with v'), sub('x'), t_(' from (a)')])
ink_line(p, Rb(p, 134.3, 2), [t_('vertical in this time (down positive),  s = \u2212v'), sub('y'), t_('t + '), HALF, t_(' g t'), sup('2')])
ink_line(p, Rb(p, 134.3, 3), [t_('s = \u221214.8 \u00d7 3.15 + '), HALF, t_(' \u00d7 9.81 \u00d7 3.15'), sup('2')])
ink_line(p, Rb(p, 134.3, 4), [t_('s = \u221246.6 + 48.7 = +2.1 m fallen')])
ink_line(p, Rb(p, 134.3, 5), [t_('2.1 m < 3.0 m, so the rider lands on the other side of the river')])
light_line(p, Rb(p, 134.3, 6), 'or the time to descend 3.0 m is 3.21 s, and 3.15 s < 3.21 s, so he lands on the other side')
# MS 18(c): air resistance opposes the motion, decreases the time in the air
# (or horizontal deceleration / reduced height), horizontal distance reduced
ink_line(p, Rb(p, 454.0, 0), [t_('air resistance acts to oppose the motion of the motorcyclist')])
ink_line(p, Rb(p, 454.0, 1), [t_('so it decreases the time for which he is in the air, and it decelerates')])
ink_line(p, Rb(p, 454.0, 2), [t_('him in the horizontal direction, so his horizontal speed is reduced')])
ink_line(p, Rb(p, 454.0, 3), [t_('the horizontal distance travelled is therefore reduced, so he falls')])
ink_line(p, Rb(p, 454.0, 4), [t_('short of the far bank')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks =', CHECKS if CHECKS else 'none - all lines fit')
