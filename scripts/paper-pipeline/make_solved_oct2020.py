"""
WPH11/01 October 2020 - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Oct 2020),
    with the scheme's points linked using because / so / and
  * no invented explanations; light-blue lines quote the MS allow / accept /
    ecf notes
  * selective diagram ink where the MS awards it:
      Q11-13  moment/energy working aligned to the printed grid,
      Q16(b)  loading curve sketch starting from extension > 0 (the MS answer),
      Q17(a)  parabolic trajectory at ~30 deg (the MS answer) + graph guides
Space policy: answers fit the printed rows; unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-oct-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2020-oct-solved.pdf'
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
                    x = s['bbox'][2] + 6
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

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(n, d): return ('frac', (n, d))
HALF = fr([t_('1')], [t_('2')])
MS1 = ('t', ' m s' + '\u2212' + '1')

# =====================================================================
# SECTION A - crosses + reasons (MS: "X is not the correct answer as ...")
# =====================================================================
MCQ = [
    # (page, box_x, box_tops, answer_idx, reason lines)
    (1, 61.8, [195.8, 219.8, 243.8, 267.8], 2,
     ['joules, metres and watts',
      'are all units of scalars, so',
      'the vector unit is the',
      'newton, giving C']),
    (1, 61.8, [579.8, 603.8, 627.8, 651.8], 1,
     ['F and R are the forces the',
      'ramp exerts on the box, so',
      'their N3 partners act on the',
      'ramp, which is B']),
    (2, 66.0, [315.9, 339.9, 363.9, 387.9], 3,
     ['the drop from P to Q is 45 m,',
      'v\u00b2 = 2g \u00d7 45 = 90g, so D, as',
      'C is out by a factor of \u221a2',
      'and A, B subtract velocities']),
    (2, 66.0, [507.9, 531.9, 555.9, 579.9], 1,
     ['\u0394v = v_final \u2212 v_initial =',
      '20 \u2212 50 = \u221230 m s\u207b\u00b9, so B']),
    (3, 61.8, [651.8, 675.8, 699.9, 723.9], 3,
     ['R joins the tail of P to the',
      'head of Q, nose to tail, so',
      'A and B point the wrong way',
      'and C is the wrong diagonal']),
    (4, 66.0, [111.8, 135.8, 171.8, 207.8], 3,
     ['efficiency = useful \u00f7 input,',
      '0.68 = 120 \u00f7 E, so E = 120 \u00f7',
      '0.68, which is D, since A and',
      'C add a spurious factor 100']),
    (4, 66.0, [351.9, 375.9, 399.9, 423.9], 1,
     ['from rest, s = \u00bdgt\u00b2 gives',
      'g = 2s \u00f7 t\u00b2, needing only s',
      'and t, because a velocity',
      'needs two measurements']),
    (4, 66.0, [567.9, 603.9, 639.9, 675.9], 2,
     ['W = \u00bdF\u0394x with F = \u03c3A, so',
      'W = \u00bd\u03c3A\u0394x, giving C, since',
      '\u03c3 \u00f7 A does not give a force']),
    (5, 61.8, [231.8, 255.8, 279.8, 303.8], 1,
     ['the graph starts from zero,',
      'so C and D are out, and the',
      'areas above and below the',
      't axis are not equal, so B']),
    (5, 61.8, [639.8, 663.8, 687.8, 711.9], 2,
     ['B and D have straight lines,',
      'so no velocity change, and A',
      'needs a huge velocity to',
      'change s instantly, giving C']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B - written into the printed answer spaces (MS pages 7-17)
# =====================================================================

# ---- p7 / Q11 (7): car journey, linked chain (a) -> (b) -> (c) ----
# MS 11(a): P = energy/time = 32e6 x 65 / (8 x 3600) = 72.2 kW
p = 6
ink_line(p, Rb(p, 190, 0), [t_('energy used = 32 MJ per litre \u00d7 65 litres = 2080 MJ')])
ink_line(p, Rb(p, 190, 1), [t_('journey time = 8 \u00d7 3600 = 28 800 s')])
ink_line(p, Rb(p, 190, 2), [t_('P = energy \u00f7 time = 2080 \u00d7 10'), sup('6'), t_(' \u00f7 28 800')])
ink_line(p, Rb(p, 190, 3), [t_('P = 72.2 kW \u2248 72 kW, as stated')])
# MS 11(b): dW = F ds, power = energy/time, P = 53.2 kW
ink_line(p, Rb(p, 390, 0), [t_('using the 28 800 s journey time from (a),  \u0394W = F\u0394s = 2100 \u00d7 730 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 390, 1), [t_('\u0394W = 1.53 \u00d7 10'), sup('9'), t_(' J')])
ink_line(p, Rb(p, 390, 2), [t_('power = energy \u00f7 time = 1.53 \u00d7 10'), sup('9'), t_(' \u00f7 28 800')])
ink_line(p, Rb(p, 390, 3), [t_('P = 53.2 kW \u2248 53 kW, as stated')])
# MS 11(c): efficiency = useful output / total input = 0.74 (ECF)
ink_line(p, Rb(p, 598, 0), [t_('efficiency = useful power output \u00f7 total power input')])
ink_line(p, Rb(p, 598, 1), [t_('using (a) and (b),  efficiency = 53 \u00f7 72 = 0.74')])
light_line(p, Rb(p, 598, 2), 'ecf from (a) and (b), 0.71 to 0.76 accepted')
tail_value(p, T(p, 0), [t_('0.74')])

# ---- p8 / Q12 (5): unicycle, R vs W ----
# MS 12(a): W is the weight and R the push/reaction from the ground; R and W
# are different types of force / act on the same object; not an N3 pair
p = 7
ink_line(p, Rb(p, 445, 0), [t_('W is the weight of the rider and unicycle, and R is the push (normal')])
ink_line(p, Rb(p, 445, 1), [t_('contact reaction force) from the ground')])
ink_line(p, Rb(p, 445, 2), [t_('R and W are different types of force and they act on the same object,')])
ink_line(p, Rb(p, 445, 3), [t_('so they cannot be a Newton\u2019s third law pair')])
ink_line(p, Rb(p, 445, 4), [t_('R\u2019s partner is the push of the unicycle on the ground, and W\u2019s partner')])
ink_line(p, Rb(p, 445, 5), [t_('is the gravitational pull of the unicycle on the Earth')])
# MS 12(b): resultant vertical force zero so same height; constant forward
# speed because resultant horizontal force is zero
ink_line(p, Rb(p, 665, 0), [t_('the resultant vertical force is zero, so the unicycle remains at the')])
ink_line(p, Rb(p, 665, 1), [t_('same height (no vertical acceleration)')])
ink_line(p, Rb(p, 665, 2), [t_('it moves at a constant forward speed because the resultant horizontal')])
ink_line(p, Rb(p, 665, 3), [t_('force is zero, the forward friction balancing the backward drag')])

# ---- p10 / Q13(a) (3): identify X, Y, Z ----
# MS: X the tension of the wire on the flagpole; Y the push (reaction) of the
# hinge on the flagpole; Z the weight (gravity) of the flagpole
p = 9
ink_line(p, 603.7, [t_('the pull (tension) of the wire on the flagpole')], x=62)
ink_line(p, 631.9, [t_('the push (reaction) of the hinge on the flagpole')], x=62)
ink_line(p, 660.1, [t_('the weight of the flagpole (force of gravity on it)')], x=62)

# ---- p11 / Q13(b) (3): will the wire break? ----
# MS: moment = Fx, principle of moments, T = 323 N < 350 N so no;
# or weight moment 88.3 < 95.8 N m max from wire
p = 10
ink_line(p, Rb(p, 240, 0), [t_('taking moments about the hinge, with the weight at the centre 0.6 m')])
ink_line(p, Rb(p, 240, 1), [t_('from it, W = 15 \u00d7 9.81 = 147 N, so the moment of the weight = 147 \u00d7 0.6')])
ink_line(p, Rb(p, 240, 2), [t_('moment = F x, and only T sin 20\u00b0 (perpendicular to the pole) has a')])
ink_line(p, Rb(p, 240, 3), [t_('moment about the hinge, acting at 0.8 m')])
ink_line(p, Rb(p, 240, 4), [t_('the principle of moments gives  T sin 20\u00b0 \u00d7 0.8 = 88.3')])
ink_line(p, Rb(p, 240, 5), [t_('T = 88.3 \u00f7 (0.8 \u00d7 sin 20\u00b0) = 323 N < 350 N, so the wire will not break')])
light_line(p, Rb(p, 240, 6), 'or the maximum moment from the wire is 350 \u00d7 0.8 \u00d7 sin 20\u00b0 = 95.8 N m > 88.3 N m')

# ---- p12 / Q14 (6, starred): skydiver a-t graph, fully linked ----
# MS indicative content: acceleration maximum (= g) initially; as velocity
# increases air resistance increases; resultant decreases to zero at terminal
# velocity; at t1 air resistance greater than weight; decelerates (resultant
# upwards); second terminal velocity lower because drag = weight at lower v
p = 11
lines14 = [
    [t_('just after the jump the only force is her weight, so the acceleration')],
    [t_('is at its maximum, g, and the graph starts at 9.8 m s'), sup('\u22122')],
    [t_('as her velocity increases the air resistance increases')],
    [t_('so the resultant force decreases until it becomes zero and she')],
    [t_('reaches her terminal velocity')],
    [t_('at t'), sub('1'), t_(' the air resistance increases and becomes greater than the weight')],
    [t_('so there is a resultant force upwards and she decelerates')],
    [t_('as her speed drops, the drag drops with it, so the resultant force')],
    [t_('shrinks back towards zero')],
    [t_('the second terminal velocity is lower because the air resistance')],
    [t_('equals the weight at a lower velocity (bigger area, same drag)')],
]
for i, segs in enumerate(lines14):
    ink_line(p, Rb(p, 320, i), segs)

# ---- p14 / Q15(a)(i) + (a)(ii) ----
# MS 15(a)(i): sphere accelerating initially, needs distance to reach
# terminal velocity before timing begins
p = 13
ink_line(p, Rb(p, 430, 0), [t_('just after entering the oil the sphere is still accelerating, since drag')])
ink_line(p, Rb(p, 430, 1), [t_('plus upthrust are smaller than the weight, so its speed is not constant')])
ink_line(p, Rb(p, 430, 2), [t_('the top band is below the surface so that the sphere falls far enough')])
ink_line(p, Rb(p, 430, 3), [t_('to reach terminal velocity before the timing begins')])
# MS 15(a)(ii): more than one distance timed, average calculated; or compare
# to determine whether terminal velocity achieved
ink_line(p, Rb(p, 620, 0), [t_('the third band enables more than one distance to be timed, so the two')])
ink_line(p, Rb(p, 620, 1), [t_('times can be compared to determine whether terminal velocity is')])
ink_line(p, Rb(p, 620, 2), [t_('achieved, and an average value for the time can be calculated')])

# ---- p15 / Q15(b) (5): Stokes' terms ----
# MS: weight of the solid sphere; weight of oil displaced (upthrust);
# viscous drag; temperature above 24 C (or diameter/time/distance errors)
p = 14
ink_line(p, Rb(p, 280, 0), [t_('the weight of the solid sphere')])
ink_line(p, Rb(p, 345, 0), [t_('the weight of the oil displaced by the sphere (the upthrust)')])
ink_line(p, Rb(p, 415, 0), [t_('the viscous drag force on the sphere')])
ink_line(p, Rb(p, 555, 0), [t_('the temperature of the oil was greater than 24 \u00b0C, so its viscosity')])
ink_line(p, Rb(p, 555, 1), [t_('was smaller (viscosity falls as temperature rises)')])
light_line(p, 604, 'or the measured diameter was too small, the time too short, or the band distance too long')

# ---- p16 / Q16(a)(i) (1): point K ----
# MS: K is the limit of proportionality (Hooke's law obeyed before, not after)
p = 15
ink_line(p, Rb(p, 635, 0), [t_('K is the limit of proportionality, because up to K the force is')])
ink_line(p, Rb(p, 635, 1), [t_('proportional to the extension and beyond K it no longer is')])

# ---- p17 / Q16(a)(ii)(iii) (3) + sketch (b) ----
# MS 16(a)(ii): beyond L the spring behaves plastically, no longer returns to
# original length; 16(a)(iii): spring constant (stiffness) is smaller
p = 16
ink_line(p, Rb(p, 105, 0), [t_('beyond point L the spring behaves plastically, so it will no longer')])
ink_line(p, Rb(p, 105, 1), [t_('return to its original length when the deforming force is removed')])
ink_line(p, Rb(p, 280, 0), [t_('the unloading line is less steep, so the spring constant (stiffness) is')])
ink_line(p, Rb(p, 280, 1), [t_('smaller, and the same force now gives a bigger extension')])
# (b) MS: same shape graph but starting from an extension > 0
pg = doc[p]
pg.draw_line((287.0, 565.7), (334.0, 492.0), color=INK, width=1.4)
pg.draw_line((334.0, 492.0), (362.0, 455.0), color=INK, width=1.4)

# ---- p18 / Q16(c) (4): springs in series ----
# MS: same force through both springs; same extension; total extension
# doubled (or force halved); F = k dx so k is halved
p = 17
ink_line(p, Rb(p, 315, 0), [t_('the same force acts through both springs, and both springs have the')])
ink_line(p, Rb(p, 315, 1), [t_('same extension')])
ink_line(p, Rb(p, 315, 2), [t_('in this combination the total extension is doubled, so the force')])
ink_line(p, Rb(p, 315, 3), [t_('needed for the same total extension is halved')])
ink_line(p, Rb(p, 315, 4), [t_('from F = k \u0394x, k is proportional to 1 \u00f7 \u0394x, so k is halved')])

# ---- p20 / Q17(a)(i): draw trajectory; (a)(ii) launch speed ----
# MS 17(a)(i): initial angle ~30 deg with approximately parabolic shape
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
# MS 17(a)(ii): v^2 = u^2 + 2as with u sin 30 the vertical component, u = 57
ink_line(p, Rb(p, 390, 0), [t_('at the top the vertical velocity is zero, so v\u00b2 = u\u00b2 + 2as gives')])
ink_line(p, Rb(p, 390, 1), [t_('0 = (u sin 30\u00b0)'), sup('2'), t_(' \u2212 2 \u00d7 9.81 \u00d7 42, with u sin 30\u00b0 the initial vertical')])
ink_line(p, Rb(p, 390, 2), [t_('component, so u sin 30\u00b0 = 28.7'), MS1])
ink_line(p, Rb(p, 390, 3), [t_('u = 28.7 \u00f7 sin 30\u00b0 = 57.4'), MS1, t_(' \u2248 57'), MS1, t_(', as stated')])

# ---- p21 / Q17(a)(iii) (4) + (b) (1) ----
# MS 17(a)(iii): trig for horizontal component, equations of motion for the
# time of flight, v = s/t for range, comparison and conclusion
p = 20
ink_line(p, Rb(p, 170, 0), [t_('from (a)(ii) the launch speed is 57.4'), MS1, t_(', so the horizontal component')])
ink_line(p, Rb(p, 170, 1), [t_('(by trigonometry) is u cos 30\u00b0 = 57.4 \u00d7 cos 30\u00b0 = 49.7'), MS1])
ink_line(p, Rb(p, 170, 2), [t_('time of flight from the vertical motion,  0 = 28.7 t \u2212 '), HALF, t_(' \u00d7 9.81 \u00d7 t'), sup('2')])
ink_line(p, Rb(p, 170, 3), [t_('t = 2 \u00d7 28.7 \u00f7 9.81 = 5.85 s')])
ink_line(p, Rb(p, 170, 4), [t_('horizontal distance,  s = v \u00d7 t = 49.7 \u00d7 5.85 = 291 m')])
ink_line(p, Rb(p, 170, 5), [t_('the boat is 8.2 km away and the flare travels 0.29 km towards it, so')])
ink_line(p, Rb(p, 170, 6), [t_('the closest it gets is 8.2 \u2212 0.29 = 7.91 km < 8.0 km, so the flare')])
ink_line(p, Rb(p, 170, 7), [t_('can just be seen from the rescue boat')])
# MS 17(b): air resistance is ignored / presumed negligible
ink_line(p, Rb(p, 520, 0), [t_('air resistance (drag) on the flare is ignored, presumed negligible, so')])
ink_line(p, Rb(p, 520, 1), [t_('g is the only acceleration and the horizontal velocity stays constant')])

# ---- p22 / Q18(a) (3): momentum ----
# MS: p = mv, conservation of momentum, v = 6.3 m s-1
p = 21
ink_line(p, Rb(p, 368, 0), [t_('p = m v, and momentum is conserved, so p before = p after')])
ink_line(p, Rb(p, 368, 1), [t_('p before = 0.17 \u00d7 1.6 = 0.272 kg m s'), sup('\u22121')])
ink_line(p, Rb(p, 368, 2), [t_('p after = 0.17 \u00d7 0.3 + 0.035 \u00d7 v = 0.051 + 0.035 v')])
ink_line(p, Rb(p, 368, 3), [t_('0.272 = 0.051 + 0.035 v,  so  v = 0.221 \u00f7 0.035 = 6.3'), MS1])
tail_value(p, T(p, 0), [t_('6.3'), MS1])

# ---- p23 / Q18(b) (6): friction on the ramp ----
# MS: Ek = 1/2 mv^2, sin 30 for height, Egrav = mgh, W = Fd, conservation of
# energy Ek = Egrav + W, FF = 6.6 N
p = 22
ink_line(p, Rb(p, 160, 0), [t_('at the bottom of the ramp the kinetic energy is  E'), sub('k'), t_(' = '), HALF, t_(' m v'), sup('2'), t_(' = '), HALF, t_(' \u00d7 0.035 \u00d7 5.0'), sup('2')])
ink_line(p, Rb(p, 160, 1), [t_('E'), sub('k'), t_(' = 0.44 J')])
ink_line(p, Rb(p, 160, 2), [t_('the disc climbs 6.5 cm along the 30\u00b0 ramp, so sin 30\u00b0 gives the height,')])
ink_line(p, Rb(p, 160, 3), [t_('h = 0.065 \u00d7 sin 30\u00b0 = 0.0325 m, and  E'), sub('grav'), t_(' = mgh = 0.011 J')])
ink_line(p, Rb(p, 160, 4), [t_('by conservation of energy,  E'), sub('k'), t_(' = E'), sub('grav'), t_(' + W, where W = F'), sub('f'), t_(' d')])
ink_line(p, Rb(p, 160, 5), [t_('0.44 = 0.011 + F'), sub('f'), t_(' \u00d7 0.065')])
ink_line(p, Rb(p, 160, 6), [t_('F'), sub('f'), t_(' = (0.44 \u2212 0.011) \u00f7 0.065 = 6.6 N')])
light_line(p, Rb(p, 160, 7), 'check by N2, a = v\u00b2 \u00f7 2s = 192 m s\u207b\u00b2, F_res = ma = 6.7 N, minus m g sin 30\u00b0 = 0.2 N gives 6.5 N')
tail_value(p, T(p, 0), [t_('6.6 N')])

# ---- p24 / Q19(a) (4): sag ----
# MS 19(a)(i): distance between pylons (or weight of cable)
p = 23
ink_line(p, Rb(p, 360, 0), [t_('the distance between the pylons (or the weight of the cable), since a')])
ink_line(p, Rb(p, 360, 1), [t_('longer or heavier span hangs further and the sag grows')])
# MS 19(a)(ii): Mg = 2T sin th; as sag increases th increases; T decreases
ink_line(p, Rb(p, 480, 0), [t_('the weight of the half-span of cable is supported by the tensions at')])
ink_line(p, Rb(p, 480, 1), [t_('the two pylons, so vertically  Mg = 2T sin \u03b8')])
ink_line(p, Rb(p, 480, 2), [t_('as the sag increases \u03b8 increases, for a constant weight')])
ink_line(p, Rb(p, 480, 3), [t_('so sin \u03b8 increases, and hence T decreases')])

# ---- p25 / Q19(b)(i) (2): Young modulus from graph ----
# MS: gradient from the 0 to 300 MPa region, Esteel = 1.5 to 1.8 x 10^11 Pa
p = 24
ink_line(p, Rb(p, 500, 0), [t_('on the straight part of the steel graph (region 0 to 300 MPa), a stress')])
ink_line(p, Rb(p, 500, 1), [t_('of 100 MPa gives a strain of 0.0006 (see guides on the graph)')])
ink_line(p, Rb(p, 500, 2), [t_('E = stress \u00f7 strain = 100 \u00d7 10'), sup('6'), t_(' \u00f7 0.0006 = 1.7 \u00d7 10'), sup('11'), t_(' Pa')])
ink_line(p, Rb(p, 500, 3), [t_('\u2248 2 \u00d7 10'), sup('11'), t_(' Pa, as required')])
light_line(p, 618, 'accepted 1.5 to 1.8 \u00d7 10\u00b9\u00b9 Pa')
# graph-reading guides: dashed lines from (0.0006, 100 MPa) to both axes + point
pg = doc[p]
gx = 165.9 + 56.68 * (0.0006 / 0.005)
gy = 400.3 - 0.2834 * 100
pg.draw_line((gx, 400.3), (gx, gy), color=LIGHT, width=0.8, dashes='[2 2] 0')
pg.draw_line((165.9, gy), (gx, gy), color=LIGHT, width=0.8, dashes='[2 2] 0')
pg.draw_circle((gx, gy), 1.3, color=None, fill=INK)
pg.insert_text((166, 430), '0.0006', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p26 / Q19(b)(ii)(iii) (5): stress + steel core comment ----
# MS 19(b)(ii): sigma = F/A, stress = 73 MPa
# MS 19(b)(iii): strain of steel from graph (0.0005, dE 0.14 m), comparison,
# steel reduces the total extension/sag
p = 25
ink_line(p, Rb(p, 165, 0), [t_('each metre of cable pulls with 0.62 N, so the tension in a 270 m span is')])
ink_line(p, Rb(p, 165, 1), [t_('F = 0.62 \u00d7 270 = 167 N')])
ink_line(p, Rb(p, 165, 2), [t_('\u03c3 = F \u00f7 A = 167 \u00f7 (2.3 \u00d7 10'), sup('\u22126'), t_(') = 72.8 MPa \u2248 73 MPa')])
ink_line(p, Rb(p, 165, 3), [t_('\u2248 70 MPa, as required')])
ink_line(p, Rb(p, 370, 0), [t_('from the graph, steel at 73 MPa strains about 5 \u00d7 10'), sup('\u22124'), t_(', so a steel')])
ink_line(p, Rb(p, 370, 1), [t_('strand would extend  \u0394e = \u03b5 l = 5 \u00d7 10'), sup('\u22124'), t_(' \u00d7 270 \u2248 0.14 m')])
ink_line(p, Rb(p, 370, 2), [t_('the aluminium strands extend 0.95 m, a strain of 0.95 \u00f7 270 =')])
ink_line(p, Rb(p, 370, 3), [t_('3.5 \u00d7 10'), sup('\u22123'), t_(', much larger than the steel strain for the same stress')])
ink_line(p, Rb(p, 370, 4), [t_('so aluminium alone would let the cable sag far too much, and the')])
ink_line(p, Rb(p, 370, 5), [t_('stiffer steel core reduces the total extension and the sag')])

# =====================================================================
# font subsetting + save
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('width overflows =', CHECKS if CHECKS else 'none')
print('saved', OUT)
import os
print('size =', os.path.getsize(OUT))
