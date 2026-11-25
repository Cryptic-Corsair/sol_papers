"""
WPH01/01 October 2017 - solved paper generator.
Layer: original vector QP pages (P50791A, Thursday 12 October 2017) + LXGW WenKai
'ink' aligned to the printed answer rows.
  * answers copied from the October 2017 mark scheme (WPH01_01_MS_1710)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers, alternatives,
    notes, box crosses and drawings (user's standing choice)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, with a
    short side note beside it
  * drawn ink where the paper asks for it:
      Q12(b)     laminar flow lines around the printed ball bearing
                 (two outer lines straight past it, two inner lines curving
                 around it and parallel again, up-pointing arrowheads)
      Q14(b)     unloading curve below the printed loading curve, from the end
                 of the loading graph back to its beginning
      Q15(a)     tangent to the printed displacement-time graph at t = 15 s
                 through (10.5 s, 100 m) and (20 s, 520 m), the mark scheme's
                 own example tangent
Positioning safeguards (user asked for better positioning):
  * every line is width-asserted against the right boundary (no silent drift)
  * answers start exactly at the printed dotted row start (x = 70.9)
  * notes auto-wrap at word boundaries instead of overflowing
  * every answer line baseline is a surveyed printed dotted-row baseline
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2017-oct-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2017-oct-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 578.0                     # widest printed dotted row ends at 578.5

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P50791A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Thursday 12 October 2017' in _all_qp
_ms = fitz.open('/home/z/my-project/work/sources/wph01-2017-oct-ms.pdf')
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'October 2017' in _all_ms and 'WPH01' in _all_ms

# =====================================================================
# positioning safeguards
# =====================================================================
PROBLEMS = []

def check_width(x, w, tag):
    if x + w > RIGHT:
        PROBLEMS.append(f'{tag} overflows right edge x={round(x+w,1)}')

def W(seg, size):
    w = 0.0
    for k, s in seg:
        if k == 't':
            w += F.text_length(s, size)
        elif k in ('sup', 'sub'):
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('\u221a', size) + F.text_length(s, size)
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
    return x

def ink_line(pno, row_y, segs, size=11.5, x=70.9, tag=''):
    """Answer line anchored to a printed dotted row baseline."""
    check_width(x, W(segs, size), f'p{pno+1} y{round(row_y,1)} {tag}')
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)

def ink_at(pno, x, y, segs, size=11.5, tag=''):
    check_width(x, W(segs, size), f'p{pno+1} y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y, segs, size, INK)

def note_line(pno, row_y, text, x=70.9, size=9.5):
    """Small note anchored to a printed dotted row baseline, auto-wrapped."""
    wrap_note(pno, x, row_y - 1.8, text, size, 13.0)

def note_at(pno, x, y, text, size=9.5):
    wrap_note(pno, x, y, text, size, 13.0)

def wrap_note(pno, x, y, text, size, gap):
    """Write plain text, wrapping at word boundaries so nothing overflows."""
    words = text.split(' ')
    line = ''
    for wd in words:
        trial = (line + ' ' + wd).strip()
        if R.text_length(trial, size) + x > RIGHT and line:
            doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
            y += gap
            line = wd
        else:
            line = trial
    if line:
        doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def tail_write(pno, y, segs, x, tag=''):
    """Write the final value on the printed dotted tail of a 'Label =' line."""
    check_width(x, W(segs, 11.5), f'p{pno+1} tail y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y - 1.8, segs, 11.5, INK)

def mcq_mark(pno, bx, by, note_x=None, note_y=None, note=None):
    """Bold cross centred in the printed option box of the CORRECT option."""
    page = doc[pno]
    cx, cy = bx + 4.41, by + 4.41
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)
    if note is None:
        return
    if isinstance(note, str):
        wrap_note(pno, note_x, note_y, note, 9.5, 13.0)
    else:
        check_width(note_x, W(note, 9.5), f'p{pno+1} mcq note')
        draw_seg(page, note_x, note_y, note, 9.5, INK, 'wkR', REG)

def dashed(page, p0, p1, on=3.4, off=3.4, width=0.9):
    """Manual dashed line so no dependency on dash support."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 0.1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    t = 0.0
    while t < L:
        t2 = min(t + on, L)
        page.draw_line((x0 + ux * t, y0 + uy * t), (x0 + ux * t2, y0 + uy * t2),
                       color=INK, width=width)
        t = t2 + off

