"""
WPH11/01 January 2021 - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Source of every answer point: WPH11_01_2101_MS (Pearson, January 2021).
Quality standard (from June/Oct 2020 onward):
  * coherent, linked worked solutions (principle -> equation -> substitution -> result with unit)
  * explicit cross-part links ("From (a) ...", "using k from (a)")
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q11(a) force arrows (the answer itself), Q13(b) goal-clearance mini-sketch,
      Q15 'a = 0' stage note, Q16(b)(i) gradient guides + (b)(iv) area shading,
      Q16(b)(iii) triangle shading on the printed mini-graph, Q17(b) force triangle,
      Q18(a) scaled W/D arrows (the answer itself).
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2021-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2021-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue - student working
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue - alternatives / ecf notes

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
    """shaft + filled triangular head at (x1, y1)."""
    page.draw_line((x0, y0), (x1, y1), color=color, width=width)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    h = head * 0.42
    page.draw_polyline([(bx + px * h, by + py * h), (x1, y1), (bx - px * h, by - py * h)],
                       color=color, fill=color, width=0.5, closePath=True)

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
MS1 = ('t', ' m s\u22121')

# =====================================================================
# SECTION A - crosses + reasons (MS pages 6)
# =====================================================================
MCQ = [
    # (page-idx, box_x, box_tops, answer_idx, reason lines)
    (1, 61.8, [231.8, 279.8, 327.8, 375.8], 2,
     ['a = v\u00b2 \u00f7 2s = 25\u00b2 \u00f7 (2\u00d720)', '= 625/40 \u2192 C.',
      'A, B forget the square;',
      'D uses 20 m not 2\u00d720 m.']),
    (1, 61.8, [519.8, 543.8, 567.8, 591.8], 2,
     ['energy in = mgh;',
      'energy kept = \u00bdmv\u00b2.',
      'dissipated = mgh \u2212 \u00bdmv\u00b2',
      '\u2192 C (D reverses it).']),
    (2, 66.4, [435.8, 459.8, 483.8, 507.8], 3,
     ['v\u2013t gradient is a: a begins',
      'at 0 (v flat) and increases,',
      'so v curves upward \u2192 D.',
      'B: a falling; C: a constant.']),
    (3, 61.8, [171.8, 195.8, 219.8, 243.8], 1,
     ['from rest, s = \u00bdgt\u00b2 gives',
      '2s = gt\u00b2: plot 2s against t\u00b2,',
      'gradient = g \u2192 B.',
      '(s v t\u00b2 would give g/2).']),
    (3, 61.8, [363.8, 387.8, 411.8, 435.8], 2,
     ['stress, density and Young',
      'modulus: material props;',
      'k = EA/L falls with L \u2192 C.']),
    (3, 61.8, [579.8, 603.8, 627.8, 651.8], 0,
     ['right +: p = 2\u00d73 \u2212 5\u00d72 = \u22124,',
      'p is conserved \u2192 4 kg m s\u207b\u00b9',
      'to the left \u2192 A.']),
    (4, 66.4, [375.8, 399.8, 423.8, 447.8], 2,
     ['terminal v is reached deep',
      'in the oil: X and Y \u2192 C.',
      'V not yet in oil; W only',
      'just in \u2014 not yet terminal.']),
    (5, 61.8, [87.8, 111.8, 135.8, 159.8], 2,
     ['momentum has direction;',
      'density, k.e., viscosity are',
      'scalars \u2192 C.']),
    (5, 61.8, [243.8, 267.8, 291.8, 315.8], 1,
     ['an N3 pair acts on two',
      'different bodies, so "same',
      'body" is the wrong one \u2192 B.']),
    (5, 61.8, [459.8, 507.8, 555.8, 603.8], 2,
     ['v = P/F = 70 MW \u00f7 8400 kN',
      '= 8.3 m s\u207b\u00b9; t = 1000 \u00f7 8.3',
      '= 120 s \u2192 C (A, B drop a',
      'power of ten).']),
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
pg = doc[p]
for xarr, lab, ly, lx in [(188.0, '950 N', 302.0, 196.0),
                          (278.2, '650 N', 296.0, 284.0),
                          (300.8, '250 N', 312.0, 309.0)]:
    arrow(pg, xarr, 285.0, xarr, 309.0, INK, 1.4)
    pg.insert_text((lx, ly), lab, fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
arrow(pg, 234.7, 346.0, 234.7, 331.0, INK, 1.4)
pg.insert_text((241.5, 344.0), 'R', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
ink_line(p, Rb(p, 446.5, 0), [t_('Moments about the pivot. The plank is uniform, so its 250 N weight')])
ink_line(p, Rb(p, 446.5, 1), [t_('acts at its centre: 2.0 \u2212 0.90 = 1.10 m from the pivot, other side.')])
ink_line(p, Rb(p, 446.5, 2), [t_('clockwise = anticlockwise:   650x + 250 \u00d7 1.10 = 950 \u00d7 0.90')])
ink_line(p, Rb(p, 446.5, 3), [t_('650x = 855 \u2212 275 = 580   \u2192   x = 580 \u00f7 650')])
tail_value(p, T(p, 0), [t_('0.89 m')])

# ---- p9 / Q12 (6): moving walkway, linked (a) -> (b) ----
p = 8
ink_line(p, Rb(p, 387.4, 0), [t_('Each second the passenger is carried 0.51 m along the slope, so she')])
ink_line(p, Rb(p, 387.4, 1), [t_('is lifted h = 0.51 \u00d7 sin 30\u00b0 = 0.255 m per second.')])
ink_line(p, Rb(p, 387.4, 2), [t_('Work done per second = \u0394E'), sub('grav'), t_(' = mg\u0394h = 72 \u00d7 9.81 \u00d7 0.255')])
ink_line(p, Rb(p, 387.4, 3), [t_('P = 180 W')])
ink_line(p, Rb(p, 387.4, 4), [t_('\u2248 200 W to 1 s. f., as the question states.')])
ink_line(p, Rb(p, 602.3, 0), [t_('From (a), each passenger needs 180 W of useful power.')])
ink_line(p, Rb(p, 602.3, 1), [t_('15 passengers: useful output = 15 \u00d7 180 = 2700 W.')])
ink_line(p, Rb(p, 602.3, 2), [t_('efficiency = useful output \u00f7 input  \u2192  input = 2700 \u00f7 0.78 = 3460 W')])
ink_line(p, Rb(p, 602.3, 3), [t_('\u2248 3500 W (2 s. f.)')])
tail_value(p, T(p, 0), [t_('3500 W')])
light_line(p, Rb(p, 602.3, 4), '3.4\u20133.5 kW accepted (e.c.f. from (a)).')

# ---- p10 / Q13(a) (3): show u ≈ 17 m/s ----
p = 9
ink_line(p, Rb(p, 276.7, 0), [t_('At the top the vertical velocity is zero, so for the vertical motion:')])
ink_line(p, Rb(p, 276.7, 1), [t_('0 = uv\u00b2 \u2212 2gh   \u2192   uv\u00b2 = 2 \u00d7 9.81 \u00d7 5.0 = 98.1')])
ink_line(p, Rb(p, 276.7, 2), [t_('uv = '), rt('98.1'), t_(' = 9.90'), MS1, t_('  (vertical component of the launch speed)')])
ink_line(p, Rb(p, 276.7, 3), [t_('uv = u sin 35\u00b0   \u2192   u = 9.90 \u00f7 sin 35\u00b0 = 17.3'), MS1])
ink_line(p, Rb(p, 276.7, 4), [t_('\u2248 17'), MS1, t_(', as the question states.')])

# ---- p11 / Q13(b) (5): deduce whether 17.0 m/s scores + mini sketch ----
p = 10
ink_line(p, Rb(p, 315.0, 0), [t_('"Deduce" means test the given value u = 17.0'), MS1, t_(' (not 17.3 from (a))')])
ink_line(p, Rb(p, 315.0, 1), [t_('and compare the height at the goal with the 3.00 m bar.')])
ink_line(p, Rb(p, 315.0, 2), [t_('Horizontal: u'), sub('H'), t_(' = 17.0 \u00d7 cos 35\u00b0 = 13.9'), MS1, t_(' (constant: no air resistance).')])
ink_line(p, Rb(p, 315.0, 3), [t_('Time to cover the 22.0 m to the goal:  t = 22.0 \u00f7 13.9 = 1.58 s')])
ink_line(p, Rb(p, 315.0, 4), [t_('Vertical at t = 1.58 s:  u'), sub('V'), t_(' = 17.0 \u00d7 sin 35\u00b0 = 9.75'), MS1])
ink_line(p, Rb(p, 315.0, 5), [t_('s = u'), sub('V'), t_('t \u2212 \u00bdgt\u00b2 = 9.75 \u00d7 1.58 \u2212 \u00bd \u00d7 9.81 \u00d7 1.58\u00b2')])
ink_line(p, Rb(p, 315.0, 6), [t_('s = 15.4 \u2212 12.2 = 3.2 m')])
ink_line(p, Rb(p, 315.0, 7), [t_('3.2 m > 3.00 m, so the ball clears the bar (sketch at right):')])
ink_line(p, Rb(p, 315.0, 8), [t_('an initial speed of 17.0'), MS1, t_(' is just sufficient to score.')])
light_line(p, Rb(p, 315.0, 9), 'with u = 17.3 (a): height = 3.3 m \u2014 same conclusion.')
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
pg.insert_text((495.0, 415.0), 'ball: 3.2 m', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p13 / Q14(a)(i) (4): show v ≈ 37 m/s ----
p = 11
ink_line(p, Rb(p, 523.0, 0), [t_('Volume pumped per second:  V/t = 300 kg \u00f7 1030 kg m'), sup('\u22123')])
ink_line(p, Rb(p, 523.0, 1), [t_('V/t = 0.291 m'), sup('3'), t_(' s'), sup('\u22121')])
ink_line(p, Rb(p, 523.0, 2), [t_('Cross-section of the 10.0 cm pipe:  A = \u03c0r\u00b2 = \u03c0 \u00d7 (0.050)\u00b2 = 7.85 \u00d7 10'), sup('\u22123'), t_(' m\u00b2')])
ink_line(p, Rb(p, 523.0, 3), [t_('Each second that volume is pushed through A, so the speed is')])
ink_line(p, Rb(p, 523.0, 4), [t_('v = (V/t) \u00f7 A = 0.291 \u00f7 7.85 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 523.0, 5), [t_('v = 37.1'), MS1])
ink_line(p, Rb(p, 523.0, 6), [t_('\u2248 37'), MS1, t_(', as the question states.')])

# ---- p13 / Q14(a)(ii) (2) + (b) (2) + (c) (3) ----
p = 12
ink_line(p, Rb(p, 126.9, 0), [t_('The pump takes 300 kg s'), sup('\u22121'), t_(' of stationary sea water and gives it the')])
ink_line(p, Rb(p, 126.9, 1), [t_('speed from (a)(i).  Rate of change of momentum = 300 \u00d7 37.1')])
tail_value(p, T(p, 0), [t_('1.1 \u00d7 10'), sup('4'), t_(' N')])
ink_line(p, Rb(p, 301.5, 0), [t_('To project the water forwards, the pump must push the water')])
ink_line(p, Rb(p, 301.5, 1), [t_('forwards (the force that accelerates it out of the pipe).')])
ink_line(p, Rb(p, 301.5, 2), [t_('By Newton\u2019s third law the water pushes back on the pump with an')])
ink_line(p, Rb(p, 301.5, 3), [t_('equal force in the opposite direction: backwards, against the flow.')])
ink_line(p, Rb(p, 542.1, 0), [t_('Before the pump is switched on: engine thrust = drag, resultant zero,')])
ink_line(p, Rb(p, 542.1, 1), [t_('so the boat moves at constant speed (Newton\u2019s 1st law).')])
ink_line(p, Rb(p, 542.1, 2), [t_('From (b), switching on adds a new backward force (the water\u2019s')])
ink_line(p, Rb(p, 542.1, 3), [t_('reaction): resultant is now backwards, so the boat slows down.')])
ink_line(p, Rb(p, 542.1, 4), [t_('As it slows, the drag on the hull falls (drag grows with speed),')])
ink_line(p, Rb(p, 542.1, 5), [t_('until thrust = drag + pump reaction again. Resultant zero: a new,')])
ink_line(p, Rb(p, 542.1, 6), [t_('lower constant speed.')])

# ---- p14 diagram note: where a = 0 (end of stage 2) ----
pg = doc[13]
pg.insert_text((338.0, 466.0), 'a = 0 here: cord pull = W, KE max',
               fontsize=8.6, fontname='wkR', fontfile=REG, color=LIGHT)

# ---- p15 / Q15 (6, starred): bungee KE in terms of work done ----
p = 14
lines15 = [
    [t_('Stage 1 \u2014 free fall. The cord is slack, so the only force doing work on the')],
    [t_('jumper is his weight. Gravity does work on him, transferring energy to him,')],
    [t_('so his kinetic energy increases (by mg\u0394h for every metre fallen).')],
    [t_('Stage 2 \u2014 cord stretching. His weight still does work on him, but some of')],
    [t_('the energy is now also stored in the cord: work is done on the cord as it')],
    [t_('stretches. He still gains kinetic energy, but at a decreasing rate, because')],
    [t_('an increasing share of the work goes into the cord instead.')],
    [t_('At the end of stage 2 the cord pull equals his weight: the resultant force')],
    [t_('is zero, so his acceleration is zero and his kinetic energy is at its maximum.')],
    [t_('Stage 3 \u2014 still stretching, now slowing. The cord pull is greater than his')],
    [t_('weight, so work is done on the cord at a greater rate than gravity does work')],
    [t_('on the jumper: his kinetic energy decreases (it is transferred to elastic')],
    [t_('energy in the cord) until he is momentarily at rest.')],
    [t_('Overall: for the whole fall, the total work done by gravity on the jumper')],
    [t_('equals the total work done stretching the cord \u2014 his gravitational potential')],
    [t_('energy has been transferred to elastic potential energy, and the KE he gained')],
    [t_('and lost on the way is consistent with that energy account.')],
]
for i, segs in enumerate(lines15):
    ink_line(p, Rb(p, 126.9, i), segs)

# ---- p16 / Q16(a) (1) + graph annotations ----
p = 15
ink_line(p, Rb(p, 160.8, 0), [t_('A micrometer screw gauge (a digital calliper would also be suitable).')])
light_line(p, 186.0, 'vernier calliper: not precise enough for a 5.05 mm diameter.')

# ---- p17 / Q16(b)(i) (3): Young modulus + gradient guides on graph ----
p = 16
ink_line(p, Rb(p, 112.9, 0), [t_('The Young modulus is the gradient of the straight (linear) section.')])
ink_line(p, Rb(p, 112.9, 1), [t_('Extending that straight section to a strain of 0.01 (guides drawn on')])
ink_line(p, Rb(p, 112.9, 2), [t_('the graph) gives a stress of 1200 MPa at that point.')])
tail_value(p, T(p, 0), [t_('1.2 \u00d7 10'), sup('11'), t_(' Pa')])
light_line(p, 264.0, 'gradient = 1200 \u00d7 10\u2076 \u00f7 0.01; accepted 1.15\u20131.25 \u00d7 10\u00b9\u00b9 Pa.')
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
ink_line(p, Rb(p, 343.9, 0), [t_('The sample breaks at B, where the graph reads a breaking stress of')])
ink_line(p, Rb(p, 343.9, 1), [t_('\u2248 1280 MPa.')])
ink_line(p, Rb(p, 343.9, 2), [t_('Cross-section:  A = \u03c0r\u00b2 = \u03c0 \u00d7 (2.525 \u00d7 10'), sup('\u22123'), t_(')\u00b2 = 2.00 \u00d7 10'), sup('\u22125'), t_(' m\u00b2')])
ink_line(p, Rb(p, 343.9, 3), [t_('\u03c3 = F/A  \u2192  F = \u03c3A = 1280 \u00d7 10'), sup('6'), t_(' \u00d7 2.00 \u00d7 10'), sup('\u22125')])
tail_value(p, T(p, 1), [t_('2.6 \u00d7 10'), sup('4'), t_(' N')])
light_line(p, 536.0, 'breaking stress 1260\u20131300 MPa read from graph; F in range 2.5\u20132.6 \u00d7 10\u2074 N.')

# ---- p18 / Q16(b)(iii) (3): show area = work per unit volume + triangle shading ----
p = 17
pg = doc[p]
# shade triangle under the printed straight line (origin (238.0,174.3) -> (372.5,88.6))
pg.draw_polyline([(238.0, 174.3), (372.5, 88.6), (372.5, 174.3)],
                 color=LIGHT, fill=LIGHT, width=0.6, fill_opacity=0.15, closePath=True)
pg.draw_line((372.5, 88.6), (372.5, 174.3), color=LIGHT, width=0.9, dashes='[3 2] 0')
pg.insert_text((284.0, 152.0), 'area = \u00bd\u03c3\u03b5', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
ink_line(p, Rb(p, 275.3, 0), [t_('For the straight-line graph the area is a triangle, so')])
ink_line(p, Rb(p, 275.3, 1), [t_('area = \u00bd \u00d7 base \u00d7 height = \u00bd\u03c3\u03b5')])
ink_line(p, Rb(p, 275.3, 2), [t_('Substitute \u03c3 = F/A and \u03b5 = \u0394x/x  (F = force, \u0394x = extension,')])
ink_line(p, Rb(p, 275.3, 3), [t_('A = cross-sectional area, x = original length):')])
ink_line(p, Rb(p, 275.3, 4), [t_('area = \u00bd \u00d7 (F/A) \u00d7 (\u0394x/x) = \u00bdF\u0394x \u00f7 (Ax)')])
ink_line(p, Rb(p, 275.3, 5), [t_('Ax is the volume V of the sample, so area = \u00bdF\u0394x \u00f7 V = \u0394W/V:')])

# ---- p18 / Q16(b)(iv) (4): work to break + area shading ----
ink_line(p, Rb(p, 506.3, 0), [t_('One large grid square = 200 MPa \u00d7 0.01 = 2 \u00d7 10'), sup('6'), t_(' J m'), sup('\u22123')])
ink_line(p, Rb(p, 506.3, 1), [t_('Counting squares under the graph up to B (shaded) gives \u2248 31, so')])
ink_line(p, Rb(p, 506.3, 2), [t_('area \u2248 31 \u00d7 2 \u00d7 10'), sup('6'), t_(' = 62 \u00d7 10'), sup('6'), t_(' J m'), sup('\u22123')])
ink_line(p, Rb(p, 506.3, 3), [t_('Volume: V = Ax = 2.00 \u00d7 10'), sup('\u22125'), t_(' \u00d7 0.400 = 8.0 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 506.3, 4), [t_('(A from (b)(ii); the 40.0 cm length is from the stem.)')])
ink_line(p, Rb(p, 506.3, 5), [t_('Work = area \u00d7 V = 62 \u00d7 10'), sup('6'), t_(' \u00d7 8.0 \u00d7 10'), sup('\u22126')])
tail_value(p, T(p, 0), [t_('500 J')])
light_line(p, 727.0, 'area 60\u201364 \u00d7 10\u2076 J m\u207b\u00b3 accepted; work 480\u2013520 J (e.c.f.).')

# ---- p20 / Q17(a) (2): show k ≈ 2 N/cm ----
p = 19
ink_line(p, Rb(p, 515.4, 0), [t_('Hooke\u2019s law:  F = k\u0394x   \u2192   k = F \u00f7 \u0394x = 15 N \u00f7 8.0 cm')])
ink_line(p, Rb(p, 515.4, 1), [t_('k = 1.875 N cm'), sup('\u22121')])
ink_line(p, Rb(p, 515.4, 2), [t_('\u2248 2 N cm'), sup('\u22121'), t_(', as the question states.')])

# ---- p21 / Q17(b) (6): θ and extension, with force triangle ----
p = 20
ink_line(p, Rb(p, 136.8, 0), [t_('Weight of the mass:  W = mg = 0.55 \u00d7 9.81 = 5.40 N.')])
ink_line(p, Rb(p, 136.8, 1), [t_('The knot is in equilibrium, so the three forces F, P and W must')])
ink_line(p, Rb(p, 136.8, 2), [t_('close to form a triangle (drawn at the right): F is the closing side.')])
ink_line(p, Rb(p, 136.8, 3), [t_('Angle:  tan \u03b8 = W \u00f7 P = 5.40 \u00f7 8.5   \u2192   \u03b8 = tan'), sup('\u22121'), t_('(0.635)')])
ink_line(p, Rb(p, 136.8, 4), [t_('\u03b8 = 32.4\u00b0 \u2248 32\u00b0')])
tail_value(p, T(p, 0), [t_('32\u00b0')])
ink_line(p, Rb(p, 136.8, 5), [t_('Tension in the upper string (hypotenuse):  F = '), rt('P\u00b2 + W\u00b2')])
ink_line(p, Rb(p, 136.8, 6), [t_('F = '), rt('8.5\u00b2 + 5.40\u00b2'), t_(' = '), rt('101.4'), t_(' = 10.1 N')])
ink_line(p, Rb(p, 136.8, 7), [t_('Extension of the force-meter spring, using k from (a):  \u0394x = F \u00f7 k')])
ink_line(p, Rb(p, 136.8, 8), [t_('\u0394x = 10.1 \u00f7 1.875')])
tail_value(p, T(p, 1), [t_('5.4 cm')])
light_line(p, Rb(p, 136.8, 10), 'e.c.f.: with the show-that k = 2 N cm\u207b\u00b9, \u0394x = 5.0 cm; \u03b8 is unaffected.')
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
pg.insert_text((Px - 40, Wy + 10), 'W = 5.4 N', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((Ox - 6, (Oy + Wy) / 2 + 14), 'F = 10.1 N', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((Ox + 12, Oy + 12), '\u03b8', fontsize=8.6, fontname='wkR', fontfile=REG, color=INK)

# ---- p22 / Q18(a) (2): scaled W and D arrows on the bead ----
p = 21
pg = doc[p]
# bead centre (298.3, 226.4), printed upthrust arrow 218 -> 169 (49 pt for 3.06e-4 N)
arrow(pg, 293.0, 238.0, 293.0, 255.0, INK, 1.3)    # W: short (1.05e-5 N)
arrow(pg, 304.0, 238.0, 304.0, 285.0, INK, 1.3)    # D: long (2.96e-4 N)
pg.insert_text((277.0, 253.0), 'W', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((309.0, 270.0), 'D', fontsize=9.5, fontname='wkR', fontfile=REG, color=INK)
pg.insert_text((238.0, 300.0), 'arrows to scale: moving up at constant v, so D + W = upthrust',
               fontsize=8.6, fontname='wkR', fontfile=REG, color=LIGHT)
# (b) show upthrust ≈ 3.1e-4 N
ink_line(p, Rb(p, 409.4, 0), [t_('Upthrust = weight of the oil displaced by the bead.')])
ink_line(p, Rb(p, 409.4, 1), [t_('V = \u2154\u03c0r\u00b3 = \u2154 \u00d7 \u03c0 \u00d7 (2.00 \u00d7 10'), sup('\u22123'), t_(')\u00b3 = 3.35 \u00d7 10'), sup('\u22128'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 409.4, 2), [t_('U = \u03c1Vg = 930 \u00d7 3.35 \u00d7 10'), sup('\u22128'), t_(' \u00d7 9.81 = 3.06 \u00d7 10'), sup('\u22124'), t_(' N')])
ink_line(p, Rb(p, 409.4, 3), [t_('\u2248 3.1 \u00d7 10'), sup('\u22124'), t_(' N, as the question states.')])
# (c)(i) laminar condition
ink_line(p, Rb(p, 664.4, 0), [t_('Stokes\u2019 law assumes laminar flow: the oil must flow smoothly around')])
ink_line(p, Rb(p, 664.4, 1), [t_('the bead, with no turbulence (eddies) behind it.')])

# ---- p23 / Q18(c)(ii) (5): deduce Stokes' law validity ----
p = 22
ink_line(p, Rb(p, 243.3, 0), [t_('At constant velocity the resultant force is zero, so (see diagram in (a)):')])
ink_line(p, Rb(p, 243.3, 1), [t_('U = W + D   \u2192   D = U \u2212 W')])
ink_line(p, Rb(p, 243.3, 2), [t_('Using U from (b):  D = 3.06 \u00d7 10'), sup('\u22124'), t_(' \u2212 1.05 \u00d7 10'), sup('\u22125'), t_(' = 2.96 \u00d7 10'), sup('\u22124'), t_(' N')])
ink_line(p, Rb(p, 243.3, 3), [t_('Stokes\u2019 law:  D = 6\u03c0\u03b7rv   \u2192   v = D \u00f7 (6\u03c0\u03b7r)')])
ink_line(p, Rb(p, 243.3, 4), [t_('v = 2.96 \u00d7 10'), sup('\u22124'), t_(' \u00f7 (6\u03c0 \u00d7 4.90 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.00 \u00d7 10'), sup('\u22123'), t_(') = 0.16'), MS1])
ink_line(p, Rb(p, 243.3, 5), [t_('Limiting speed:  v'), sub('R'), t_(' = 10\u03b7 \u00f7 (\u03c1d) = (10 \u00d7 4.90 \u00d7 10'), sup('\u22122'), t_(') \u00f7 (930 \u00d7 4.00 \u00d7 10'), sup('\u22123'), t_(')')])
ink_line(p, Rb(p, 243.3, 6), [t_('v'), sub('R'), t_(' = 0.13'), MS1])
ink_line(p, Rb(p, 243.3, 7), [t_('The bead rises at 0.16'), MS1, t_(', which is greater than v'), sub('R'), t_(' = 0.13'), MS1, t_(':')])
ink_line(p, Rb(p, 243.3, 8), [t_('the flow would not be laminar, so Stokes\u2019 law cannot be applied')])
ink_line(p, Rb(p, 243.3, 9), [t_('to this bead.')])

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
print('width overflows:', CHECKS if CHECKS else 'none')
print('saved', OUT)
import os
print('size:', os.path.getsize(OUT))
