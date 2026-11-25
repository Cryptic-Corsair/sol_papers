"""
WPH01/01 June 2017 - solved paper generator.
Layer: original vector QP pages (P48421A, Tuesday 23 May 2017) + LXGW WenKai
'ink' aligned to the printed answer rows.
  * answers copied from the Summer 2017 mark scheme (WPH01_01_msc_20170816)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers, alternatives,
    notes, box crosses and drawings (user's standing choice)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, with a
    short side note beside it
  * drawn ink where the paper asks for it:
      Q11(a)     rate of flow vs viscosity curve on the printed axes
      Q16(a)     scaled vector diagram on the printed graph paper
                 (16 N at 74 deg, 19 N at 7 deg, resultant 29.2 N at 37.3 deg)
      Q16(b)(i)  friction and weight arrows on the printed free-body diagram
Positioning safeguards (user asked for better positioning):
  * every line is width-asserted against the right boundary (no silent drift)
  * notes auto-wrap at word boundaries instead of overflowing
  * every answer line baseline is a surveyed printed dotted-row baseline
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2017-june-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2017-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 549.5                     # widest printed dotted row ends at 550.1

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P48421A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Tuesday 23 May 2017' in _all_qp
_ms = fitz.open('/home/z/my-project/work/sources/wph01-2017-june-ms.pdf')
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'Summer 2017' in _all_ms and 'WPH01' in _all_ms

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

def ink_line(pno, row_y, segs, size=11.5, x=42.5, tag=''):
    """Answer line anchored to a printed dotted row baseline."""
    check_width(x, W(segs, size), f'p{pno+1} y{round(row_y,1)} {tag}')
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)

def ink_at(pno, x, y, segs, size=11.5, tag=''):
    check_width(x, W(segs, size), f'p{pno+1} y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y, segs, size, INK)

def note_line(pno, row_y, text, x=42.5, size=9.5):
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

def mcq_mark(pno, bx, by, note_x, note_y, note):
    """Bold cross centred in the printed option box of the CORRECT option."""
    page = doc[pno]
    cx, cy = bx + 4.41, by + 4.41
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)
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
MARKS = {11: 4, 12: 6, 13: 4, 14: 7, 15: 11, 16: 10, 17: 11, 18: 17}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'C', 2: 'D', 3: 'C', 4: 'D', 5: 'B', 6: 'C', 7: 'A', 8: 'D', 9: 'C', 10: 'C'}
assert abs(1.5 / 0.030 - 50) < 1e-9                                   # MCQ 8
assert abs(15 / 2 - 7.5) < 1e-9 and abs(2 * 0.5 * 2 * 15 - 30) < 1e-9 # MCQ 5, MCQ 6
assert abs(0.11 / (0.5 * 3.5) - 0.0629) < 6e-5                        # Q12(b)
assert abs(4.2 * 1.52 - 6.38) < 0.005                                 # Q14(b)
assert abs(4.2 * 1.52 / 0.50 - 12.77) < 0.005 and abs(12.77 * 3.6 - 46) < 0.05
rx = 19 * math.cos(math.radians(7)) + 16 * math.cos(math.radians(74))
ry = 19 * math.sin(math.radians(7)) + 16 * math.sin(math.radians(74))
assert abs(math.hypot(rx, ry) - 29.2) < 0.05                          # Q16(a)
assert abs(math.degrees(math.atan2(ry, rx)) - 37.3) < 0.1
assert abs(45 * math.sin(math.radians(30)) - 22.5) < 1e-9             # Q16(b)(ii)
assert abs(4.0 * 9.81 - 39.24) < 0.01
assert abs(39.24 - 22.5 - 16.7) < 0.05 and round(16.7) == 17
assert abs(0.12 * 80 - 9.6) < 1e-9 and abs(80 + 9.6 - 89.6) < 1e-9    # Q17(b)(ii)
assert abs(660 * 0.70e-6 - 4.62e-4) < 1e-6                            # Q18(a)(i)
assert abs(4.62e-4 * 0.85e-3 - 3.93e-7) < 1e-9
assert abs(math.sqrt(2 * 3.93e-7 / 0.70e-6) - 1.06) < 0.005
assert abs(1.06 / 0.85e-3 - 1250) < 5                                 # Q18(a)(ii)
assert abs(1.2 * math.sin(math.radians(39)) - 0.755) < 5e-4           # Q18(b)
assert abs(0.755 / 9.81 - 0.0770) < 1e-4
assert abs(2 * 0.0770 - 0.154) < 1e-9
assert abs(1.2 * math.cos(math.radians(39)) - 0.933) < 5e-4
assert abs(0.154 * 0.933 - 0.144) < 1e-3
A = (60e-6) ** 2                                                       # Q18(c)(i)
assert abs(1.8e6 * A - 6.48e-3) < 1e-5
assert abs(0.5 * 6.48e-3 * 60e-6 - 1.94e-7) < 1e-9
assert abs((1.944e-7 * 2) / 0.80e-6 - 0.486) < 1e-3

# =====================================================================
# SECTION A - bold cross in the correct box + short side note
# answers from the mark scheme pages 6-7 (1C 2D 3C 4D 5B 6C 7A 8D 9C 10C)
# =====================================================================
MCQ = [
    # (page-idx, box_x, box_y, note_x, note_y, note)
    # note_y aligned to the printed option text baseline so the note sits
    # exactly level with its option row
    (1, 60.5, 242.4, 155, 251.2,
     'velocity, since velocity has both magnitude and direction.'),
    (1, 60.5, 422.4, 115, 431.0,
     'as upthrust is a force.'),
    (2, 64.9, 374.5, 115, 383.3,
     'Y is the elastic limit.'),
    (2, 64.9, 722.5, 195, 730.4,
     'as this is \u03a3F = ma.'),
    (3, 60.5, 386.4, 155, 394.5,
     'as this is the gradient of the graph.'),
    (3, 60.5, 566.4, 135, 574.8,
     'which is the magnitude of the area under each part of the graph added together.'),
    (4, 64.9, 278.4, 255, 287.1,
     'since R = Wcos\u03b8 and when \u03b8 increases cos\u03b8 decreases.'),
    (4, 64.9, 626.5, 155, 635.3,
     [t_('50 N m'), sup('\u207b\u00b9'), t_(' = 1.5 N / 0.030 m')]),
    (5, 60.5, 290.4, 62, 340.0,
     'since the horizontal velocity is constant.'),
    (6, 64.9, 446.5, 100, 454.6,
     'as it shows a constant acceleration for the constant resultant force.'),
]
for pno, bx, by, nx, ny, note in MCQ:
    mcq_mark(pno, bx, by, nx, ny, note)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p8 / Q11(a) (1): rate of flow against viscosity curve ----
p = 7
# printed axes box is (212.3, 188.6) to (426.3, 346.4); curve starts high on
# the left with a steep negative gradient and flattens off to the right,
# which is the mark scheme's 'curve of decreasing gradient' version
curve(doc[p], (218, 200), (240, 265), (330, 328), (417, 336))

# ---- p8 / Q11(b) (3): why the heart does more work ----
ink_line(p, 474.5, [t_('The viscosity increases as the temperature decreases (the blood becomes more viscous),')])
ink_line(p, 502.7, [t_('reducing the rate of flow,')])
ink_line(p, 530.9, [t_('so a greater force is required from the heart.')])

# ---- p9 / Q12(a) (4): catapult energy transfers ----
p = 8
ink_line(p, 316.1, [t_('Work is done by the rubber strip on the ball,')])
ink_line(p, 344.3, [t_('so the initial elastic (strain) energy of the strip')])
ink_line(p, 372.4, [t_('becomes kinetic energy of the ball,')])
ink_line(p, 400.6, [t_('and some of the PE becomes thermal energy in the strip.')])

# ---- p9 / Q12(b) (2): extension of the rubber strip ----
ink_line(p, 607.6, [t_('E'), sub('elastic'), t_(' = \u00bdF\u0394x so 0.11 J = \u00bd \u00d7 3.5 N \u00d7 \u0394x')])
ink_line(p, 635.8, [t_('\u0394x = 0.0629 m')])
tail_write(p, 720.3, [t_('6.3 \u00d7 10'), sup('\u207b\u00b2'), t_(' m')], x=366)

# ---- p10 / Q13 (4): the two balance readings ----
p = 9
ink_line(p, 487.0, [t_('There is a downward force on A in addition to the weight,')])
ink_line(p, 513.8, [t_('and an opposite upward force on B due to A,')])
ink_line(p, 540.5, [t_('so the reading for magnet A increases and the reading for magnet B decreases.')])
ink_line(p, 567.3, [t_('By Newton\u2019s third law the changes are equal.')])

# ---- p12 / Q14(a) (2): why the speed is an average ----
p = 11
ink_line(p, 305.0, [t_('The total distance is used,')])
ink_line(p, 333.2, [t_('and during the time interval the speed could vary.')])

# ---- p13 / Q14(b) (4): was the car speeding ----
p = 12
ink_line(p, 422.8, [t_('Number of markings crossed in 0.50 s = 4.2')])
ink_line(p, 450.9, [t_('so the distance travelled s = 4.2 \u00d7 1.52 m = 6.38 m')])
ink_line(p, 479.1, [t_('v = s/t = 6.38 m \u00f7 0.50 s = 12.77 m s'), sup('\u207b\u00b9')])
ink_line(p, 507.3, [t_('v = 12.77 m s'), sup('\u207b\u00b9'), t_(' \u00d7 3600 s / 1000 m = 46 km per hour,')])
ink_line(p, 535.5, [t_('so the car is not speeding (the speed limit is 50 km per hour).')])

# ---- p13 / Q14(c) (1): camera position error ----
ink_line(p, 704.3, [t_('Parallax error (in the distance travelled by the car).')])

# ---- p14 / Q15(a) (5): apparatus for terminal velocity ----
p = 13
ink_line(p, 412.8, [t_('Use a tall container containing oil (at least twice as high as wide),')])
ink_line(p, 441.0, [t_('with markers away from the top and the bottom.')])
ink_line(p, 469.2, [t_('Measure the distance between the markers using a metre rule,')])
ink_line(p, 497.3, [t_('and measure the time to fall between the markers using a stop watch.')])
ink_line(p, 525.5, [t_('Repeat the measurements.')])

# ---- p15 / Q15(b) (6): differences between the two graphs ----
p = 14
ink_line(p, 410.5, [t_('In a vacuum the graph is a straight line as the acceleration is constant (g = 9.8 m s'), sup('\u207b\u00b2'), t_('),')])
ink_line(p, 436.5, [t_('because the only force is the weight.')])
ink_line(p, 462.4, [t_('In oil the graph curves then becomes horizontal, there is also upthrust and drag,')])
ink_line(p, 488.3, [t_('as the speed increases the drag force increases,')])
ink_line(p, 514.2, [t_('so the resultant force becomes zero (U + D = W),')])
ink_line(p, 540.1, [t_('and the acceleration decreases until terminal velocity')])
ink_line(p, 566.0, [t_('is reached (the velocity becomes constant).')])
note_line(p, 591.9, '(do not accept gravity.)')

# ---- p16 / Q16(a) (4): scaled vector diagram on the graph paper ----
p = 15
# grid x 70 to 524.7, y 303.7 to 701.9, 5.67 pt per small square
# scale 1 N = 1 small square, origin on a grid intersection
OX, OY = 104.0, 689.2
S = 5.67
a7, a74 = math.radians(7), math.radians(74)
x19, y19 = OX + 19 * S * math.cos(a7), OY - 19 * S * math.sin(a7)
x16, y16 = OX + 16 * S * math.cos(a74), OY - 16 * S * math.sin(a74)
xr, yr = OX + rx * S, OY - ry * S
dashed(doc[p], (OX, OY), (OX + 136, OY))                     # horizontal reference
dashed(doc[p], (x19, y19), (xr, yr))                         # parallelogram sides
dashed(doc[p], (x16, y16), (xr, yr))
arrow(doc[p], OX, OY, x19, y19)                             # 19 N at 7 deg
arrow(doc[p], OX, OY, x16, y16)                             # 16 N at 74 deg
arrow(doc[p], OX, OY, xr, yr, head=9.0)                      # resultant
# angle arc from the horizontal to the resultant
for i in range(6):                                           # 0..37.3 deg in 6 steps
    aa = math.radians(i * 37.3 / 5)
    bb = math.radians((i + 1) * 37.3 / 5)
    doc[p].draw_line((OX + 30 * math.cos(aa), OY - 30 * math.sin(aa)),
                     (OX + 30 * math.cos(bb), OY - 30 * math.sin(bb)), color=INK, width=0.8)
ink_at(p, 148, 672, [t_('37.3\u00b0')], size=9.5)
ink_at(p, 195, 663, [t_('19 N')])
ink_at(p, 84, 652, [t_('16 N')])
ink_at(p, 242, 601, [t_('29.2 N')])
tail_write(p, 750.7, [t_('29.2 N')], x=440)
tail_write(p, 778.9, [t_('37.3\u00b0')], x=440)

# ---- p17 / Q16(b)(i) (2): complete the free-body diagram ----
p = 16
# printed dot centre (261.9, 365.0); normal contact force arrow (up) and the
# 45 N arrow are already printed, so add friction (left) and weight (down)
arrow(doc[p], 261.9, 365.0, 208.0, 365.0)
arrow(doc[p], 261.9, 365.0, 261.9, 428.0)
ink_at(p, 212, 352, [t_('Friction')])
ink_at(p, 272, 424, [t_('Weight')])

# ---- p17 / Q16(b)(ii) (4): normal contact force ----
ink_line(p, 556.9, [t_('(Tv =) 45 sin 30\u00b0 = 22.5 N')])
ink_line(p, 583.7, [t_('W = mg = 4.0 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' = 39.2 N')])
ink_line(p, 610.4, [t_('N = W \u2212 Tv = 39.2 N \u2212 22.5 N')])
ink_line(p, 637.2, [t_('= 16.7 N')])
tail_write(p, 744.2, [t_('17 N')], x=354)

# ---- p18 / Q17(a) (2): property of the aluminium alloy ----
p = 17
ink_line(p, 390.0, [t_('Malleable. It will undergo a large amount of')])
ink_line(p, 418.1, [t_('plastic deformation under compression.')])

# ---- p19 / Q17(b)(i) (3): yield point and tensile strength ----
p = 18
ink_line(p, 105.2, [t_('the point at/beyond which there will be a large increase in extension')], x=100)
ink_line(p, 133.4, [t_('for little or no increase in the applied stress.')])
ink_line(p, 217.9, [t_('the stress at which the material will break,')], x=122)
ink_line(p, 246.1, [t_('or the maximum stress before fracture,')])
ink_line(p, 274.2, [t_('when the material is under tension (being stretched).')])

# ---- p19 / Q17(b)(ii) (3): length at fracture ----
ink_line(p, 391.9, [t_('strain = \u0394x/x so 0.12 = \u0394x \u00f7 80 cm')])
ink_line(p, 420.1, [t_('\u0394x = 9.6 cm')])
ink_line(p, 448.2, [t_('Length at fracture = 80 cm + 9.6 cm = 89.6 cm')])
tail_write(p, 532.8, [t_('0.90 m')], x=354)

# ---- p19 / Q17(c) (3): aluminium frame for racing ----
ink_line(p, 639.1, [t_('The mass of the aluminium is lower than for a steel frame,')])
ink_line(p, 667.3, [t_('so for the same force from the cyclist the acceleration is greater,')])
ink_line(p, 695.4, [t_('and for the same kinetic energy the speed is greater.')])

# ---- p21 / Q18(a)(i) (4): show that v is about 1 m s-1 ----
p = 20
ink_line(p, 293.7, [t_('Power supplied by body = (660 W kg'), sup('\u207b\u00b9'), t_(') \u00d7 (0.70 \u00d7 10'), sup('\u207b\u2076'), t_(' kg) = 4.62 \u00d7 10'), sup('\u207b\u2074'), t_(' W')])
ink_line(p, 321.9, [t_('Energy transferred = (4.62 \u00d7 10'), sup('\u207b\u2074'), t_(' W) \u00d7 (0.85 \u00d7 10'), sup('\u207b\u00b3'), t_(' s) = 3.93 \u00d7 10'), sup('\u207b\u2077'), t_(' J')])
ink_line(p, 350.0, [t_('E'), sub('k'), t_(' = \u00bdmv\u00b2 so 3.93 \u00d7 10'), sup('\u207b\u2077'), t_(' J = \u00bd \u00d7 (0.70 \u00d7 10'), sup('\u207b\u2076'), t_(' kg) \u00d7 v\u00b2')])
ink_line(p, 378.2, [t_('v = 1.06 m s'), sup('\u207b\u00b9'), t_(', which is about 1 m s'), sup('\u207b\u00b9'), t_('.')])

# ---- p21 / Q18(a)(ii) (2): average acceleration ----
ink_line(p, 561.3, [t_('a = (v \u2212 u)/t = (1.06 m s'), sup('\u207b\u00b9'), t_(' \u2212 0) \u00f7 (0.85 \u00d7 10'), sup('\u207b\u00b3'), t_(' s)')])
ink_line(p, 589.4, [t_('a = 1250 m s'), sup('\u207b\u00b2')])
note_line(p, 617.6, '(accept 1200 or 1300 m s\u207b\u00b2, ecf v or the show that value.)')
tail_write(p, 730.3, [t_('1250 m s'), sup('\u207b\u00b2')], x=354)

# ---- p22 / Q18(b) (4): horizontal distance of the jump ----
p = 21
ink_line(p, 150.8, [t_('uv = (1.2 m s'), sup('\u207b\u00b9'), t_(') \u00d7 sin 39\u00b0 = 0.755 m s'), sup('\u207b\u00b9')])
ink_line(p, 179.0, [t_('t = 0.755 m s'), sup('\u207b\u00b9'), t_(' \u00f7 9.81 m s'), sup('\u207b\u00b2'), t_(' = 0.0770 s')])
ink_line(p, 207.2, [t_('time for jump = 2 \u00d7 0.0770 s = 0.154 s')])
ink_line(p, 235.4, [t_('uh = (1.2 m s'), sup('\u207b\u00b9'), t_(') \u00d7 cos 39\u00b0 = 0.933 m s'), sup('\u207b\u00b9')])
ink_line(p, 263.5, [t_('horizontal distance = 0.154 s \u00d7 0.933 m s'), sup('\u207b\u00b9'), t_(' = 0.144 m')])
tail_write(p, 376.2, [t_('0.14 m')], x=426)

# ---- p23 / Q18(c)(i) (5): percentage of energy from the pads ----
p = 22
ink_line(p, 188.8, [t_('\u03c3 = E\u03b5 = (1.8 \u00d7 10'), sup('\u2076'), t_(' Pa) \u00d7 1.0 = 1.8 \u00d7 10'), sup('\u2076'), t_(' Pa')])
ink_line(p, 217.0, [t_('F = \u03c3A = (1.8 \u00d7 10'), sup('\u2076'), t_(' Pa) \u00d7 (60 \u00d7 10'), sup('\u207b\u2076'), t_(' m)'), sup('2'), t_(' = 6.48 \u00d7 10'), sup('\u207b\u00b3'), t_(' N')])
ink_line(p, 245.2, [t_('E'), sub('el'), t_(' = \u00bd \u00d7 (6.48 \u00d7 10'), sup('\u207b\u00b3'), t_(' N) \u00d7 (60 \u00d7 10'), sup('\u207b\u2076'), t_(' m) = 1.94 \u00d7 10'), sup('\u207b\u2077'), t_(' J')])
ink_line(p, 273.3, [t_('energy from the pads = 1.94 \u00d7 10'), sup('\u207b\u2077'), t_(' J \u00d7 2 = 3.88 \u00d7 10'), sup('\u207b\u2077'), t_(' J')])
ink_line(p, 301.5, [t_('percentage = (3.88 \u00d7 10'), sup('\u207b\u2077'), t_(' J \u00f7 0.80 \u00d7 10'), sup('\u207b\u2076'), t_(' J) \u00d7 100 = 48.6 %')])
tail_write(p, 470.5, [t_('48.6 %')], x=352)

# ---- p23 / Q18(c)(ii) (2): properties of resilin ----
ink_line(p, 540.9, [t_('Elastic (a high elastic limit),')])
ink_line(p, 569.1, [t_('and low stiffness (a low Young modulus).')])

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