def arrow(page, x0, y0, x1, y1, head=8.0, width=1.5):
    """Solid shaft plus open V arrowhead at the (x1,y1) end."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    page.draw_line((x0, y0), (bx, by), color=INK, width=width)
    left = (bx - uy * head * 0.55, by + ux * head * 0.55)
    right = (bx + uy * head * 0.55, by - ux * head * 0.55)
    page.draw_line(left, (x1, y1), color=INK, width=width)
    page.draw_line(right, (x1, y1), color=INK, width=width)

def curve(page, p0, p1, p2, p3, width=1.5, n=26):
    """Cubic Bezier sampled as a polyline."""
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    for i in range(n):
        page.draw_line(pts[i], pts[i + 1], color=INK, width=width)

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 3, 12: 4, 13: 4, 14: 5, 15: 5, 16: 9, 17: 12, 18: 11, 19: 17}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'D', 2: 'B', 3: 'D', 4: 'C', 5: 'C', 6: 'A', 7: 'B', 8: 'C', 9: 'D', 10: 'D'}
assert abs(0.040 * 9.81 * 1.5 - 0.59) < 5e-3                                  # MCQ 3
assert abs(math.hypot(3, 4) - 5) < 1e-9                                        # MCQ 8
assert abs(6 * math.pi * 0.98 * 4.0e-3 * 7.1e-3 - 5.246e-4) < 2e-7             # Q12(a)
assert abs(929 * 5e-4 - 0.4645) < 1e-6                                         # Q14(a)
assert abs((520 - 100) / (20.0 - 10.5) - 44.2) < 0.05                          # Q15(a)
u_v = 9.5 * math.sin(math.radians(10))
assert abs(u_v - 1.65) < 5e-3                                                  # Q17(b)(i)
s_v = u_v * 1.8 + 0.5 * (-9.81) * 1.8 ** 2
assert abs(s_v + 12.9) < 0.05 and round(abs(s_v)) == 13
u_h = 9.5 * math.cos(math.radians(10))
assert abs(u_h - 9.36) < 5e-3 and abs(u_h * 1.8 - 16.8) < 0.05                 # Q17(b)(ii)
assert round(u_h * 1.8) == 17
Wt = 0.960 * 9.81                                                             # Q18(a)
assert abs(Wt - 9.42) < 5e-3
A = 1.0e-2 * 1.0e-4
sigma = Wt / A
assert abs(sigma - 9.42e6) < 5e3
eps = sigma / 2.5e9
assert abs(eps - 3.77e-3) < 2e-5 and round(eps * 100, 2) == 0.38
Fw = 960 * math.cos(math.radians(12))                                         # Q19(b)(i)
Tz = 310 * math.cos(math.radians(40))
assert abs((Fw - Tz) - 701.5) < 0.1 and abs((Fw - Tz) - 700) < 2
m_sys = 702 / 9.81                                                            # Q19(b)(ii)
assert abs(m_sys - 71.6) < 0.05
a_min = (Fw - 702) / m_sys
assert abs(a_min - 3.31) < 0.01 and round(a_min, 1) == 3.3
v_w = 49.0 / (1030 * 4.60e-3)                                                 # Q19(c)(i)
assert abs(v_w - 10.34) < 0.01
P_min = (49.0 * 9.81 * 12.0) + 0.5 * 49.0 * 10.3 ** 2                         # Q19(c)(ii)
assert abs(P_min - 8367.5) < 0.5
P_show = (49.0 * 9.81 * 12.0) + 0.5 * 49.0 * 10 ** 2
assert abs(P_show - 8200) < 20

# =====================================================================
# SECTION A - bold cross in the correct box + short side note
# answers from the mark scheme pages 5-6 (1D 2B 3D 4C 5C 6A 7B 8C 9D 10D)
# note baselines sit on the printed option text baseline
# =====================================================================
mcq_mark(1, 88.8, 294.7)                       # Q1  D  m s-2
note_at(1, 155, 300.5,
         's is the unit for time which is scalar, m\u00b3 is the unit for volume which is scalar,')
note_at(1, 155, 312.5,
         'and m s\u207b\u00b9 is the unit for both speed and velocity so is both scalar and vector.')

mcq_mark(1, 88.8, 618.8, 160, 627.7,          # Q2  B  60 m
         '30 m is the radius and half the displacement, so the displacement is 60 m.')

mcq_mark(2, 93.2, 210.8, 155, 218.9,          # Q3  D  0.59 J
         [t_('mg\u0394h = 0.040 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'),
          t_(' \u00d7 1.5 m = 0.59 J.')])

mcq_mark(2, 93.2, 666.8, 155, 674.8,          # Q4  C  v2 proportional to s
         'i.e. v\u00b2 \u221d s, as the others are v \u221d s\u00b2, v \u221d \u2212s and v \u221d s.')

mcq_mark(3, 88.8, 198.7, 230, 207.1,          # Q5  C  viscosity of water
         'the weight of the raindrop depends on the density and the volume of the water, '
         'and the drag force acting on the raindrop depends on the viscosity of the air.')

mcq_mark(3, 88.8, 462.8, 155, 471.1,          # Q6  A  hard
         'the resistance to scratching of the surface of a material does not depend on the '
         'stiffness, the strength or the toughness of the material.')

mcq_mark(4, 93.2, 630.8, 155, 639.5,          # Q7  B
         'F acts in a forward direction, and N must be perpendicular to the surface that '
         'the shoe is in contact with.')

mcq_mark(5, 88.8, 198.7, 160, 207.1,          # Q8  C  5 m s-1
         [t_('5'), sup('2'), t_(' = 3'), sup('2'), t_(' + 4'), sup('2'),
          t_(', so the magnitude of the resultant velocity is 5 m s'), sup('\u207b\u00b9'), t_('.')])

mcq_mark(5, 88.8, 618.8)                      # Q9  D  80 x g x 450 x sin25
note_at(5, 240, 624.0, 'the vertical distance travelled is 450 \u00d7 sin25\u00b0,')
note_at(5, 240, 636.5, 'and not the horizontal distance 450 \u00d7 cos25\u00b0.')

mcq_mark(6, 93.2, 498.8)                      # Q10 D  x, x, 2x
note_at(6, 100, 522.0,
         'M will have the same extension as L which is x, and N will have double the '
         'extension to L and M.')

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p8 / Q11 (3): effect of lower temperatures on the crystals ----
p = 7
ink_line(p, 308.2, [t_('Viscosity is greater at lower temperatures, and this increases the (viscous)')])
ink_line(p, 336.4, [t_('drag force (acting on the crystal), so the crystal moves more slowly.')])
note_line(p, 392.7,
          '(Or temperature is inversely proportional to viscosity. Or the flow rate of the honey is')
note_line(p, 420.9,
          'lower, or the formation of larger crystals is reduced. Accept converse for MP1 only.)')

# ---- p9 / Q12(a) (2): maximum drag force ----
p = 8
ink_line(p, 344.5, [t_('F = 6\u03c0\u03b7rv = 6 \u00d7 \u03c0 \u00d7 0.98 Pa s \u00d7 4.0 \u00d7 10'), sup('\u207b\u00b3'),
                    t_(' m \u00d7 7.1 \u00d7 10'), sup('\u207b\u00b3'), t_(' m s'), sup('\u207b\u00b9')])
ink_line(p, 372.7, [t_('F = 5.246 \u00d7 10'), sup('\u207b\u2074'), t_(' N')])
tail_write(p, 429.1, [t_('5.2 \u00d7 10'), sup('\u207b\u2074'), t_(' N')], x=393)

# ---- p9 / Q12(b) (2): laminar flow lines around the printed ball bearing ----
# printed cylinder (253.5, 498.8)-(396.5, 728.8); ball bearing circle centre
# (328.7, 595.5) r 8.5; printed flow lines below the ball at x 289.9, 314.3,
# 338.6, 363.0 with tops at y = 678.0 and up-pointing arrowheads
p = 8
for x in (289.9, 363.0):                       # two outer lines straight past the ball
    doc[p].draw_line((x, 678.0), (x, 515.0), color=INK, width=1.2)
    doc[p].draw_line((x - 2.9, 520.7), (x, 515.0), color=INK, width=1.1)
    doc[p].draw_line((x, 515.0), (x + 2.9, 520.7), color=INK, width=1.1)
# inner left line, curving around the ball and parallel again above it
doc[p].draw_line((314.3, 678.0), (314.3, 655.0), color=INK, width=1.2)
curve(doc[p], (314.3, 655.0), (314.3, 628.0), (309.0, 608.0), (306.6, 595.5), width=1.2)
curve(doc[p], (306.6, 595.5), (305.5, 584.0), (311.0, 562.0), (314.3, 552.0), width=1.2)
doc[p].draw_line((314.3, 552.0), (314.3, 515.0), color=INK, width=1.2)
doc[p].draw_line((311.4, 520.7), (314.3, 515.0), color=INK, width=1.1)
doc[p].draw_line((314.3, 515.0), (317.2, 520.7), color=INK, width=1.1)
# inner right line
doc[p].draw_line((338.6, 678.0), (338.6, 655.0), color=INK, width=1.2)
curve(doc[p], (338.6, 655.0), (338.6, 628.0), (346.0, 608.0), (349.4, 595.5), width=1.2)
curve(doc[p], (349.4, 595.5), (350.5, 584.0), (344.0, 562.0), (338.6, 552.0), width=1.2)
doc[p].draw_line((338.6, 552.0), (338.6, 515.0), color=INK, width=1.2)
doc[p].draw_line((335.7, 520.7), (338.6, 515.0), color=INK, width=1.1)
doc[p].draw_line((338.6, 515.0), (341.5, 520.7), color=INK, width=1.1)
note_at(p, 110, 740.0, '(Do not award MP2 if any turbulent flow is included.)')

# ---- p10 / Q13(a) (2): ductile ----
p = 9
ink_line(p, 333.1, [t_('Brass is ductile, so it can be drawn into shapes (under tension),')])
ink_line(p, 361.3, [t_('as there is (large) permanent/plastic deformation under tension.')])
note_line(p, 389.4,
          '(Or the tubing will not return to its original shape/length when the tensile '
          'force is removed.)')

# ---- p10 / Q13(b) (2): malleable ----
ink_line(p, 516.1, [t_('Brass is malleable, so it can be hammered into shape (under compression),')])
ink_line(p, 544.3, [t_('as there is permanent/plastic deformation under compression.')])
note_line(p, 572.5,
          '(Or the tubing will not return to its original shape/length when the compressive '
          'force is removed.)')

# ---- p11 / Q14(a) (3): work done stretching the rubber band ----
p = 10
ink_line(p, 491.4, [t_('Work done = area under the graph.')])
ink_line(p, 519.6, [t_('Work done = 929 squares \u00d7 5 \u00d7 10'), sup('\u207b\u2074'), t_(' J = 0.465 J')])
note_line(p, 547.7,
          '(accept 0.46 to 0.48 J. Or number of large cm squares \u00d7 1.25 \u00d7 10\u207b\u00b2 J, or the area')
note_line(p, 575.9,
          'under graph approximated to a minimum of two shapes.)')
tail_write(p, 660.4, [t_('0.465 J')], x=394)

# ---- p11 / Q14(b) (2): unloading curve below the loading curve ----
# printed loading curve runs (465.5, 167.5) -> (153.9, 383.5); the unloading
# curve starts at the end of the given graph, stays below it, and ends at the
# beginning of the given graph (the origin)
curve(doc[p], (465.5, 167.5), (460.0, 235.0), (446.0, 272.0), (428.0, 291.0), width=1.4)
curve(doc[p], (428.0, 291.0), (392.0, 338.0), (330.0, 353.0), (282.0, 356.0), width=1.4)
curve(doc[p], (282.0, 356.0), (228.0, 362.0), (180.0, 368.0), (153.9, 383.5), width=1.4)

# ---- p13 / Q15(a) (3): correct velocity at 15 s ----
p = 12
# tangent drawn onto the printed graph at t = 15 s, through the mark scheme's
# own example points (10.5 s, 100 m) and (20 s, 520 m)
doc[p].draw_line((350.4, 265.4), (458.1, 146.4), color=INK, width=1.2)
ink_line(p, 477.6, [t_('20 m s'), sup('\u207b\u00b9'), t_(' is the average velocity, as the velocity is not constant,')])
ink_line(p, 505.8, [t_('the car is accelerating. The tangent is drawn onto the graph at t = 15 s,')])
ink_line(p, 534.0, [t_('and the gradient of the tangent = (520 m \u2212 100 m) \u00f7 (20.0 s \u2212 10.5 s) = 44.2 m s'), sup('\u207b\u00b9')])
note_line(p, 562.1,
          '(Do not award the tangent mark for approximating the curve to a straight line at 15 s.)')
note_at(p, 70.9, 572.5, '(Or use of correct equations of motion with u = 0.)')
tail_write(p, 590.3, [t_('40 m s'), sup('\u207b\u00b9')], x=394)

# ---- p13 / Q15(b) (2): why the rate of increase of the gradient decreased ----
ink_line(p, 694.4, [t_('The acceleration is decreasing, as the rate of change of velocity is decreasing,')])
ink_line(p, 722.6, [t_('because the drag forces are increasing with increased velocity,')])
ink_line(p, 750.8, [t_('so the resultant force is decreasing.')])
note_line(p, 779.0, '(Or the car is heading towards terminal velocity.)')

# ---- p14 / Q16(a) (3): why the acceleration is constant ----
p = 13
ink_line(p, 374.1, [t_('The weight of M creates a force on the glider, and the tension in the string')])
ink_line(p, 402.3, [t_('is constant, so the resultant force is constant, and according to N2 there is a')])
ink_line(p, 430.4, [t_('constant acceleration.')])
note_line(p, 458.6,
          '(Or the force on the glider is Mg, so a = Mg/(M + m), and M and m are constant.)')

# ---- p14 / Q16(b)(i) (1): precision ----
ink_line(p, 703.4, [t_('The smallest division/reading/scale/value/time that can be read/measured.')])
note_line(p, 731.6, '(Or the smallest change in input that can be detected by the output.)')

# ---- p15 / Q16(b)(ii) (5): procedure to determine the acceleration ----
p = 14
ink_line(p, 179.2, [t_('Measure the distance between the light gates using a metre rule,')])
ink_line(p, 207.4, [t_('and record/measure the time to travel between the light gates.')])
ink_line(p, 235.5, [t_('Repeat the experiment with the second light gate at different positions along')])
ink_line(p, 263.7, [t_('the track (the first light gate in the same position), and plot s against t'), sup('2'), t_('.')])
ink_line(p, 291.9, [t_('The gradient = a/2, so a = 2 \u00d7 gradient.')])
note_line(p, 320.1,
          '(Or repeat the experiment with different distances between the light gates.)')
note_line(p, 348.2,
          '(Or plot t\u00b2 against s, then a = 2/gradient.)')

# ---- p16 / Q17(a) (4): motion of the cyclist ----
p = 15
ink_line(p, 446.7, [t_('The horizontal velocity is constant, so there is no horizontal acceleration,')])
ink_line(p, 474.8, [t_('as the bike is the same horizontal distance apart in each image.')])
ink_line(p, 503.0, [t_('The vertical velocity is increasing/decreasing, so there is a vertical')])
ink_line(p, 531.2, [t_('downwards acceleration/deceleration, as the images show increasing/')])
ink_line(p, 559.4, [t_('decreasing vertical distance.')])
note_line(p, 587.5,
          '(Or measurements taken from the photograph demonstrate this. Treat as neutral any')
note_line(p, 615.7,
          'descriptions of the motion before the jump.)')

# ---- p17 / Q17(b)(i) (3): vertical height h ----
p = 16
ink_line(p, 334.0, [t_('Initial vertical velocity = 9.5 m s'), sup('\u207b\u00b9'), t_(' \u00d7 sin10\u00b0 = 1.65 m s'), sup('\u207b\u00b9'), t_('.')])
ink_line(p, 362.2, [t_('s = (1.65 m s'), sup('\u207b\u00b9'), t_(' \u00d7 1.8 s) + \u00bd \u00d7 (\u22129.81 m s'), sup('\u207b\u00b2'), t_(' \u00d7 (1.8 s)'), sup('2'), t_(')')])
ink_line(p, 390.4, [t_('s = \u221212.9 m, so the height is about 13 m (ignore any negative signs).')])
tail_write(p, 503.1, [t_('13 m')], x=394)

# ---- p17 / Q17(b)(ii) (3): horizontal distance jumped ----
ink_line(p, 573.4, [t_('Initial horizontal velocity = 9.5 m s'), sup('\u207b\u00b9'), t_(' \u00d7 cos10\u00b0 = 9.36 m s'), sup('\u207b\u00b9'), t_('.')])
ink_line(p, 601.6, [t_('s = vt = 9.36 m s'), sup('\u207b\u00b9'), t_(' \u00d7 1.8 s = 16.8 m.')])
ink_line(p, 629.8, [t_('so the horizontal distance jumped is about 17 m.')])
tail_write(p, 714.3, [t_('17 m')], x=394)

# ---- p18 / Q17(c) (2): weightlessness ----
p = 17
ink_line(p, 165.2, [t_('There is no normal/contact/reaction/upwards force acting on him from the bike,')])
ink_line(p, 193.4, [t_('as the cyclist is falling with the same acceleration as the bike, so he is')])
ink_line(p, 221.5, [t_('falling freely with acceleration g, and weight is the only force acting on him.')])

# ---- p19 / Q18(a) (4): strain in the plastic ribbon ----
p = 18
ink_line(p, 245.2, [t_('W = mg = 0.960 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' = 9.42 N')])
ink_line(p, 273.3, [t_('\u03c3 = F/A = 9.42 N \u00f7 (1.0 \u00d7 10'), sup('\u207b\u00b2'), t_(' m \u00d7 1.0 \u00d7 10'), sup('\u207b\u2074'), t_(' m) = 9.42 \u00d7 10'), sup('6'), t_(' Pa')])
ink_line(p, 301.5, [t_('E = \u03c3/\u03b5 so \u03b5 = \u03c3/E = 9.42 \u00d7 10'), sup('6'), t_(' Pa \u00f7 2.5 \u00d7 10'), sup('9'), t_(' Pa = 3.77 \u00d7 10'), sup('\u207b\u00b3')])
note_line(p, 329.7, '(or 0.38 %.)')
tail_write(p, 470.5, [t_('3.8 \u00d7 10'), sup('\u207b\u00b3')], x=394)

# ---- p20 / Q18(b) (3): why the ribbon curls permanently ----
p = 19
ink_line(p, 587.3, [t_('The greater tension caused a greater extension,')])
ink_line(p, 615.5, [t_('so there is plastic/permanent deformation,')])
ink_line(p, 643.6, [t_('and the outside/side with greater tension is left longer,')])
ink_line(p, 671.8, [t_('so it bends to produce the curling.')])

# ---- p21 / Q18(c)(i) (1): diameter against tension ----
p = 20
ink_line(p, 367.3, [t_('The greater the tension/stress, the smaller the diameter of the')])
ink_line(p, 395.5, [t_('ribbon coil formed.')])

# ---- p21 / Q18(c)(ii) (1): effect of the edge shape ----
ink_line(p, 479.8, [t_('The greater the area of the blade, the greater the diameter, e.g. the sharper')])
ink_line(p, 508.0, [t_('the edge, the smaller the diameter.')])

# ---- p21 / Q18(c)(iii) (2): why slower speed gives smaller curls ----
ink_line(p, 602.3, [t_('The force/stress is applied for a greater time (the ribbon is stretched for')])
ink_line(p, 630.5, [t_('a greater time), so there is a greater difference between the extensions,')])
ink_line(p, 658.7, [t_('and the diameter decreases.')])

# ---- p22 / Q19(a) (4): Newton's laws and the jet pack ----
p = 21
ink_line(p, 395.5, [t_('There is a downward force on the ejected water,')])
ink_line(p, 423.6, [t_('so due to N3 the ejected water exerts an equal and opposite force on')])
ink_line(p, 451.8, [t_('the flyer/jet pack. There is a resultant force on the flyer, as the force of')])
ink_line(p, 480.0, [t_('water on the jet pack is greater than the weight (+ tension),')])
ink_line(p, 508.2, [t_('so the flyer/jet pack accelerates upwards according to N1/2.')])
note_line(p, 536.3, '(Or the flyer/jet pack rises from rest according to N1/2.)')

# ---- p23 / Q19(b)(i) (3): show that the maximum weight is about 700 N ----
p = 22
ink_line(p, 360.3, [t_('(Fw \u00d7 cos12\u00b0) \u2212 W \u2212 (T \u00d7 cos40\u00b0) = 0')])
ink_line(p, 387.1, [t_('so W = (960 N \u00d7 cos12\u00b0) \u2212 (310 N \u00d7 cos40\u00b0)')])
ink_line(p, 413.8, [t_('W = 701.5 N, which is about 700 N.')])
note_line(p, 440.6, '(allow Fw \u2212 W \u2212 T = 0.)')

# ---- p23 / Q19(b)(ii) (3): minimum initial vertical acceleration ----
ink_line(p, 663.1, [t_('Mass of system = 702 N \u00f7 9.81 N kg'), sup('\u207b\u00b9'), t_(' = 71.6 kg')])
ink_line(p, 689.8, [t_('(960 N \u00d7 cos12\u00b0) \u2212 702 N = 71.6 kg \u00d7 a')])
ink_line(p, 716.6, [t_('a = 3.31 m s'), sup('\u207b\u00b2'), t_(', so a = 3.3 m s'), sup('\u207b\u00b2'), t_('.')])
note_line(p, 743.3, '(ecf from (b)(i). The show that value gives a = 3.3 m s\u207b\u00b2.)')
tail_write(p, 796.8, [t_('3.3 m s'), sup('\u207b\u00b2')], x=394)

# ---- p24 / Q19(c)(i) (3): show that v is about 10 m s-1 ----
p = 23
ink_line(p, 193.2, [t_('V = Av (in 1 second), and \u03c1 = m/V,')])
ink_line(p, 221.4, [t_('so v = 49.0 kg \u00f7 (1030 kg m'), sup('\u207b\u00b3'), t_(' \u00d7 4.60 \u00d7 10'), sup('\u207b\u00b3'), t_(' m'), sup('2'), t_(')')])
ink_line(p, 249.5, [t_('v = 10.34 m s'), sup('\u207b\u00b9'), t_(', which is about 10 m s'), sup('\u207b\u00b9'), t_('.')])

# ---- p24 / Q19(c)(ii) (4): minimum power of the pump ----
ink_line(p, 494.5, [t_('The minimum power of the pump = the gain in GPE of the water (in 1 second)')])
ink_line(p, 522.7, [t_('and the KE of the water (in 1 second).')])
ink_line(p, 550.9, [t_('P'), sub('min'), t_(' = (49.0 kg s'), sup('\u207b\u00b9'), t_(' \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 12.0 m) + (\u00bd \u00d7 49.0 kg s'), sup('\u207b\u00b9'), t_(' \u00d7 (10.3 m s'), sup('\u207b\u00b9'), t_(')'), sup('2'), t_(')')])
ink_line(p, 579.1, [t_('P'), sub('min'), t_(' = 8367.5 W, so about 8400 W.')])
note_line(p, 607.2, '(the show that value gives Pmin = 8200 W.)')
tail_write(p, 719.9, [t_('8400 W')], x=394)

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
import os
print('size', os.path.getsize(OUT))
if PROBLEMS:
    print('POSITIONING PROBLEMS')
    for pr in PROBLEMS:
        print('  ', pr)
else:
    print('positioning checks passed - every line fits the right boundary')
