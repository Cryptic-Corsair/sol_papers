"""
GCE 6PH01/01 June 2016 (P46646A) - solved paper generator.

Layer: the official Pearson question paper the user supplied
(upload/Questionpaper-Unit1(6PH01)-June2016.pdf, 24 pages, P46646A)
plus an LXGW WenKai ink layer aligned to the printed answer rows.
  * answers copied from the official Summer 2016 mark scheme
    (Mark Scheme (Results) Summer 2016, 6PH01 Paper 01, 46646_MS)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers,
    alternatives, notes, box crosses and drawings (user's standing choice)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option,
    with a short side note at x=414
  * drawn ink where the paper asks for it
      Q13(c)      straight line from the origin, steeper than the printed
                  initial straight part, on the printed stress-strain axes
      Q14(a)      completed vector triangle on the printed grid (12 N at
                  35 deg to the vertical, 16 N head to tail, resultant)
      Q15(a)      free-body force diagram on the printed dot A (two T
                  arrows along the beams, W down, two horizontal arrows
                  labelled tension)
      Q17(a)(ii)  second trajectory from the same launch point, greater
                  maximum height and greater range
      Q18(a)(i)   velocity-time sketch on the printed axes (constant
                  acceleration, decreasing acceleration, constant velocity)
      Q18(c)      laminar flow lines either side of the printed raindrop
                  with turbulence eddies at the top
Positioning safeguards
  * every line is width-asserted against the right boundary (no silent drift)
  * answers start exactly on the printed dotted rows surveyed from this PDF
  * notes auto-wrap at word boundaries instead of overflowing
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/6ph01-2016-june-qp.pdf'
MS = '/home/z/my-project/work/sources/6ph01-2016-june-ms.pdf'
OUT = '/home/z/my-project/download/6ph01-2016-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 551.0                     # printed dotted rows end at 550.1

# ---------- page-box normalisation ------------------------------------------
# The official file has CropBox [0 -28.35 651.97 870.24] around a MediaBox
# [28.35 28.35 623.62 870.24], which makes insert_text land (28.35, 28.35)
# off the coordinates get_text reports. Aligning all boxes to the MediaBox
# removes the shift (A4 page, same treatment as the other solved papers).
for _pg in doc:
    _x = _pg.xref
    doc.xref_set_key(_x, 'CropBox', '[28.3467 28.3466 623.622 870.236]')
    doc.xref_set_key(_x, 'BleedBox', '[28.3467 28.3466 623.622 870.236]')

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P46646A' in _all_qp and '6PH01/01' in _all_qp
assert 'Tuesday 24 May 2016' in _all_qp
_ms_doc = fitz.open(MS)
_all_ms = ''.join(p.get_text() for p in _ms_doc)
assert 'Summer 2016' in _all_ms and '6PH01' in _all_ms
assert 'Physics on the Go' in _all_ms

# =====================================================================
# positioning safeguards
# =====================================================================
PROBLEMS = []

def check_width(w, tag):
    if w > RIGHT:
        PROBLEMS.append(f'{tag} overflows right edge x={round(w, 1)}')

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

def ink_line(pno, row_y, segs, size=11.5, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline."""
    check_width(W(segs, size) + x, f'p{pno+1} y{round(row_y,1)} {tag}')
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)

