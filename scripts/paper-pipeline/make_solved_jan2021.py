"""
WPH11/01 January 2021 - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Jan 2021),
    with the scheme's points linked using because / so / and
  * no invented explanations; light-blue lines quote the MS allow / accept /
    ecf notes
  * selective diagram ink where the MS awards it:
      Q11(a)  three downward arrows + reaction at the pivot (MS 11(a)),
      Q13(b)  mini trajectory sketch clearing the bar,
      Q16     gradient guides, triangle shading and square counting on the graph,
      Q17(b)  force triangle for the knot,
      Q18(a)  scaled W and D arrows on the bead (MS: weight and drag downwards)
Space policy: answers fit the printed rows; unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2021-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2021-jan-solved.pdf'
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

T = lambda pno, i: TAILS[pno][i]

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))
HALF = fr([t_('1')], [t_('2')])
MS1 = ('t', ' m s\u22121')

# =====================================================================
# SECTION A - crosses + reasons (MS: "X is incorrect because ...")
# =====================================================================
MCQ = [
    # (page-idx, box_x, box_tops, answer_idx, reason lines)
    (1, 61.8, [231.8, 279.8, 327.8, 375.8], 2,
     ['v\u00b2 = u\u00b2 + 2as gives',
      'a = 25\u00b2 \u00f7 (2 \u00d7 20), so C,',
      'because the velocity is',
      'squared and 2s is used']),
    (1, 61.8, [519.8, 543.8, 567.8, 591.8], 2,
     ['the energy dissipated is',
      'mgh \u2212 \u00bdmv\u00b2, so C, because',
      'it cannot be negative and',
      'the k.e. must be included']),
    (2, 66.4, [435.8, 459.8, 483.8, 507.8], 3,
     ['the gradient of the v graph',
      'is a, which starts at zero',
      'and increases, so D, as the',
      'others are constant or fall']),
    (3, 61.8, [171.8, 195.8, 219.8, 243.8], 1,
     ['from rest, s = \u00bdgt\u00b2 gives',
      '2s = gt\u00b2, so a graph of 2s',
      'against t\u00b2 has gradient g,',
      'which is B, not g/2 or 2/g']),
    (3, 61.8, [363.8, 387.8, 411.8, 435.8], 2,
     ['breaking stress, density and',
      'Young modulus are material',
      'properties, independent of',
      'dimensions, which gives C']),
    (3, 61.8, [579.8, 603.8, 627.8, 651.8], 0,
     ['momentum is a vector, so the',
      'total is not the sum of the',
      'magnitudes, and the greater',
      'leftward momentum gives A']),
    (4, 66.4, [375.8, 399.8, 423.8, 447.8], 2,
     ['terminal velocity is reached',
      'deep in the oil at X and Y,',
      'since the bearing is not yet',
      'in the oil at V or W']),
    (5, 61.8, [87.8, 111.8, 135.8, 159.8], 2,
     ['momentum has a direction,',
      'so it is the vector, while',
      'density, k.e. and viscosity',
      'are all scalars, giving C']),
    (5, 61.8, [243.8, 267.8, 291.8, 315.8], 1,
     ['they do act in opposite',
      'directions, are one type and',
      'have equal magnitude, so the',
      'false one is the same body']),
    (5, 61.8, [459.8, 507.8, 555.8, 603.8], 2,
     ['time = distance \u00f7 speed, so',
      'A and B are wrong, and in D',
      'the powers of ten are wrong,',
      'leaving C']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B - written into the printed answer spaces (MS pages 7-13)
# =====================================================================

# ---- p8 / Q11 (5): plank in equilibrium ----
p = 7
# (a) add forces to the diagram: three downward + reaction at pivot
# (MS: three downward arrows for people and weight; upward reaction at pivot)
pg = doc[p]
for xarr, lab, ly, lx in [(188.0, '950 N', 302.0, 196.0),
                          (278.2, '650 N', 296.0, 284.0),
                          (300.8, '250 N', 312.0, 309.0)]:
    arrow(pg, xarr, 285.0, xarr, 309.0, INK, 1.4)
    pg.insert_text((lx, ly), lab, fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
arrow(pg, 234.7, 346.0, 234.7, 331.0, INK, 1.4)
pg.insert_text((241.5, 344.0), 'R', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
# (b) MS: moment = Fx, principle of moments, x = (0.9 x 950 - 1.1 x 250)/650
ink_line(p, Rb(p, 446.5, 0), [t_('moments about the pivot, with the plank uniform so its 250 N weight')])
ink_line(p, Rb(p, 446.5, 1), [t_('acts at its centre, 2.0 \u2212 0.90 = 1.10 m from the pivot, other side')])
ink_line(p, Rb(p, 446.5, 2), [t_('the principle of moments gives 650x + 250 \u00d7 1.10 = 950 \u00d7 0.90')])
ink_line(p, Rb(p, 446.5, 3), [t_('650x = 855 \u2212 275 = 580,  so  x = 580 \u00f7 650')])
tail_value(p, T(p, 0), [t_('0.89 m')])

# ---- p9 / Q12 (6): moving walkway, linked (a) -> (b) ----
# MS 12(a): dEgrav = mg dh with dh by trigonometry, P = 180 W
p = 8
ink_line(p, Rb(p, 387.4, 0), [t_('each second the passenger is carried 0.51 m along the slope, so she')])
ink_line(p, Rb(p, 387.4, 1), [t_('is lifted \u0394h = 0.51 \u00d7 sin 30\u00b0 = 0.255 m per second')])
ink_line(p, Rb(p, 387.4, 2), [t_('work done per second,  \u0394E'), sub('grav'), t_(' = m g \u0394h = 72 \u00d7 9.81 \u00d7 0.255')])
ink_line(p, Rb(p, 387.4, 3), [t_('P = 180 W')])
ink_line(p, Rb(p, 387.4, 4), [t_('\u2248 200 W to 1 s. f., as the question states')])
# MS 12(b): efficiency = useful output / total input, input = 3500 W
ink_line(p, Rb(p, 602.3, 0), [t_('from (a), each passenger needs 180 W of useful power')])
ink_line(p, Rb(p, 602.3, 1), [t_('15 passengers, so the useful power output = 15 \u00d7 180 = 2700 W')])
ink_line(p, Rb(p, 602.3, 2), [t_('efficiency = useful power output \u00f7 total power input')])
ink_line(p, Rb(p, 602.3, 3), [t_('input = 2700 \u00f7 0.78 = 3460 W \u2248 3500 W')])
tail_value(p, T(p, 0), [t_('3500 W')])
light_line(p, Rb(p, 602.3, 4), '3.4 to 3.5 kW accepted (ecf from (a))')

# ---- p10 / Q13(a) (3): show u ≈ 17 m/s ----
# MS: v^2 = u^2 + 2as, uV = u sin 35, u = 17.3 m s-1
p = 9
ink_line(p, Rb(p, 276.7, 0), [t_('at the top the vertical velocity is zero, so v\u00b2 = u\u00b2 + 2as gives')])
ink_line(p, Rb(p, 276.7, 1), [t_('0 = uv'), sup('2'), t_(' \u2212 2 \u00d7 9.81 \u00d7 5.0,  so  uv'), sup('2'), t_(' = 98.1')])
ink_line(p, Rb(p, 276.7, 2), [t_('uv = '), rt('98.1'), t_(' = 9.9'), MS1, t_(', the vertical component of the launch speed')])
ink_line(p, Rb(p, 276.7, 3), [t_('uv = u sin 35\u00b0,  so  u = 9.9 \u00f7 sin 35\u00b0 = 17.3'), MS1])
ink_line(p, Rb(p, 276.7, 4), [t_('\u2248 17'), MS1, t_(', as the question states')])

# ---- p11 / Q13(b) (5): deduce whether 17.0 m/s scores + mini sketch ----
# MS: uH = u cos 35, t = s/uH, s = ut + 1/2 at^2 with uV = u sin 35, a = -g,
# height 3.2 m, comparison consistent with the calculation
p = 10
ink_line(p, Rb(p, 315.0, 0), [t_('the value to test is u = 17.0'), MS1, t_(', compared with the 3.00 m bar')])
ink_line(p, Rb(p, 315.0, 1), [t_('horizontal,  u'), sub('H'), t_(' = 17.0 \u00d7 cos 35\u00b0 = 13.9'), MS1, t_(', constant (no air resistance)')])
ink_line(p, Rb(p, 315.0, 2), [t_('time to cover the 22.0 m,  t = 22.0 \u00f7 13.9 = 1.58 s')])
ink_line(p, Rb(p, 315.0, 3), [t_('vertical,  u'), sub('V'), t_(' = 17.0 \u00d7 sin 35\u00b0 = 9.8'), MS1, t_(', and with a = \u22129.81 m s'), sup('\u22122'), t_(',')])
ink_line(p, Rb(p, 315.0, 4), [t_('s = u'), sub('V'), t_('t \u2212 '), HALF, t_(' g t'), sup('2'), t_(' = 9.8 \u00d7 1.58 \u2212 '), HALF, t_(' \u00d7 9.81 \u00d7 1.58'), sup('2')])
ink_line(p, Rb(p, 315.0, 5), [t_('s = 15.5 \u2212 12.3 = 3.2 m')])
ink_line(p, Rb(p, 315.0, 6), [t_('3.2 m > 3.00 m, so the ball clears the bar (sketch at right)')])
ink_line(p, Rb(p, 315.0, 7), [t_('an initial speed of 17.0'), MS1, t_(' is just sufficient to score')])
light_line(p, Rb(p, 315.0, 8), 'with u = 17.3 from (a) the height is 3.3 m, the same conclusion')
# mini sketch: trajectory clearing the bar (vertical scale exaggerated)
pg = doc[p]
gx, gtop, gbar = 540.0, 402.0, 440.0   # goal post x, post top, bar y
gy0 = 470.0                             # ground y
pg.draw_line((gx, gy0), (gx, gtop), color=INK, width=1.0)
pg.draw_line((478.0, gy0), (gx + 6, gy0), color=INK, width=1.0)
pg.draw_line((478.0, gbar), (gx + 6, gbar), color=LIGHT, width=0.8, dashes='[2 2] 0')
# quadratic trajectory from (482, 468) to ball at goal (gx, 436)
bx0, by0 = 482.0, 467.0
bx1, by1 = gx, 436.0
peakx, peaky = 511.0, 421.0
N = 14
pts = []
for i in range(N + 1):
    u = i / N
    xq = bx0 + (bx1 - bx0) * u
    yq = (1 - u) ** 2 * by0 + 2 * u * (1 - u) * peaky + u ** 2 * by1
    pts.append((xq, yq))
for i in range(N):
    pg.draw_line(pts[i], pts[i + 1], color=INK, width=1.2)
pg.insert_text((483.0, 452.0), '3.00 m', fontsize=8.6, fontname='wkR', fontfile=REG, color=LIGHT)
pg.insert_text((495.0, 415.0), 'ball at 3.2 m', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p13 / Q14(a)(i) (4): show v ≈ 37 m/s ----
# MS: rho = m/V gives V/t, A = pi r^2, volume per second = A x speed, 37.1
p = 11
ink_line(p, Rb(p, 523.0, 0), [t_('using \u03c1 = m \u00f7 V, the volume pumped per second is V/t = 300 \u00f7 1030')])
ink_line(p, Rb(p, 523.0, 1), [t_('V/t = 0.291 m'), sup('3'), t_(' s'), sup('\u22121')])
ink_line(p, Rb(p, 523.0, 2), [t_('cross-section of the 10.0 cm pipe,  A = \u03c0r\u00b2 = \u03c0 \u00d7 (0.050)\u00b2 = 7.85 \u00d7 10'), sup('\u22123'), t_(' m'), sup('2')])
ink_line(p, Rb(p, 523.0, 3), [t_('the volume passing in one second is the cross-section times the speed')])
ink_line(p, Rb(p, 523.0, 4), [t_('so  v = (V/t) \u00f7 A = 0.291 \u00f7 7.85 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 523.0, 5), [t_('v = 37.1'), MS1])
ink_line(p, Rb(p, 523.0, 6), [t_('\u2248 37'), MS1, t_(', as the question states')])

# ---- p13 / Q14(a)(ii) (2) + (b) (2) + (c) (3) ----
# MS 14(a)(ii): p = mv, rate of change of momentum = 1.1 x 10^4 (ecf)
p = 12
ink_line(p, Rb(p, 126.9, 0), [t_('p = m v, and each second 300 kg of stationary water leaves at the')])
ink_line(p, Rb(p, 126.9, 1), [t_('speed from (a)(i), so the rate of change of momentum = 300 \u00d7 37.1')])
tail_value(p, T(p, 0), [t_('1.1 \u00d7 10'), sup('4'), t_(' N')])
# MS 14(b): pump applies a forward force to the water; by Newton 3 the water
# applies an equal and opposite force to the pump
ink_line(p, Rb(p, 301.5, 0), [t_('the pump applies a forward force to the water')])
ink_line(p, Rb(p, 301.5, 1), [t_('by Newton\u2019s third law the water applies an equal and opposite force')])
ink_line(p, Rb(p, 301.5, 2), [t_('to the pump, in the opposite direction to the flow of the water')])
# MS 14(c): initially drag = forward force; pump gives resultant backwards
# so boat slows; drag less as it slows until forces balance again
ink_line(p, Rb(p, 542.1, 0), [t_('initially the speed is constant because the drag force equals the')])
ink_line(p, Rb(p, 542.1, 1), [t_('forward force of the engine')])
ink_line(p, Rb(p, 542.1, 2), [t_('turning on the pump gives a resultant force backwards, so the boat slows')])
ink_line(p, Rb(p, 542.1, 3), [t_('the drag force becomes less as the boat slows, until the forces')])
ink_line(p, Rb(p, 542.1, 4), [t_('balance again and the boat moves at a new, lower constant speed')])

# ---- p14 diagram note: where a = 0 (end of stage 2) ----
pg = doc[13]
pg.insert_text((338.0, 466.0), 'a = 0 here, cord pull = W, KE max',
               fontsize=8.6, fontname='wkR', fontfile=REG, color=LIGHT)

# ---- p15 / Q15 (6, starred): bungee KE in terms of work done ----
# MS indicative content: stage 1 k.e. increasing because work done by
# gravitational force; stage 2 k.e. increasing at a decreasing rate because
# work is done on the cord as it stretches; stage 3 k.e. decreasing because
# work is done on the cord at a greater rate than gravity does work on the
# jumper; comes to rest when total work by gravity = work stretching cord
p = 14
lines15 = [
    [t_('in stage 1 the kinetic energy of the jumper is increasing')],
    [t_('because work is done on him by the gravitational force')],
    [t_('in stage 2 the kinetic energy is still increasing, but at a decreasing')],
    [t_('rate, because work is now also done on the cord as it stretches')],
    [t_('in stage 3 the kinetic energy of the jumper is decreasing')],
    [t_('because work is done on the cord at a greater rate than the')],
    [t_('gravitational force does work on the jumper')],
    [t_('he comes to rest because the total work done by the gravitational')],
    [t_('forces is equal to the work done stretching the bungee')],
]
for i, segs in enumerate(lines15):
    ink_line(p, Rb(p, 126.9, i), segs)

# ---- p16 / Q16(a) (1) ----
# MS: micrometer (screw gauge) or digital (not vernier) calliper
p = 15
ink_line(p, Rb(p, 160.8, 0), [t_('a micrometer screw gauge, or a digital calliper (not vernier)')])

# ---- p17 / Q16(b)(i) (3): Young modulus + gradient guides on graph ----
# MS: gradient of the linear section with a large triangle,
# E = 1.2 +/- 0.05 x 10^11 Pa
p = 16
ink_line(p, Rb(p, 112.9, 0), [t_('the Young modulus is the gradient of the linear section, extended to a')])
ink_line(p, Rb(p, 112.9, 1), [t_('strain of 0.01 with a large triangle (guides drawn on the graph),')])
ink_line(p, Rb(p, 112.9, 2), [t_('giving a stress of 1200 MPa, so  E = 1200 \u00d7 10'), sup('6'), t_(' \u00f7 0.01')])
tail_value(p, T(p, 0), [t_('1.2 \u00d7 10'), sup('11'), t_(' Pa')])
light_line(p, 264.0, 'accepted 1.15 to 1.25 \u00d7 10\u00b9\u00b9 Pa')
# guides on the stress-strain graph, which is printed on page 16 (index 15)
pg = doc[15]
gx0, gy0 = 157.4, 602.2
ex = gx0 + 0.01 * 5670          # 214.4  (strain 0.01)
ey = gy0 - 1200 * 0.2851        # 260.1  (stress 1200 MPa)
sx, sy = 185.9, 432.0           # end of the printed straight section (0.005, 600 MPa)
pg.draw_line((sx, sy), (ex, ey), color=LIGHT, width=0.9, dashes='[3 2] 0')
pg.draw_line((ex, gy0), (ex, ey), color=LIGHT, width=0.9, dashes='[3 2] 0')
pg.draw_line((gx0, ey), (ex, ey), color=LIGHT, width=0.9, dashes='[3 2] 0')
pg.draw_circle((ex, ey), 1.6, color=INK, width=1.0)
pg.insert_text((ex + 5, ey - 4), '1200 MPa', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p17 / Q16(b)(ii) (4): breaking force ----
# MS: breaking stress read from graph, A = pi r^2, sigma = F/A, F = 2.6e4 N
ink_line(p, Rb(p, 343.9, 0), [t_('the sample breaks at B, where the graph reads a breaking stress of')])
ink_line(p, Rb(p, 343.9, 1), [t_('about 1280 MPa')])
ink_line(p, Rb(p, 343.9, 2), [t_('A = \u03c0r\u00b2 = \u03c0 \u00d7 (2.525 \u00d7 10'), sup('\u22123'), t_(')'), sup('2'), t_(' = 2.00 \u00d7 10'), sup('\u22125'), t_(' m'), sup('2')])
ink_line(p, Rb(p, 343.9, 3), [t_('\u03c3 = F \u00f7 A  gives  F = \u03c3A = 1280 \u00d7 10'), sup('6'), t_(' \u00d7 2.00 \u00d7 10'), sup('\u22125')])
tail_value(p, T(p, 1), [t_('2.6 \u00d7 10'), sup('4'), t_(' N')])
light_line(p, 536.0, 'breaking stress 1260 to 1300 MPa read from the graph, F in the range 2.5 to 2.6 \u00d7 10\u2074 N')

# ---- p18 / Q16(b)(iii) (3): show area = work per unit volume + triangle shading ----
# MS: area = 1/2 sigma eps; substitute F = sigma A and dx = eps x;
# substitute Ax = V and dW = 1/2 F dx
p = 17
pg = doc[p]
# shade triangle under the printed straight line (origin (238.0,174.3) -> (372.5,88.6))
pg.draw_polyline([(238.0, 174.3), (372.5, 88.6), (372.5, 174.3)],
                 color=LIGHT, fill=LIGHT, width=0.6, fill_opacity=0.15, closePath=True)
pg.draw_line((372.5, 88.6), (372.5, 174.3), color=LIGHT, width=0.9, dashes='[3 2] 0')
pg.insert_text((284.0, 152.0), 'area = \u00bd\u03c3\u03b5', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
ink_line(p, Rb(p, 275.3, 0), [t_('for the straight-line graph the area is a triangle, so  area = \u00bd\u03c3\u03b5')])
ink_line(p, Rb(p, 275.3, 1), [t_('substituting \u03c3 = F \u00f7 A and \u03b5 = \u0394x \u00f7 x gives')])
ink_line(p, Rb(p, 275.3, 2), [t_('area = \u00bd \u00d7 (F \u00f7 A) \u00d7 (\u0394x \u00f7 x) = \u00bdF\u0394x \u00f7 (Ax)')])
ink_line(p, Rb(p, 275.3, 3), [t_('Ax is the volume V of the sample, so area = \u00bdF\u0394x \u00f7 V')])
ink_line(p, Rb(p, 275.3, 4), [t_('and \u0394W = \u00bdF\u0394x, so the area = \u0394W \u00f7 V, the work per unit volume')])

# ---- p18 / Q16(b)(iv) (4): work to break + area shading ----
# MS: area by a valid method (60 to 64 MJ m-3), volume of sample,
# energy = 500 +/- 20 J
ink_line(p, Rb(p, 506.3, 0), [t_('one large grid square = 200 MPa \u00d7 0.01 = 2 \u00d7 10'), sup('6'), t_(' J m'), sup('\u22123')])
ink_line(p, Rb(p, 506.3, 1), [t_('counting squares under the graph up to B (shaded) gives about 31,')])
ink_line(p, Rb(p, 506.3, 2), [t_('so the area is 31 \u00d7 2 \u00d7 10'), sup('6'), t_(' = 62 \u00d7 10'), sup('6'), t_(' J m'), sup('\u22123')])
ink_line(p, Rb(p, 506.3, 3), [t_('volume of the sample,  V = Ax = 2.00 \u00d7 10'), sup('\u22125'), t_(' \u00d7 0.400 = 8.0 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3'), t_(',')])
ink_line(p, Rb(p, 506.3, 4), [t_('with A from (b)(ii) and the 40.0 cm length from the stem')])
ink_line(p, Rb(p, 506.3, 5), [t_('work = area \u00d7 V = 62 \u00d7 10'), sup('6'), t_(' \u00d7 8.0 \u00d7 10'), sup('\u22126')])
tail_value(p, T(p, 0), [t_('500 J')])
light_line(p, 727.0, 'work 480 to 520 J accepted (ecf)')

# ---- p20 / Q17(a) (2): show k ≈ 2 N/cm ----
# MS: dF = k dx, k = 15/8 = 1.9 N cm-1
p = 19
ink_line(p, Rb(p, 515.4, 0), [t_('\u0394F = k \u0394x  gives  k = F \u00f7 \u0394x = 15 N \u00f7 8.0 cm')])
ink_line(p, Rb(p, 515.4, 1), [t_('k = 1.875 N cm'), sup('\u22121')])
ink_line(p, Rb(p, 515.4, 2), [t_('\u2248 2 N cm'), sup('\u22121'), t_(', as the question states')])

# ---- p21 / Q17(b) (6): θ and extension, with force triangle ----
# MS: w = mg, force triangle + Pythagoras for F (or resolved components),
# trigonometry for theta, dx = dF/k, dx = 5.4 cm (ecf), theta = 32 (ecf)
p = 20
ink_line(p, Rb(p, 136.8, 0), [t_('the weight of the mass is  w = m g = 0.55 \u00d7 9.81 = 5.40 N')])
ink_line(p, Rb(p, 136.8, 1), [t_('the knot is in equilibrium, so the force triangle closes (drawn at')])
ink_line(p, Rb(p, 136.8, 2), [t_('the right), and Pythagoras gives the tension F')])
ink_line(p, Rb(p, 136.8, 3), [t_('trigonometry gives  tan \u03b8 = w \u00f7 P = 5.40 \u00f7 8.5,  so  \u03b8 = 32.4\u00b0 \u2248 32\u00b0')])
ink_line(p, Rb(p, 136.8, 4), [t_('F = '), rt('P\u00b2 + w\u00b2'), t_(' = '), rt('8.5\u00b2 + 5.40\u00b2'), t_(' = 10.1 N')])
ink_line(p, Rb(p, 136.8, 5), [t_('\u0394x = \u0394F \u00f7 k, with k from (a),  so  \u0394x = 10.1 \u00f7 1.875')])
ink_line(p, Rb(p, 136.8, 6), [t_('\u0394x = 5.4 cm')])
tail_value(p, T(p, 0), [t_('32\u00b0')])
tail_value(p, T(p, 1), [t_('5.4 cm')])
light_line(p, Rb(p, 136.8, 8), 'ecf from (a), the show that value gives 5.0 cm for \u0394x and \u03b8 is unaffected')
# force triangle sketch (to scale: 6.4 pt per N)
pg = doc[p]
Ox, Oy = 474.0, 162.0
sc = 6.4
Px, Py = Ox + 8.5 * sc, Oy          # 528.4, 162
Wx, Wy = Px, Oy + 5.4 * sc          # 528.4, 196.6
pg.draw_line((Ox, Oy), (Px, Py), color=LIGHT, width=1.2)
pg.draw_line((Px, Py), (Wx, Wy), color=LIGHT, width=1.2)
pg.draw_line((Wx, Wy), (Ox, Oy), color=LIGHT, width=1.2)
# mid-edge arrowheads
arrow(pg, Ox + 18, Oy, Ox + 24, Oy, LIGHT, 1.0, 4.5)
arrow(pg, Px, Oy + 10, Px, Oy + 16, LIGHT, 1.0, 4.5)
arrow(pg, (Wx + Ox) / 2 + 6, (Wy + Oy) / 2 + 4.2, (Wx + Ox) / 2 - 6, (Wy + Oy) / 2 - 4.2, LIGHT, 1.0, 4.5)
pg.insert_text((Ox + 2, Oy - 6), 'P = 8.5 N', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((Px - 40, Wy + 10), 'w = 5.4 N', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((Ox - 6, (Oy + Wy) / 2 + 14), 'F = 10.1 N', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((Ox + 12, Oy + 12), '\u03b8', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p22 / Q18(a) (2): scaled W and D arrows on the bead ----
# MS: weight W downwards; drag D downwards
p = 21
pg = doc[p]
# bead centre (298.3, 226.4), printed upthrust arrow 218 -> 169 (49 pt for 3.06e-4 N)
arrow(pg, 293.0, 238.0, 293.0, 255.0, INK, 1.3)    # W: short (1.05e-5 N)
arrow(pg, 304.0, 238.0, 304.0, 285.0, INK, 1.3)    # D: long (2.96e-4 N)
pg.insert_text((277.0, 253.0), 'W', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((309.0, 270.0), 'D', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((238.0, 300.0), 'arrows to scale, moving up at constant v, so D + W = upthrust',
               fontsize=8.6, fontname='wkR', fontfile=REG, color=LIGHT)
# (b) MS: V = 4/3 pi r^3, rho = m/V and W = mg, upthrust = 3.06 x 10^-4 N
ink_line(p, Rb(p, 409.4, 0), [t_('the upthrust is the weight of the oil displaced by the bead')])
ink_line(p, Rb(p, 409.4, 1), [t_('V = (4 \u00f7 3) \u03c0r'), sup('3'), t_(' = (4 \u00f7 3) \u00d7 \u03c0 \u00d7 (2.00 \u00d7 10'), sup('\u22123'), t_(')'), sup('3'), t_(' = 3.35 \u00d7 10'), sup('\u22128'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 409.4, 2), [t_('U = \u03c1Vg = 930 \u00d7 3.35 \u00d7 10'), sup('\u22128'), t_(' \u00d7 9.81 = 3.06 \u00d7 10'), sup('\u22124'), t_(' N')])
ink_line(p, Rb(p, 409.4, 3), [t_('\u2248 3.1 \u00d7 10'), sup('\u22124'), t_(' N, as the question states')])
# (c)(i) MS: the flow must be laminar / no turbulent flow
ink_line(p, Rb(p, 664.4, 0), [t_('the flow must be laminar, with no turbulent flow around the bead')])

# ---- p23 / Q18(c)(ii) (5): deduce Stokes' law validity ----
# MS: D = U - W, F = 6 pi eta r v, v = 0.16, vR = 0.13, comparison + conclusion
p = 22
ink_line(p, Rb(p, 243.3, 0), [t_('at constant velocity the resultant force is zero, so (see diagram in (a))')])
ink_line(p, Rb(p, 243.3, 1), [t_('D = U \u2212 W')])
ink_line(p, Rb(p, 243.3, 2), [t_('using U from (b),  D = 3.06 \u00d7 10'), sup('\u22124'), t_(' \u2212 1.05 \u00d7 10'), sup('\u22125'), t_(' = 2.96 \u00d7 10'), sup('\u22124'), t_(' N')])
ink_line(p, Rb(p, 243.3, 3), [t_('Stokes\u2019 law gives  F = 6\u03c0\u03b7rv,  so  v = D \u00f7 (6\u03c0\u03b7r)')])
ink_line(p, Rb(p, 243.3, 4), [t_('v = 2.96 \u00d7 10'), sup('\u22124'), t_(' \u00f7 (6\u03c0 \u00d7 4.90 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.00 \u00d7 10'), sup('\u22123'), t_(') = 0.16'), MS1])
ink_line(p, Rb(p, 243.3, 5), [t_('the limiting speed is  v'), sub('R'), t_(' = 10\u03b7 \u00f7 (\u03c1d) = (10 \u00d7 4.90 \u00d7 10'), sup('\u22122'), t_(') \u00f7 (930 \u00d7 4.00 \u00d7 10'), sup('\u22123'), t_(')')])
ink_line(p, Rb(p, 243.3, 6), [t_('v'), sub('R'), t_(' = 0.13'), MS1])
ink_line(p, Rb(p, 243.3, 7), [t_('the bead rises at 0.16'), MS1, t_(', which is greater than v'), sub('R'), t_(' = 0.13'), MS1, t_(',')])
ink_line(p, Rb(p, 243.3, 8), [t_('so the flow would not be laminar and Stokes\u2019 law cannot be applied')])

# =====================================================================
# Q16 (b)(iv) - shade area under stress-strain curve on p16 (index 15)
# =====================================================================
pg = doc[15]
bezs = [((185.9, 432.0), (185.9, 432.0), (203.0, 343.6), (214.4, 318.6)),
        ((214.4, 318.6), (225.7, 293.6), (251.9, 254.0), (327.5, 247.1)),
        ((327.5, 247.1), (426.6, 238.0), (476.6, 237.3), (476.6, 237.3))]
def bez(p0, p1, p2, p3, n=12):
    out = []
    for i in range(1, n + 1):
        u = i / n
        x = (1-u)**3*p0[0] + 3*u*(1-u)**2*p1[0] + 3*u*u*(1-u)*p2[0] + u**3*p3[0]
        y = (1-u)**3*p0[1] + 3*u*(1-u)**2*p1[1] + 3*u*u*(1-u)*p2[1] + u**3*p3[1]
        out.append((x, y))
    return out
poly = [(157.5, 602.2), (185.9, 432.0)]
for b in bezs:
    poly += bez(*b)
poly += [(476.6, 602.2)]
pg.draw_polyline(poly, color=LIGHT, fill=LIGHT, width=0.5, fill_opacity=0.13, closePath=True)
pg.insert_text((330.0, 500.0), '\u2248 31 large squares', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# =====================================================================
# font subsetting + save
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('width overflows =', CHECKS if CHECKS else 'none')
print('saved', OUT)
import os
print('size =', os.path.getsize(OUT))
