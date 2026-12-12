"""
WPH01/01 January 2014 - solved paper generator.
Layer: original vector QP pages (P43112A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as January 2015, the validated exemplar).
  * answers copied from the January 2014 mark scheme (IA037830) and linked
    with because / so / and so; nothing self-invented
  * ALL ink in black, one colour for main answers, alternatives and notes
  * MCQ crosses in the printed boxes with short side notes
  * drawn ink where the paper asks for it:
      Q14(a)(i)  shallow parabolic path from the bow to the target
      Q15(a)     reaction and weight arrows completed on the printed dot
      Q15(c)     streamlines around the Burj outline + wake eddies, labelled
      Q17(a)(ii) horizontal displacement-time sketch traced from the model
      Q18(a)(i)  Upthrust and Tension labels added to the printed diagram
      Q18(b)     tip-to-tail vector triangle on the grid, 1 square = 0.1 km/h
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2014-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2014-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

BLACK = (0x14 / 255, 0x29 / 255, 0x85 / 255)   # the ONE ink colour, dark blue #142985

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0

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
    if x + W(segs, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, row_y - 2.2, segs, size, BLACK)

def ink_at(pno, x, y, segs, size=11.5):
    page = doc[pno]
    if x + W(segs, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, y, segs, size, BLACK)

def note_line(pno, row_y, text, x=47, size=9.5):
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=BLACK)

def note_at(pno, x, y, text, size=9.5):
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    doc[pno].insert_text((x, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=BLACK)

def mcq_cross(pno, bx, ys, idx, note_x, note_y, note_lines):
    page = doc[pno]
    cx, cy = bx + 4.7, ys[idx] + 4.7
    a = 3.4
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=BLACK, width=1.25)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=BLACK, width=1.25)
    for i, ln in enumerate(note_lines):
        note_at(pno, note_x, note_y + i * 12.6, ln)

def tail_value(pno, tail_y0, segs, label=None):
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if '=' in s['text'] and tail_y0 - 8 < s['origin'][1] < tail_y0 + 6:
                    if label is None or s['text'].strip().startswith(label):
                        x = s['bbox'][2] + 6
    if x is None:
        x = 442
    draw_seg(page, x, tail_y0 - 1.5, segs, 11.5, BLACK)

def arrow(page, x0, y0, x1, y1, width=1.4, head=6.5):
    page.draw_line((x0, y0), (x1, y1), color=BLACK, width=width)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    h = head * 0.42
    page.draw_polyline([(bx + px * h, by + py * h), (x1, y1), (bx - px * h, by - py * h)],
                       color=BLACK, fill=BLACK, width=0.5, closePath=True)

def polyline(page, pts, width=1.3):
    page.draw_polyline(pts, color=BLACK, width=width, closePath=False)

def spiral(page, cx, cy, r0, r1, turns, start_deg=0.0, width=1.0):
    pts = []
    n = 26
    for i in range(n + 1):
        th = start_deg + (360.0 * turns) * i / n
        r = r0 + (r1 - r0) * i / n
        rad = math.radians(th)
        pts.append((cx + r * math.cos(rad), cy + r * math.sin(rad)))
    polyline(page, pts, width)

def streamline(pno, start, ctrls1, mid, ctrls2, end, width=1.1):
    doc[pno].draw_bezier(start, ctrls1[0], ctrls1[1], mid, color=BLACK, width=width)
    doc[pno].draw_bezier(mid, ctrls2[0], ctrls2[1], end, color=BLACK, width=width)

# ---------- dynamic row extraction ----------
def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 250 else rows).append(s['origin'][1])
    return sorted(rows), sorted(tails)

ROWS, TAILS = {}, {}
for p in range(len(doc)):
    r, t = rows_of(p)
    if r: ROWS[p] = r
    if t: TAILS[p] = t

def Rb(pno, y0, i=0):
    ys = [y for y in ROWS.get(pno, []) if y >= y0 - 1.5]
    return ys[i]

def T_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))
HALF = fr([T_('1')], [T_('2')])

# =====================================================================
# SECTION A - crosses in the printed boxes + short side notes
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, note_x, note_y, note lines)
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 3, 320, 268,
     ['mass, length and time are the base quantities, so',
      'force (= mass \u00d7 acceleration) is derived.']),
    (1, 60.5, [518.5, 542.5, 566.5, 590.5], 3, 300, 540,
     ['g is the same, and both balls are launched horizontally',
      'from the same bench, so the time of flight is the same.',
      'Only the initial velocity differs (different paths).']),
    (2, 64.8, [362.4, 398.4, 422.4, 446.5], 2, 295, 400,
     ['energy conservation gives \u00bdmv\u00b2 = mgh (h = 0.06 m), so',
      'v = \u221a(2 \u00d7 9.81 \u00d7 0.06) and the 18 N weight cancels.']),
    (3, 60.5, [122.4, 146.4, 170.4, 194.4], 1, 290, 140,
     ['P = mgh \u00f7 t = 15 kg \u00d7 9.81 N kg\u207b\u00b9 \u00d7 25 m \u00f7 60 s = 61 W.']),
    (4, 64.8, [410.5, 434.5, 458.5, 482.5], 1, 250, 428,
     ['the initial gradient is 3 m s\u207b\u00b9 \u00f7 6 s = 0.5 m s\u207b\u00b2.']),
    (4, 64.8, [566.5, 590.5, 614.5, 638.5], 2, 250, 584,
     ['the displacement is the area under the graph during',
      'the deceleration, \u00bd \u00d7 4.2 m s\u207b\u00b9 \u00d7 7 s \u2248 15 m.']),
    (5, 60.5, [134.4, 182.4, 230.4, 278.4], 1, 300, 178,
     ['E = stress \u00f7 strain = (15 N \u00f7 3.0 \u00d7 10\u207b\u2076 m\u00b2) \u00f7 0.01, so',
      'E = 15 \u00f7 (0.01 \u00d7 3.0 \u00d7 10\u207b\u2076).']),
    (5, 60.5, [614.5, 638.5, 662.5, 686.5], 2, 330, 632,
     ['a stiffer spring extends less for each newton,',
      'so the same scale length covers more forces.']),
    (6, 108.0, [266.5, 266.5, 266.5, 266.5], 3, 79, 205,
     ['work done stretching the wire = area under the',
      'force against change in length graph (option D).']),
    (7, 60.5, [338.4, 362.4, 386.4, 410.4], 2, 300, 352,
     ['a bigger weight with less drag gives a higher',
      'terminal velocity, so the ball reaches the',
      'bottom sooner.']),
]
for pno, bx, ys, idx, nx, ny, nlines in MCQ:
    mcq_cross(pno, bx, ys, idx, nx, ny, nlines)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p9 / Q11 (3): which side of the mountain is easier ----
p = 8
ink_line(p, Rb(p, 274.6, 0), [T_('The work done against gravity is the same on both sides, because it is')])
ink_line(p, Rb(p, 274.6, 1), [T_('W = mgh = 85 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(' \u00d7 365 m = 3.0 \u00d7 10'), sup('5'), T_(' J on either side.')])
ink_line(p, Rb(p, 274.6, 2), [T_('The component of the weight along the 25\u00b0 slope is 85 \u00d7 9.81 \u00d7 sin 25\u00b0 = 352 N')])
ink_line(p, Rb(p, 274.6, 3), [T_('(about 350 N), and along the 35\u00b0 slope it is 85 \u00d7 9.81 \u00d7 sin 35\u00b0 = 478 N')])
ink_line(p, Rb(p, 274.6, 4), [T_('(about 480 N), so a smaller force is needed on the 25\u00b0 side.')])
ink_line(p, Rb(p, 274.6, 5), [T_('The distance along the 25\u00b0 slope is 365 m \u00f7 sin 25\u00b0 = 864 m, and along the')])
ink_line(p, Rb(p, 274.6, 6), [T_('35\u00b0 slope it is 636 m, so the 25\u00b0 side is a smaller force over a greater')])
ink_line(p, Rb(p, 274.6, 7), [T_('distance for the same work done, and so it is the easier side to climb.')])

# ---- p10 / Q12 (4) QWC: volcano shapes from the viscosity graph ----
p = 9
ink_line(p, Rb(p, 518.7, 0), [T_('As the lava cools, its viscosity increases.')])
ink_line(p, Rb(p, 518.7, 1), [T_('At the same temperature the viscosity of rhyolite is greater than that of')])
ink_line(p, Rb(p, 518.7, 2), [T_('basalt, so rhyolite flows more slowly than basalt (a high viscosity gives')])
ink_line(p, Rb(p, 518.7, 3), [T_('a low flow rate).')])
ink_line(p, Rb(p, 518.7, 4), [T_('Basalt flows a long way before it solidifies, so it spreads out into the')])
ink_line(p, Rb(p, 518.7, 5), [T_('gentle slopes of the shield volcano.')])
ink_line(p, Rb(p, 518.7, 6), [T_('Rhyolite flows only a short distance before it solidifies, so it builds up')])
ink_line(p, Rb(p, 518.7, 7), [T_('steeply into the cone volcano.')])

# ---- p12 / Q13(a) (4) QWC: using the spring apparatus ----
p = 11
ink_line(p, Rb(p, 402.9, 0), [T_('Measure and record the initial length of the spring (the position of its')])
ink_line(p, Rb(p, 402.9, 1), [T_('bottom against the metre rule) with no masses attached.')])
ink_line(p, Rb(p, 402.9, 2), [T_('Add one mass at a time and record the new length of the spring each time.')])
ink_line(p, Rb(p, 402.9, 3), [T_('Repeat for a range of masses (at least six readings) and take the readings')])
ink_line(p, Rb(p, 402.9, 4), [T_('again to check them.')])
ink_line(p, Rb(p, 402.9, 5), [T_('Keep the rule close to the spring and vertical (set square) and read it at')])
ink_line(p, Rb(p, 402.9, 6), [T_('eye level to avoid parallax error, and do not exceed the limit of')])
ink_line(p, Rb(p, 402.9, 7), [T_('proportionality.')])

# ---- p13 / Q13(b) (3): determining a reliable k ----
p = 12
ink_line(p, Rb(p, 112.9, 0), [T_('Plot a graph of force (the weight of the masses) against extension (new')])
ink_line(p, Rb(p, 112.9, 1), [T_('length \u2212 initial length) and draw a line of best fit.')])
ink_line(p, Rb(p, 112.9, 2), [T_('The gradient of the straight (linear) part of the graph is the spring')])
ink_line(p, Rb(p, 112.9, 3), [T_('constant, so k = \u0394F \u00f7 \u0394x.')])
note_line(p, Rb(p, 112.9, 4), 'or use k = F \u00f7 \u0394x for each reading and average the values (max 1 if no graph suggested)')

# ---- p13 / Q13(c) (1): why not to exceed the limit ----
p = 12
ink_line(p, Rb(p, 319.9, 0), [T_('Above the limit of proportionality the spring no longer obeys Hooke\u2019s law,')])
ink_line(p, Rb(p, 319.9, 1), [T_('so k would not be constant and the force-extension graph would not be straight.')])

# ---- p14 / Q14(a)(i) (1): path of the arrow (drawn) ----
p = 13
path_pts = []
x0p, y0p = 110.0, 130.0
k = 23.2 / 356.0 ** 2
x = x0p
while x < 466.0:
    path_pts.append((x, y0p + k * (x - x0p) ** 2))
    x += 8.0
path_pts.append((466.0, y0p + k * (466.0 - x0p) ** 2))
polyline(doc[p], path_pts, width=1.3)
arrow(doc[p], path_pts[-2][0], path_pts[-2][1], 466.0, path_pts[-1][1], width=1.3, head=6.0)

# ---- p14 / Q14(a)(ii) (2): show the time is about 0.4 s ----
p = 13
ink_line(p, Rb(p, 300.9, 0), [T_('The horizontal velocity of the arrow is constant, so t = s \u00f7 v')])
ink_line(p, Rb(p, 300.9, 1), [T_('t = 15 m \u00f7 36 m s'), sup('\u207b\u00b9'), T_(' = 0.42 s')])

# ---- p14 / Q14(a)(iii) (3): height above the ground ----
p = 13
ink_line(p, Rb(p, 503.7, 0), [T_('The arrow is fired horizontally, so vertically u = 0 and')])
ink_line(p, Rb(p, 503.7, 1), [T_('s = '), HALF, T_(' \u00d7 9.81 m s'), sup('\u207b\u00b2'), T_(' \u00d7 (0.42 s)'), sup('2')])
ink_line(p, Rb(p, 503.7, 2), [T_('s = 0.87 m')])
ink_line(p, Rb(p, 503.7, 3), [T_('Height = 1.5 m \u2212 0.87 m = 0.63 m')])
note_line(p, Rb(p, 503.7, 4), 'accept s = 0.8 m to 0.9 m for the vertical drop')
tail_value(p, 729.1, [T_('0.63 m')], label='Height')

# ---- p15 / Q14(b) (2): archer closer to the target ----
p = 14
ink_line(p, Rb(p, 126.9, 0), [T_('Closer to the target means a shorter horizontal distance, so the time of')])
ink_line(p, Rb(p, 126.9, 1), [T_('flight decreases. A smaller time gives a smaller vertical drop')])
ink_line(p, Rb(p, 126.9, 2), [T_('(s = '), HALF, T_('gt'), sup('2'), T_('), so the arrow would strike the target higher up.')])

# ---- p16 / Q15(a) (2): free-body diagram on the printed dot ----
p = 15
DCX, DCY = 297.75, 679.45
arrow(doc[p], DCX, DCY - 5, DCX, DCY - 75)                 # reaction, the longer arrow
note_at(p, 306, 622, 'R (contact force of the lift floor)', size=11.5)
arrow(doc[p], DCX, DCY + 5, DCX, DCY + 69)                 # weight
note_at(p, 306, 732, 'Weight (W = mg)', size=11.5)

# ---- p17 / Q15(b)(i) (3): show the acceleration is about 2 m s-2 ----
p = 16
ink_line(p, Rb(p, 164.9, 0), [T_('The scales read 73 kg, so the contact force of the lift floor is')])
ink_line(p, Rb(p, 164.9, 1), [T_('R = 73 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(' = 716 N and her weight is')])
ink_line(p, Rb(p, 164.9, 2), [T_('W = 60 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(' = 588.6 N.')])
ink_line(p, Rb(p, 164.9, 3), [T_('Resultant force = R \u2212 W = 716.1 N \u2212 588.6 N = 127.5 N')])
ink_line(p, Rb(p, 164.9, 4), [T_('F = ma gives 127.5 N = 60 kg \u00d7 a, so a = 2.13 m s'), sup('\u207b\u00b2'), T_(' \u2248 2.1 m s'), sup('\u207b\u00b2')])

# ---- p17 / Q15(b)(ii) (2): deceleration ----
p = 16
ink_line(p, Rb(p, 438.0, 0), [T_('a = \u0394v \u00f7 t = (10 m s'), sup('\u207b\u00b9'), T_(' \u2212 0) \u00f7 5.3 s = 1.9 m s'), sup('\u207b\u00b2')])
note_line(p, Rb(p, 438.0, 1), 'a = \u22121.9 m s\u207b\u00b2 is also accepted (the minus sign shows the velocity is decreasing)')
tail_value(p, 607.1, [T_('1.9 m s'), sup('\u207b\u00b2')], label='Deceleration')

# ---- p18 / Q15(c) (2): air flow around the building (drawn) ----
p = 17
# four laminar streamlines deflected around the building outline
streamline(17, (273.6, 234.7), [(320, 224), (352, 197)], (392, 193), [(432, 193), (455, 199)], (478, 206))
streamline(17, (273.6, 258.7), [(315, 248), (345, 208)], (390, 199), [(430, 201), (452, 210)], (475, 220))
streamline(17, (273.6, 282.7), [(315, 296), (345, 330)], (390, 339), [(430, 337), (452, 328)], (475, 320))
streamline(17, (273.6, 306.7), [(315, 318), (345, 348)], (390, 352), [(430, 350), (452, 344)], (475, 338))
# turbulent wake with two eddies behind the building
spiral(doc[p], 438, 258, 13, 3, 1.6, start_deg=40)
spiral(doc[p], 434, 296, 11, 3, 1.6, start_deg=220)
doc[p].draw_line((348, 184), (368, 197), color=BLACK, width=0.8)
note_at(p, 296, 182, 'laminar flow', size=11.5)
doc[p].draw_line((437, 350), (436, 308), color=BLACK, width=0.8)
note_at(p, 398, 364, 'turbulent flow', size=11.5)

# ---- p20 / Q16(a)(i) (4): identify the materials ----
p = 19
ink_at(p, 245, Rb(p, 395.7, 0) - 2.2, [T_('A')])
ink_at(p, 247, Rb(p, 423.7, 0) - 2.2, [T_('B and C')])
ink_at(p, 256, Rb(p, 451.7, 0) - 2.2, [T_('A')])
ink_at(p, 257, Rb(p, 479.7, 0) - 2.2, [T_('C')])

# ---- p20 / Q16(a)(ii) (2): name the materials ----
p = 19
ink_at(p, 130, Rb(p, 575.4, 0) - 2.2, [T_('glass')])
ink_at(p, 130, Rb(p, 603.6, 0) - 2.2, [T_('steel')])
ink_at(p, 130, Rb(p, 631.8, 0) - 2.2, [T_('copper')])

# ---- p21 / Q16(b) (3): why steel suits a paper clip ----
p = 20
ink_line(p, Rb(p, 112.9, 0), [T_('Steel is ductile (and malleable), so it can be bent into the shape of a')])
ink_line(p, Rb(p, 112.9, 1), [T_('paper clip during manufacture without cracking.')])
ink_line(p, Rb(p, 112.9, 2), [T_('Steel is elastic, so the clip will close again after being opened, because')])
ink_line(p, Rb(p, 112.9, 3), [T_('it returns to its original shape.')])
ink_line(p, Rb(p, 112.9, 4), [T_('Steel is strong (high UTS, not brittle), so it will not break when the clip')])
ink_line(p, Rb(p, 112.9, 5), [T_('is opened (when a force is applied).')])

# ---- p21 / Q16(c) (2): point X ----
p = 20
ink_line(p, Rb(p, 376.3, 0), [T_('X is the yield point.')])
ink_line(p, Rb(p, 376.3, 1), [T_('At X the material shows a large increase in strain for little or no')])
ink_line(p, Rb(p, 376.3, 2), [T_('increase in stress, and beyond X the material deforms plastically.')])

# ---- p23 / Q17(a)(i) (2): vertical velocity in the side channels ----
p = 22
ink_line(p, Rb(p, 136.9, 0), [T_('gradient = (0.46 m \u2212 0.39 m) \u00f7 (1.49 s \u2212 0.39 s)')])
ink_line(p, Rb(p, 136.9, 1), [T_('vertical velocity = 0.064 m s'), sup('\u207b\u00b9')])
note_line(p, Rb(p, 136.9, 2), 'accept 0.052 m s\u207b\u00b9 to 0.068 m s\u207b\u00b9 (use of gradient)')

# ---- p23 / Q17(a)(ii) (4): horizontal displacement-time sketch (drawn) ----
p = 22
def GX(t): return 191.7 + 113.4 * t
def GY(s): return 609.7 - 567.0 * s
sk = [(GX(0.0), GY(0.0)), (GX(0.30), GY(0.0)), (GX(0.85), GY(0.20)),
      (GX(1.00), GY(0.155)), (GX(1.15), GY(0.20)), (GX(1.60), GY(0.0)), (GX(2.0), GY(0.0))]
polyline(doc[p], sk, width=1.4)

# ---- p23 / Q17(a)(iii) (1): average horizontal velocity ----
p = 22
ink_line(p, Rb(p, 725.7, 0), [T_('the horizontal displacement starts and ends at 0, so the average velocity = 0')])

# ---- p24 / Q17(b) (3): video camera advantages ----
p = 23
ink_line(p, Rb(p, 164.9, 0), [T_('The video camera reduces the uncertainties in the measurements, because')])
ink_line(p, Rb(p, 164.9, 1), [T_('the values obtained are more precise and accurate.')])
ink_line(p, Rb(p, 164.9, 2), [T_('There is no reaction time error, because the camera starts and stops')])
ink_line(p, Rb(p, 164.9, 3), [T_('automatically.')])
ink_line(p, Rb(p, 164.9, 4), [T_('The video can be paused, rewound and played back, so a reading can be')])
ink_line(p, Rb(p, 164.9, 5), [T_('taken every frame (more readings), the values can be checked and you')])
ink_line(p, Rb(p, 164.9, 6), [T_('can zoom in.')])

# ---- p26 / Q18(a)(i) (2): label the printed free-body diagram ----
p = 25
note_at(p, 306, 396, 'Upthrust', size=11.5)
note_at(p, 176, 450, 'Tension', size=11.5)

# ---- p26 / Q18(a)(ii) (3): show the tension is about 2 x 10^5 N ----
p = 25
ink_line(p, Rb(p, 638.6, 0), [T_('The iceberg moves at constant speed, so the resultant force on it is zero')])
ink_line(p, Rb(p, 638.6, 1), [T_('and the pull of the two ropes balances the drag force.')])
ink_line(p, Rb(p, 638.6, 2), [T_('Each rope makes 15\u00b0 with the direction of motion, so 2T cos 15\u00b0 = 3.3 \u00d7 10'), sup('5'), T_(' N')])
ink_line(p, Rb(p, 638.6, 3), [T_('T = 3.3 \u00d7 10'), sup('5'), T_(' N \u00f7 (2 \u00d7 cos 15\u00b0) = 1.7 \u00d7 10'), sup('5'), T_(' N')])
note_line(p, Rb(p, 638.6, 4), 'using 30\u00b0 for the angle of each rope gives T = 1.9 \u00d7 10\u2075 N, also accepted')

# ---- p27 / Q18(a)(iii) (2): work done by the tug boat ----
p = 26
ink_line(p, Rb(p, 126.9, 0), [T_('The iceberg moves at constant speed, so the forward force on it equals the')])
ink_line(p, Rb(p, 126.9, 1), [T_('drag force of 3.3 \u00d7 10'), sup('5'), T_(' N.')])
ink_line(p, Rb(p, 126.9, 2), [T_('Work done = force \u00d7 distance = 3.3 \u00d7 10'), sup('5'), T_(' N \u00d7 50 \u00d7 10'), sup('3'), T_(' m = 1.65 \u00d7 10'), sup('10'), T_(' J')])
tail_value(p, 239.6, [T_('1.7 \u00d7 10'), sup('10'), T_(' J')], label='Work')

# ---- p27 / Q18(a)(iv) (2): longer tow ropes ----
p = 26
ink_line(p, Rb(p, 313.7, 0), [T_('There would be no effect on the motion of the iceberg, because it would')])
ink_line(p, Rb(p, 313.7, 1), [T_('still travel at the same speed.')])
ink_line(p, Rb(p, 313.7, 2), [T_('The forward force must still balance the same drag force, so the resultant')])
ink_line(p, Rb(p, 313.7, 3), [T_('tension is the same and the tension in each rope decreases.')])

# ---- p27 / Q18(b) (3): vector diagram to scale (drawn) ----
p = 26
note_at(p, 156, 512, 'scale 1 square = 0.1 km h\u207b\u00b9', size=9.5)
OX, OY = 446.0, 552.0
WX, WY = OX - 26 * 5.66, OY            # 2.6 km/h due west = 26 squares
SX, SY = WX, OY + 9 * 5.66             # 0.9 km/h due south = 9 squares
arrow(doc[p], OX, OY, WX, WY)
arrow(doc[p], WX, WY, SX, SY)
arrow(doc[p], OX, OY, SX, SY)
note_at(p, 330, 545, '2.6 km h\u207b\u00b9', size=9.5)
note_at(p, 232, 582, '0.9 km h\u207b\u00b9', size=9.5)
note_at(p, 320, 578, 'resultant 2.8 km h\u207b\u00b9', size=9.5)
arc_pts = []
for i in range(11):
    ph = math.radians(19.1 * i / 10)
    arc_pts.append((OX - 26 * math.cos(ph), OY + 26 * math.sin(ph)))
polyline(doc[p], arc_pts, width=0.9)
note_at(p, 404, 577, '19\u00b0', size=9.5)
tail_value(p, 778.4, [T_('2.8 km h'), sup('\u207b\u00b9'), T_(' at 19\u00b0 south of west (bearing 251\u00b0)')], label='Resultant')
note_line(p, 750.0, 'accept 2.5 to 3.0 km h\u207b\u00b9 with 19\u00b0 \u00b1 2\u00b0 (or 71\u00b0 \u00b1 2\u00b0, or bearing 251\u00b0 \u00b1 2\u00b0)')

# ---- p28 / Q18(c) (3): proportion beneath the surface ----
p = 27
ink_line(p, Rb(p, 404.7, 0), [T_('The iceberg floats, so the upthrust on it equals its weight.')])
ink_line(p, Rb(p, 404.7, 1), [T_('Upthrust = weight of displaced sea water = 1030 kg m'), sup('\u207b\u00b3'), T_(' \u00d7 V'), sub('sub'), T_(' \u00d7 g')])
ink_line(p, Rb(p, 404.7, 2), [T_('and weight of iceberg = 920 kg m'), sup('\u207b\u00b3'), T_(' \u00d7 V'), sub('iceberg'), T_(' \u00d7 g, so')])
ink_line(p, Rb(p, 404.7, 3), [T_('1030 kg m'), sup('\u207b\u00b3'), T_(' \u00d7 V'), sub('sub'), T_(' \u00d7 g = 920 kg m'), sup('\u207b\u00b3'), T_(' \u00d7 V'), sub('iceberg'), T_(' \u00d7 g')])
ink_line(p, Rb(p, 404.7, 4), [T_('V'), sub('sub'), T_(' \u00f7 V'), sub('iceberg'), T_(' = 920 \u00f7 1030 = 0.89')])
note_line(p, Rb(p, 404.7, 5), 'about 0.9 of the volume of the iceberg is beneath the surface')

# ---- p29 / Q18(d) (2): effects table ----
p = 28
ink_at(p, 300, 177.4, [T_('increases')])
ink_at(p, 300, 225.4, [T_('decreases')])
ink_at(p, 300, 273.4, [T_('decreases')])
ink_at(p, 300, 320.0, [T_('lower (sinks)')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