def ink_at(pno, x, y, segs, size=11.5, tag=''):
    check_width(W(segs, size) + x, f'p{pno+1} y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y, segs, size, INK)

def note_line(pno, row_y, text, x=45, size=9.5):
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
            check_width(R.text_length(line, size) + x, f'p{pno+1} note y{round(y,1)}')
            doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
            y += gap
            line = wd
        else:
            line = trial
    if line:
        check_width(R.text_length(line, size) + x, f'p{pno+1} note y{round(y,1)}')
        doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def tail_write(pno, y, segs, x=438, tag=''):
    """Write the final value on the printed dotted tail after a 'Label =' stem."""
    check_width(W(segs, 11.5) + x, f'p{pno+1} tail y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y - 1.8, segs, 11.5, INK)

def mcq_mark(pno, bx, by):
    """Bold cross centred in the printed option box of the CORRECT option."""
    page = doc[pno]
    cx, cy = bx + 4.41, by + 4.41
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)

def arrow(page, x0, y0, x1, y1, head=7.0, width=1.5):
    """Solid shaft plus open V arrowhead at the (x1,y1) end."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    page.draw_line((x0, y0), (bx, by), color=INK, width=width)
    left = (bx - uy * head * 0.55, by + ux * head * 0.55)
    right = (bx + uy * head * 0.55, by - ux * head * 0.55)
    page.draw_line(left, (x1, y1), color=INK, width=width)
    page.draw_line(right, (x1, y1), color=INK, width=width)

def polyline(page, pts, width=1.3):
    page.draw_polyline(pts, color=INK, width=width, closePath=False)

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def root(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 3, 12: 6, 13: 7, 14: 5, 15: 5, 16: 8, 17: 9, 18: 13, 19: 14}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'B', 2: 'C', 3: 'D', 4: 'D', 5: 'A', 6: 'B', 7: 'C', 8: 'D', 9: 'B', 10: 'A'}
assert abs(35 * 0.45 - 15.75) < 1e-9                                  # Q12(a)
assert abs(9.81 / 6 - 1.635) < 1e-9                                   # Q12(a)
assert abs(15.75 * 1.635 - 25.7513) < 1e-3                            # Q12(a) 25.8 -> 26 N
R14 = math.sqrt(12 ** 2 + 16 ** 2 + 2 * 12 * 16 * math.cos(math.radians(125)))
A14 = math.degrees(math.atan2(12 * math.sin(math.radians(125)), 16 + 12 * math.cos(math.radians(125))))
assert abs(R14 - 13.41) < 0.02 and 13 <= R14 <= 14                     # Q14(a)
assert abs(A14 - 47.14) < 0.05 and 47 <= A14 <= 48                     # Q14(a)
th = 35 * math.sin(math.radians(26)) / 9.81                            # Q17(a)(i)
assert abs(th - 1.56) < 0.01
s17 = 35 * math.cos(math.radians(26)) * 2 * th
assert 98 <= s17 <= 101 and abs(s17 - 98.1) < 0.5                      # Q17(a)(i)
assert abs(1100 / (2.6 * 60) - 7.0513) < 1e-3                          # Q18(b)(i)
r2 = (9 * 1.8e-5 * 7.1) / (2 * 1.0e3 * 9.81)                           # Q18(b)(ii)
assert abs(r2 - 5.862e-8) < 1e-10 and abs(math.sqrt(r2) - 2.421e-4) < 1e-7
assert abs(3.6e3 / 10.2e-2 - 35294) < 1 and 3.5e4 <= 3.6e3 / 10.2e-2 <= 3.6e4   # Q19(a)
W19 = 0.5 * 3.2e3 * 9e-2 - 0.5 * 1.05e3 * 3e-2                         # Q19(b)(i)
assert abs(W19 - 128.25) < 1e-9 and 126 <= W19 <= 128.5
assert abs(35 * 9.81 * 0.06 - 20.601) < 1e-3                           # Q19(b)(iii)
v19 = math.sqrt(2 * 107 / 35)
assert abs(v19 - 2.473) < 0.01 and round(v19, 1) == 2.5                # Q19(b)(iii)
assert abs(650 * 9.81 * 140 / 25 - 35708.4) < 1                        # MCQ 7
assert abs(math.sqrt(6 ** 2 + 6 ** 2) - math.sqrt(72)) < 1e-9          # MCQ 8

# =====================================================================
# SECTION A - bold cross in the correct box + short side note at x=414
# answers from the mark scheme (1B 2C 3D 4D 5A 6B 7C 8D 9B 10A)
# =====================================================================
mcq_mark(1, 60.5, 254.4)                       # Q1  B  act on different objects
note_at(1, 414, 244.0,
        'the two forces of the pair act on the two different objects, equal in size and opposite in direction.')
mcq_mark(1, 60.5, 482.4)                       # Q2  C  malleable
note_at(1, 414, 472.0,
        'a malleable material can be hammered or pressed into a new shape, which is what the dent shows.')
mcq_mark(2, 64.9, 362.5)                       # Q3  D
note_at(2, 414, 352.0,
        'the gradient is the velocity, which reverses at the bounce and is zero once the ball is caught.')
mcq_mark(2, 64.9, 578.5)                       # Q4  D  their velocity
note_at(2, 414, 552.0,
        'in a vacuum both have the same acceleration g, so the same velocity, but their masses differ.')
mcq_mark(3, 60.5, 110.4)                       # Q5  A
note_at(3, 414, 100.0,
        'the resultant force is what produces the acceleration, so F = ma = 5.0 × 0.90.')
mcq_mark(3, 175.7, 314.4)                      # Q6  B
note_at(3, 430, 304.0,
        'a newton is kg m s⁻² and a joule is a newton metre, so the work done is kg m² s⁻².')
mcq_mark(3, 60.5, 542.4)                       # Q7  C  40000 W
note_at(3, 414, 532.0,
        'P = mgh ÷ t = 650 kg × 9.81 N kg⁻¹ × 140 m ÷ 25 s = 3.6 × 10⁴ W, so 40000 W.')
mcq_mark(3, 60.5, 746.5)                       # Q8  D  sqrt 72
note_at(3, 414, 736.0,
        'the total displacement is √(6² + 6²) = √72 km.')
mcq_mark(4, 64.9, 326.4)                       # Q9  B
note_at(4, 414, 316.0,
        'the box moves at constant speed, so the resultant is zero and the friction balances TP cosθ + TQ cos2θ.')
mcq_mark(4, 64.9, 482.5)                       # Q10 A
note_at(4, 414, 472.0,
        'only the component of TP along the direction of motion does work, so 85 × cos 25° × 15.')

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p6 / Q11 (3): why the table tennis ball rises ----
p = 5
ink_line(p, 207.0, [t_('When the ball is submerged there is an upthrust on it, equal to the')])
ink_line(p, 235.2, [t_('weight of the water displaced, and the ball is less dense than the water.')])
ink_line(p, 263.3, [t_('The upthrust is greater than the weight of the ball (+ drag), so there is')])
ink_line(p, 291.5, [t_('an upwards resultant force on the ball.')])
ink_line(p, 319.7, [t_('The resultant force creates an upwards acceleration, so the ball rises.')])

# ---- p7 / Q12 (6): Apollo spring balance ----
p = 6
ink_line(p, 385.4, [t_('m = 35 lb × 0.45 kg = 15.75 kg')])
ink_line(p, 413.6, [t_('g on the Moon = 9.81 N kg'), sup('\u22121'), t_(' ÷ 6 = 1.635 N kg'), sup('\u22121'),
                    t_(', and W = mg')])
ink_line(p, 441.8, [t_('W = 15.75 kg × 1.635 N kg'), sup('\u22121'), t_(' = 25.8 N')])
tail_write(p, 470.0, [t_('26 N')])
ink_line(p, 572.8, [t_('Divide the readings by six, because the weight on Earth is six times greater.')])
ink_line(p, 675.7, [t_('The spring used on Earth has to be stiffer, or have a greater spring')])
ink_line(p, 703.8, [t_('constant, to give the same extension for the same mass on Earth.')])

# ---- p8 / Q13 (7): stress-strain behaviour ----
p = 7
ink_line(p, 347.6, [t_('The initial straight region shows the wire obeying Hooke\u2019s law, so the stress is')])
ink_line(p, 375.8, [t_('proportional to the strain, and it returns to its original shape when unloaded.')])
ink_line(p, 404.0, [t_('Beyond that the graph curves, so the wire deforms plastically and does not')])
ink_line(p, 432.1, [t_('return to its original shape when the force is removed.')])
ink_line(p, 460.3, [t_('The large flat region shows the material is ductile, giving a large strain for')])
ink_line(p, 488.5, [t_('little or no increase in applied stress.')])
ink_line(p, 558.8, [t_('The Young modulus is the gradient of the initial linear region of the')])
ink_line(p, 587.0, [t_('graph, up to the limit of proportionality, so calculate that gradient.')])
# (c) sketch on the printed axes - straight line from the origin, steeper
# than the printed curve (its initial tangent, from the path data, is 3.0)
doc[p].draw_line((171.15, 241.62), (211.1, 90.0), color=INK, width=1.4)
note_at(p, 440, 130.0,
        '(a straight line from the origin, steeper than the initial straight part of the printed graph)')

# ---- p9 / Q14 (5): vector triangle on the printed grid ----
p = 8
O = (249.4, 433.7)                 # tail of the printed 16 N vector (14.175 pt per N)
A12 = (249.4 - 170.1 * math.cos(math.radians(55)), 433.7 - 170.1 * math.sin(math.radians(55)))
B16 = (A12[0] + 226.8, A12[1])
arrow(doc[p], O[0], O[1], A12[0], A12[1])                 # 12 N at 35 deg to the vertical
arrow(doc[p], A12[0], A12[1], B16[0], B16[1])             # 16 N head to tail
arrow(doc[p], O[0], O[1], B16[0], B16[1])                 # resultant
ink_at(p, 163, 372.0, [t_('12 N')], size=9.5)
ink_at(p, 324, 376.0, [t_('R')], size=9.5)
tail_write(p, 681.9, [t_('13.4 N')])
tail_write(p, 710.1, [t_('47\u00b0')])
note_at(p, 45, 648.0,
        '(the completed vector triangle, with the resultant 13.4 N at 47° to the 16 N force, and all three arrows in the correct direction)')

# ---- p10 / Q14(b) (2): vector quantity ----
p = 9
ink_line(p, 136.8, [t_('A vector quantity has both magnitude (size) and direction.')])
ink_line(p, 263.5, [t_('Two further examples are velocity and acceleration.')])

# ---- p11 / Q15 (5): truss bridge ----
p = 10
D = (297.65, 510.15)               # printed point A dot for the free-body diagram
arrow(doc[p], D[0], D[1], 273.3, 460.9)                   # T up the left beam
arrow(doc[p], D[0], D[1], 322.0, 460.9)                   # T up the right beam
arrow(doc[p], D[0], D[1], 297.65, 567.2)                  # W down
arrow(doc[p], D[0], D[1], 261.7, 510.2)                   # horizontal, left
arrow(doc[p], D[0], D[1], 333.7, 510.2)                   # horizontal, right
ink_at(p, 262, 466.0, [t_('T')], size=9.5)
ink_at(p, 325, 466.0, [t_('T')], size=9.5)
ink_at(p, 302, 563.0, [t_('W')], size=9.5)
ink_at(p, 210, 504.0, [t_('tension')], size=9.5)
ink_at(p, 350, 504.0, [t_('tension')], size=9.5)
note_at(p, 45, 588.0,
        '(the T arrows are the tensions along the beams, the horizontal arrows are labelled tension or compression, all lines touch the dot, and the weight may be two separate arrows)')
ink_line(p, 662.7, [t_('The diagonal beams create an upward, vertical force,')])
ink_line(p, 690.9, [t_('so the beams support and share the load, which prevents the bridge from')])
ink_line(p, 719.0, [t_('sagging and reduces the tension and compression in the horizontal section.')])

# ---- p12 / Q16 (a)(b) (4): viscosity ----
p = 11
ink_line(p, 277.2, [t_('Viscosity is the resistance of a fluid to flow.')])
ink_line(p, 591.6, [t_('The rate of flow is inversely proportional to the viscosity, so a more')])
ink_line(p, 619.8, [t_('viscous paint flows out more slowly, and the time to empty the cup is')])
ink_line(p, 648.0, [t_('proportional to the viscosity, so the measured time gives the viscosity.')])
ink_line(p, 754.3, [t_('The temperature was lower on the second day,')])
ink_line(p, 782.5, [t_('and the time is greater when the temperature is lower.')])

# ---- p13 / Q16(c) (4): two errors with outcomes ----
p = 12
ink_at(p, 82, 149.0, [t_('Reaction time when starting and stopping the timing,')])
ink_line(p, 179.0, [t_('and the measured time is greater than the actual time.')])
ink_at(p, 82, 261.7, [t_('The initial paint level in the cup could be above or below the fixed')])
ink_line(p, 291.7, [t_('level, and the time to drain would be greater or less as a result.')])

# ---- p14 / Q17(a)(i) (4): horizontal distance for the golf ball ----
p = 13
ink_line(p, 453.4, [t_('The vertical component of the initial velocity = 35 m s'), sup('\u22121'),
                    t_(' × sin 26° = 15.3 m s'), sup('\u22121')])
ink_line(p, 481.6, [t_('At the highest point the vertical velocity is zero, so the time to the top')])
ink_line(p, 509.8, [t_('= 15.3 ÷ 9.81 = 1.56 s, and the total time of flight = 3.12 s')])
ink_line(p, 538.0, [t_('s = 35 m s'), sup('\u22121'), t_(' × cos 26° × 3.12 s = 98.1 m')])
note_line(p, 566.2, '(any total horizontal distance from 98 m to 101 m scores the mark)')
tail_write(p, 678.8, [t_('98 m')])

# ---- p15 / Q17(a)(ii) (1): trajectory at 42 deg ----
# printed path from (178.8, 162.3), apex (306.9, 117.2), landing (381.7, 162.3)
# the 42 deg path has a greater maximum height and a greater range
p = 14
x0, g0, x1 = 178.8, 162.3, 435.0
xm, ym = (x0 + x1) / 2, 78.0
pts = []
for i in range(29):
    xx = x0 + (x1 - x0) * i / 28
    yy = ym + (g0 - ym) * ((xx - xm) / ((x1 - x0) / 2)) ** 2
    pts.append((xx, yy))
polyline(doc[p], pts, width=1.3)
note_at(p, 448, 100.0,
        '(a greater maximum height and a greater range than the printed path)')

# ---- p15 / Q17(b) (4): air resistance and the upwards force ----
ink_at(p, 113, 343.6, [t_('acts opposite to the motion, so there is an unbalanced horizontal force,')])
ink_line(p, 373.6, [t_('the horizontal velocity decreases, and the time of flight decreases,')])
ink_line(p, 401.7, [t_('so the horizontal distance travelled is decreased.')])
ink_at(p, 118, 456.3, [t_('increases the time of flight, because the deceleration of the ball as it')])
ink_line(p, 486.3, [t_('rises is decreased, so the horizontal distance travelled is increased.')])

# ---- p16 / Q18(a) (6): terminal velocity ----
p = 15
# (a)(i) sketch on the printed axes (origin (253.9, 252.9))
pts = [(254.0, 252.9)]
for i in range(1, 13):                       # straight, constant gradient
    xx = 254.0 + (300.0 - 254.0) * i / 12
    yy = 252.9 - 46.0 * (xx - 254.0) / 46.0
    pts.append((xx, yy))
for i in range(1, 13):                       # easing off, decreasing gradient
    tt = i / 12
    xx = 300.0 + 48.0 * tt
    yy = 207.0 - 24.0 * (2 * tt - tt * tt)
    pts.append((xx, yy))
pts.append((400.0, 183.0))                   # constant velocity
polyline(doc[p], pts, width=1.4)
note_at(p, 412, 178.0,
        '(constant acceleration at first, then the acceleration decreases, then the velocity is constant)')
ink_line(p, 337.6, [t_('As the raindrop gets faster, the drag on it increases with speed,')])
ink_line(p, 365.7, [t_('and when the drag = weight (− upthrust) there is no resultant force,')])
ink_line(p, 393.9, [t_('so there is no further acceleration, which is terminal velocity.')])
ink_line(p, 562.8, [t_('The density of air is negligible compared with the density of water, so the mass')])
ink_line(p, 591.0, [t_('of air displaced is tiny compared with the mass of the raindrop.')])
ink_line(p, 699.3, [t_('At terminal velocity the speed is constant, so v = s/t')])
ink_line(p, 727.5, [t_('v = 1100 m ÷ (2.6 × 60 s) = 7.05 m s'), sup('\u22121')])
tail_write(p, 783.8, [t_('7.1 m s'), sup('\u22121')])

# ---- p17 / Q18(b)(ii) (3): radius from Stokes' law ----
p = 16
ink_line(p, 164.8, [t_('At terminal velocity the weight = drag, so ρVg = 6πrηv, with V = '),
                    fr([t_('4')], [t_('3')]), t_(' πr'), sup('3')])
ink_line(p, 193.0, [t_('so ('), fr([t_('4')], [t_('3')]), t_(' × π × r'), sup('3'),
                    t_(' × 1.0 × 10'), sup('3'), t_(' kg m'), sup('\u22123'),
                    t_(' × 9.81 N kg'), sup('\u22121'), t_(')')])
ink_line(p, 221.2, [t_('= 6 × π × r × 1.8 × 10'), sup('\u22125'), t_(' Pa s × 7.1 m s'), sup('\u22121')])
ink_line(p, 249.4, [t_('r'), sup('2'), t_(' = (9 × 1.8 × 10'), sup('\u22125'), t_(' × 7.1) ÷ (2 × 1.0 × 10'),
                    sup('3'), t_(' × 9.81) = 5.9 × 10'), sup('\u22128'), t_(' m'), sup('2')])
ink_line(p, 277.5, [t_('r = 2.42 × 10'), sup('\u22124'), t_(' m')])
note_line(p, 305.7, '(ecf from (b)(i) for the terminal velocity)')
tail_write(p, 333.9, [t_('2.4 × 10'), sup('\u22124'), t_(' m')])
# (c) laminar flow lines either side of the printed drop, eddies at the top
L1 = [(205, 655), (191, 632), (183, 606), (184, 578), (192, 550), (204, 527), (220, 510), (238, 500), (252, 495)]
L2 = [(228, 660), (214, 636), (205, 608), (202, 580), (204, 552), (212, 526), (224, 504), (236, 492), (246, 487)]
R1 = [(348, 660), (362, 636), (372, 608), (378, 580), (377, 552), (368, 526), (356, 504), (344, 492), (334, 487)]
R2 = [(370, 652), (384, 628), (392, 600), (393, 572), (387, 546), (375, 524), (360, 507), (346, 497), (336, 493)]
polyline(doc[p], L1, width=1.1)
polyline(doc[p], L2, width=1.1)
polyline(doc[p], R1, width=1.1)
polyline(doc[p], R2, width=1.1)
doc[p].draw_circle((283, 524), 9, color=INK, width=1.1)
doc[p].draw_circle((314, 520), 7, color=INK, width=1.1)
note_at(p, 405, 580.0,
        '(laminar flow lines around the main body of the drop, with some turbulence at the top)')

# ---- p18 / Q19(a) (2): spring constant from the graph ----
p = 17
ink_line(p, 475.3, [t_('The spring constant is the gradient of the force-compression graph,')])
ink_line(p, 503.5, [t_('k = 3.6 × 10'), sup('3'), t_(' N ÷ 10.2 × 10'), sup('\u22122'),
                    t_(' m = 3.53 × 10'), sup('4'), t_(' N m'), sup('\u22121')])
tail_write(p, 588.0, [t_('3.53 × 10'), sup('4'), t_(' N m'), sup('\u22121')])

# ---- p19 / Q19(b)(i) (3): work done about 130 J ----
p = 18
ink_line(p, 380.8, [t_('The work done by the child is the area under the graph between')])
ink_line(p, 408.9, [t_('3 cm and 9 cm, so Work done = (½ × 3.2 × 10'), sup('3'),
                    t_(' N × 9 × 10'), sup('\u22122'), t_(' m)')])
ink_line(p, 437.1, [t_('− (½ × 1.05 × 10'), sup('3'), t_(' N × 3 × 10'), sup('\u22122'),
                    t_(' m) = 144 J − 15.75 J = 128 J,')])
ink_line(p, 465.3, [t_('which is about 130 J.')])
note_line(p, 493.5, '(a final value in the range 126 J to 128 J scores the mark)')

# ---- p19 / Q19(b)(ii) (2): energy transfers ----
ink_line(p, 615.8, [t_('Elastic potential energy is transferred to kinetic energy')])
ink_line(p, 644.0, [t_('and to gravitational potential energy.')])
note_line(p, 672.1, '(accept EPE, Eel, GPE, Egrav, KE, Ek)')

# ---- p20 / Q19(b)(iii) (4): maximum speed ----
p = 19
ink_line(p, 150.8, [t_('E'), sub('grav'), t_(' = mgh = 35 kg × 9.81 N kg'), sup('\u22121'),
                    t_(' × 0.06 m = 20.6 J')])
ink_line(p, 179.0, [t_('The work done by the child on the spring = E'), sub('grav'),
                    t_(' + E'), sub('k'), t_(', so')])
ink_line(p, 207.2, [t_('E'), sub('k'), t_(' = 128 J − 20.6 J = 107 J')])
ink_line(p, 235.4, [t_('E'), sub('k'), t_(' = ½ m v'), sup('2'), t_(', so v = '),
                    root('2 × 107 J ÷ 35 kg')])
ink_line(p, 263.5, [t_('v = 2.5 m s'), sup('\u22121')])
note_line(p, 291.7, '(ecf from (b)(i))')
tail_write(p, 404.4, [t_('2.5 m s'), sup('\u22121')])

# ---- p21 / Q19(c) (3): Newton's laws and the rise ----
p = 20
ink_line(p, 150.8, [t_('The pogo stick pushes down on the ground, so by Newton\u2019s third law the')])
ink_line(p, 179.0, [t_('ground exerts an upwards force on the pogo stick.')])
ink_line(p, 207.2, [t_('The upwards force on the pogo stick is greater than its weight, so there')])
ink_line(p, 235.4, [t_('is an unbalanced upwards force on the pogo stick.')])
ink_line(p, 263.5, [t_('By Newton\u2019s first and second laws the pogo stick accelerates upwards.')])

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
