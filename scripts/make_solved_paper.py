"""
WPH11/01 January 2020 — solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Every answer point is taken from the published mark scheme (WPH11_01_MS_2020, Pearson).
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)      # for measuring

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
    """i-th dotted row of the answer block on page pno starting at y >= y0.
    Multi-part pages need band-scoped indices: a flat R(p, k) runs across
    part boundaries and pushes later answers into the wrong sub-question."""
    ys = [y for y in ROWS.get(pno, []) if y >= y0]
    return ys[i]

# =====================================================================
# SECTION A — crosses and reasons (answers from MS pages 6-7)
# =====================================================================
MCQ = [
    # (page_idx, box_y, answer_index, reason lines)
    (1, [195.8, 219.8, 243.8, 267.8], 2, ['kg m² s⁻³ is the watt:', 'only power fits. A kg m s⁻²,', 'B kg m s⁻¹, D kg m² s⁻².']),
    (1, [363.8, 387.8, 411.8, 435.8], 1, ['field strength is the force', 'per unit mass (g = F/m);', 'D is gravitational potential.']),
    (2, [351.9, 375.9, 399.9, 423.9], 1, ['magnitude unchanged, so Δv', 'runs tip of ‘before’ → tip of', '‘after’: right, slightly down.']),
    (3, [123.8, 147.8, 171.8, 195.8], 3, ['moving up: weight and drag', 'act down; resultant not zero,', 'so mg + F = ma.']),
    (3, [459.8, 483.8, 507.8, 531.8], 3, ['P: +1 m s⁻¹ for 1 s then', '−1 m s⁻¹ for 1 s → back at', 'start. Q: +1 m s⁻¹ for 4 s →', '4 m away: further. → D']),
    (4, [147.8, 195.8, 243.8, 291.8], 0, ['Δv = −5 − 7 = −12 m s⁻¹', '(+ towards wall): t = 12/300', '= 0.04 s — option A;', 'B, D give 2/300; C negative.']),
    (4, [459.9, 483.9, 507.9, 531.9], 3, ['third-law pair: the two forces', 'are equal (not A, B); Y’s force', 'opposes X, so X slows to < v.']),
    (5, [123.8, 171.8, 219.8, 267.8], 3, ['useful output = 350 × 25 J;', 'input = output ÷ 0.68.', '÷ 68 would give units of J⁻¹.']),
    (5, [567.8, 591.8, 615.8, 639.8], 2, None),  # Q9: one-line reason under the table, added below
    (6, [255.8, 279.8, 303.8, 327.9], 0, ['as v grows, drag grows, so', 'resultant force (gradient)', 'falls; weight is constant.']),
]
for pno, ys, idx, reason in MCQ:
    cross(doc[pno], 61.8 if pno != 2 else 66.0, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)
doc[5].insert_text((47, 661.5), 'R: limit of proportionality; Q: elastic limit; P: yield point.',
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
p = 7
ink_line(p, R(p, 0), [t('Measure the length l of each fall with the ruler (l in m) and the time t of')])
ink_line(p, R(p, 1), [t('each fall with the timer (t in s); repeat for a range of values of l.')])
ink_line(p, R(p, 2), [t('The ball falls from rest: l = ut + ½at² with u = 0 gives l = ½ g t².')])
ink_line(p, R(p, 3), [t('Plot l / m against t² / s² — see sketch: a straight line through the origin.')])
ink_line(p, R(p, 4), [t('The gradient of this line is g/2, so g = 2 × gradient of the l–t² graph.')])
# sketch: straight line through origin on the printed axes + axis labels
pg = doc[p]
pg.draw_line((236.9, 470.0), (348, 384), color=INK, width=1.4)
pg.insert_text((196, 375), 'l / m', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
pg.insert_text((324, 487), 't² / s²', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)

# ---- p9 / Q12 (6) ----
p = 8
ink_line(p, R(p, 0), [t('The flow of the fluid past the sphere must be laminar (streamlined, non-turbulent).')])
ink_line(p, R(p, 1), [t('At terminal velocity the resultant force is zero, so drag D = W − U:')])
ink_line(p, R(p, 2), [t('W = mg = 9.1 × 10'), sup('\u22124'), t(' × 9.81 = 8.9 × 10'), sup('\u22123'), t(' N')])
ink_line(p, R(p, 3), [t('D = 8.9 × 10'), sup('\u22123'), t(' − 1.1 × 10'), sup('\u22123'), t(' = 7.8 × 10'), sup('\u22123'), t(' N  (the drag needed at 0.50'), MS1, t(')')])
ink_line(p, R(p, 4), [t('Stokes’ law drag at this speed:  F = 6 π r η v')])
ink_line(p, R(p, 5), [t('F = 6 × π × 3.0 × 10'), sup('\u22123'), t(' × 8.9 × 10'), sup('\u22124'), t(' × 0.50 = 2.5 × 10'), sup('\u22125'), t(' N')])
ink_line(p, R(p, 6), [t('The motion actually needs 7.8 × 10'), sup('\u22123'), t(' N of drag — about 300 × the Stokes')])
ink_line(p, R(p, 7), [t('value: 2.5 × 10'), sup('\u22125'), t(' ≠ 7.8 × 10'), sup('\u22123'), t(', so Stokes’ law does not apply here:')])
ink_line(p, R(p, 8), [t('the drag is far larger than predicted, so the flow cannot be laminar.')])
light_line(p, R(p, 9), 'e.c.f. W = 9.0 × 10−3 N → D = 7.9 × 10−3 N — same conclusion.')

# ---- p10 / Q13(a)(b) ----
p = 9
ink_line(p, R(p, 0), [t('The point at which the whole weight of the book may be taken to act.')])
pg = doc[p]
pg.draw_line((224.2, 696.7), (344, 640.7), color=INK, width=1.4)
pg.draw_line((217.2, 640.7), (224.2, 640.7), color=INK, width=0.9)
pg.draw_line((217.2, 696.7), (224.2, 696.7), color=INK, width=0.9)
pg.insert_text((205, 644.5), 'W', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
pg.insert_text((192, 700.5), '½W', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)

# ---- p11 / Q13(c) (2) ----
p = 10
ink_line(p, R(p, 0), [t('When x > l/2 the centre of gravity of the book is beyond the edge of the shelf,')])
ink_line(p, R(p, 1), [t('so the line of action of the weight no longer passes through the shelf.')])
ink_line(p, R(p, 2), [t('The weight then has a clockwise moment about the edge and nothing can give an')])
ink_line(p, R(p, 3), [t('anticlockwise moment to balance it: the book topples off the shelf.')])

# ---- p13 / Q14 (6, starred) ----
p = 12
lines14 = [
    [t('At low stresses and strains the two graphs are identical: until the stress is large')],
    [t('enough to break capsules, sample B behaves exactly like the plain concrete —')],
    [t('the glue has not been released, so the capsules change nothing at low stress.')],
    [t('When a crack starts to spread it reaches capsules, which break and release glue')],
    [t('into the crack; the glue glues the two faces back together, so the crack stops')],
    [t('spreading instead of running through the whole sample.')],
    [t('From that stress onwards the properties change: the area under the stress–strain')],
    [t('graph for B is greater than for A, so B absorbs more energy before fracture —')],
    [t('the capsule concrete is tougher.')],
    [t('At high stress the B graph is steeper, so stress ÷ strain is greater: B is stiffer')],
    [t('(greater Young modulus), and B reaches a higher maximum stress before')],
    [t('fracture, so the capsule concrete is also stronger than plain concrete.')],
]
for i, segs in enumerate(lines14):
    ink_line(p, R(p, i), segs)

# ---- p14 / Q15(a)(b) ----
p = 13
ink_line(p, R(p, 0), [t('Falling from rest through s = 0.60 m: u = 0, so')])
ink_line(p, R(p, 1), [t('v² = u² + 2gs = 2 × 9.81 × 0.60 = 11.8 m² s'), sup('\u22122')])
ink_line(p, R(p, 2), [t('v = '), rt('11.8'), t(' = 3.43'), MS1])
ink_line(p, R(p, 3), [t('v = 3.4'), MS1, t(' — about 3'), MS1, t(' as required.')])
tail_value(p, T(p, 0), [t('3.4 × sin 70° = 3.2'), MS1])
tail_value(p, T(p, 1), [t('3.4 × cos 70° = 1.2'), MS1])

# ---- p15 / Q15(c) (4) ----
p = 14
ink_line(p, R(p, 0), [t('After the bounce (from (b)): v'), sub('h'), t(' = 3.2'), MS1, t(' horizontally, v'), sub('v'), t(' = 1.2'), MS1, t(' up.')])
ink_line(p, R(p, 1), [t('Time to cover the 1.23 m to the end of the ramp:  t = 1.23 ÷ 3.2 = 0.385 s')])
ink_line(p, R(p, 2), [t('Vertical displacement in this time (up positive):  s = v'), sub('v'), t('t − ½ g t²')])
ink_line(p, R(p, 3), [t('s = (3.4 cos 70°) × 0.385 − ½ × 9.81 × (0.385)²')])
ink_line(p, R(p, 4), [t('s = 0.45 − 0.73 = −0.28 m, i.e. the ball is 0.28 m below A.')])
ink_line(p, R(p, 5), [t('Height above the ground at the end of the ramp: 0.86 − 0.28 = 0.58 m > 0')])
ink_line(p, R(p, 6), [t('So the ball passes the end of the ramp still 0.58 m above ground level and')])
ink_line(p, R(p, 7), [t('never comes back down onto the ramp — it does not bounce a second time.')])

# ---- p16 / Q16(a)(i) (2) ----
p = 15
ink_line(p, R(p, 0), [t('The 83 ms is the time from the pop to v = 0 at the top; by symmetry this equals')])
ink_line(p, R(p, 1), [t('the time to fall from rest through the same height:  h = ½ g t² = ½ × 9.81 × 0.083²')])
tail_value(p, T(p, 0), [t('3.4 cm (0.034 m)')])

# ---- p17 / Q16(a)(ii) (3) + Q16(b) (4) ----
p = 16
ink_line(p, R(p, 0), [t('Take upwards as positive, so a = −g. At the top v = 0. With s = 0.034 m and')])
ink_line(p, R(p, 1), [t('t = 0.083 s,  s = ut + ½at²  gives:')])
ink_line(p, R(p, 2), [t('0.034 = u × 0.083 − ½ × 9.81 × (0.083)²')])
ink_line(p, R(p, 3), [t('u = '), fr([t('0.034 + ½ × 9.81 × (0.083)²')], [t('0.083')]), t('  = 0.82'), MS1])
light_line(p, R(p, 4), 'check: u = g t = 9.81 × 0.083 = 0.81 m s−1 ✓')
tail_value(p, T(p, 0), [t('0.82'), MS1])
ink_line(p, R(p, 5), [t('Mass of water turned to steam:  m'), sub('s'), t(' = 14% × 0.11 g = 0.0154 g = 1.54 × 10'), sup('\u22125'), t(' kg')])
ink_line(p, R(p, 6), [t('Mass of the popped kernel:  m'), sub('k'), t(' = 0.11 − 0.0154 = 0.0946 g = 9.46 × 10'), sup('\u22125'), t(' kg')])
ink_line(p, R(p, 7), [t('Before popping everything is at rest, so the total momentum is zero. After:')])
ink_line(p, R(p, 8), [t('0 = m'), sub('k'), t(' × 1.5 − m'), sub('s'), t(' × v   (momentum is conserved)')])
ink_line(p, R(p, 9), [t('v = '), fr([t('0.0946 g × 1.5')], [t('0.0154 g')]), t(' = 9.2'), MS1, t(' — the steam leaves downwards')])
tail_value(p, T(p, 1), [t('9.2'), MS1])

# ---- p18 / Q17(a)(i) (4) ----
p = 17
lines17a = [
    [t('Pulling the glider back stores elastic energy in the cord:')],
    [t('E'), sub('el'), t(' = ½ F Δx with F = k Δx, so E'), sub('el'), t(' = ½ k Δx².')],
    [t('On release this elastic energy transfers to kinetic energy of the glider (the')],
    [t('air track is frictionless):  ½ m v² = ½ k Δx².')],
    [t('So v² = (k/m) Δx², i.e.  v = '), rt('k/m'), t(' × Δx.')],
    [t('m (mass of glider) and k (stiffness of the cord) are both constant, so v ∝ Δx —')],
    [t('a straight line through the origin, as predicted.')],
]
for i, segs in enumerate(lines17a):
    ink_line(p, R(p, i), segs)

# ---- p19 / Q17(a)(ii) (3) + Q17(b) (2) ----
p = 18
ink_line(p, R(p, 0), [t('From the straight part of the graph take two well-separated points:')])
ink_line(p, R(p, 1), [t('(Δx, v) = (0.10 m, 2.2'), MS1, t(') and (0.40 m, 4.8'), MS1, t(').')])
ink_line(p, R(p, 2), [t('gradient = '), fr([t('4.8 − 2.2')], [t('0.40 − 0.10')]), t(' = 8.7 s'), sup('\u22121')])
ink_line(p, R(p, 3), [t('With v = '), rt('k/m'), t(' × Δx, gradient = '), rt('k/m'), t(', so  k = m × gradient²')])
ink_line(p, R(p, 4), [t('k = 0.300 kg × (8.7 s'), sup('\u22121'), t(')² = 22.6 N m'), sup('\u22121')])
light_line(p, R(p, 5), 'k = 23 N m−1; values in the range 22–26 N m−1 are accepted.')
tail_value(p, T(p, 0), [t('23 N m'), sup('\u22121')])
ink_line(p, Rb(p, 450, 0), [t('Beyond Δx ≈ 0.5 m the cord is stretched past its limit of proportionality:')])
ink_line(p, Rb(p, 450, 1), [t('the extension is no longer proportional to the force, so Hooke’s law (F = k Δx)')])
ink_line(p, Rb(p, 450, 2), [t('no longer applies and ½ k Δx² no longer gives the energy stored — the graph')])
ink_line(p, Rb(p, 450, 3), [t('curves away from the straight line (v now grows less than proportionally).')])

# ---- p20 / Q18(a) (1) + Q18(b)(i) (3) ----
p = 19
ink_line(p, R(p, 0), [t('The Young modulus of a material is the ratio of stress to strain (stress ÷ strain).')])
ink_line(p, Rb(p, 375, 0), [t('Mean diameter: d = (0.230 + 0.235 + 0.230 + 0.240) ÷ 4 = 0.234 mm')])
ink_line(p, Rb(p, 375, 1), [t('r = 0.117 × 10'), sup('\u22123'), t(' m, and  A = π r²')])
ink_line(p, Rb(p, 375, 2), [t('A = π × (0.117 × 10'), sup('\u22123'), t(')² = 4.3 × 10'), sup('\u22128'), t(' m²')])
tail_value(p, T(p, 0), [t('4.3 × 10'), sup('\u22128'), t(' m²')])

# ---- p21 / Q18(b)(ii) (3) + Q18(b)(iii) (2) ----
p = 20
ink_line(p, R(p, 0), [t('The load F = m g, and the graph plots m against Δx, so m/Δx = gradient. Then')])
ink_line(p, R(p, 1), [t('E = stress/strain = (F/A) ÷ (Δx/x) = F x ÷ (A Δx) = gradient × g × x ÷ A')])
ink_line(p, R(p, 2), [t('E = 195 × 9.81 × 3.50 ÷ (4.3 × 10'), sup('\u22128'), t(')')])
ink_line(p, R(p, 3), [t('E = 1.56 × 10'), sup('11'), t(' Pa')])
light_line(p, R(p, 4), 'e.c.f. from (b)(i)')
tail_value(p, T(p, 0), [t('1.6 × 10'), sup('11'), t(' Pa')])
ink_line(p, R(p, 5), [t('For the same load, a 2.00 m wire extends less (Δx ∝ length), so her graph of m')])
ink_line(p, R(p, 6), [t('against Δx is steeper: the gradient is greater than 195 kg m'), sup('\u22121'), t('.')])
ink_line(p, R(p, 7), [t('But E = gradient × g × x ÷ A uses the smaller x as well, so the Young modulus')])
ink_line(p, R(p, 8), [t('comes out the same — E is a property of the material (copper), not the sample.')])

# ---- p22 / Q19(a) (3): free-body diagram ----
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
p = 22
ink_line(p, Rb(p, 115, 0), [t('The water exerts an upward force (an upthrust) on the suspended sphere.')])
ink_line(p, Rb(p, 115, 1), [t('By Newton’s third law, the sphere exerts an equal downward force on the water.')])
ink_line(p, Rb(p, 115, 2), [t('This extra downward force acts through the water onto the balance, so the')])
ink_line(p, Rb(p, 115, 3), [t('reading increases (315 g → 465 g).')])
ink_line(p, Rb(p, 355, 0), [t('Extra reading = 465 − 315 = 150 g = 0.150 kg: the mass of water displaced.')])
ink_line(p, Rb(p, 355, 1), [t('Volume of displaced water = volume of sphere:  V = '), fr([t('0.150')], [t('1000')]), t(' = 1.5 × 10'), sup('\u22124'), t(' m³')])
ink_line(p, Rb(p, 355, 2), [t('Mass of sphere:  m = ρ V = 2000 × 1.5 × 10'), sup('\u22124')])
ink_line(p, Rb(p, 355, 3), [t('m = 0.30 kg')])
tail_value(p, T(p, 0), [t('0.30 kg')])
ink_line(p, Rb(p, 620, 0), [t('Oil is less dense than water, so the upthrust on the sphere is smaller.')])
ink_line(p, Rb(p, 620, 1), [t('The sphere therefore pushes down on the oil with a smaller force, and the final')])
ink_line(p, Rb(p, 620, 2), [t('balance reading increases less than it did with water (below 465 g).')])

# =====================================================================
# font subsetting + save
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('width overflows:', CHECKS if CHECKS else 'none')
print('saved', OUT)
import os
print('size:', os.path.getsize(OUT))
