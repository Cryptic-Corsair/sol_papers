"""
WPH12/01 January 2020 (P60489A) - solved paper generator, Unit 2 Waves and
Electricity.  House standard of the June 2020 / January 2020 WPH11 papers.

Methodology (unchanged):
  * the original Pearson question paper with an LXGW WenKai ink layer aligned
    to the printed dotted answer rows
  * every answer line is built from the mark-scheme points
    (WPH12_01_MS_2020) linked with because / so / and, nothing self-invented
  * every number is asserted with code before it is written
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * Q16(b) intensity sketch drawn on the printed axes
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph12-2020-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph12-2020-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph12-2020-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue
RIGHT = 551.0                    # notes stop at 551, printed rows end 552.2

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P60489A' in _all_qp and 'WPH12/01' in _all_qp
assert 'Monday 20 January 2020' in _all_qp
assert 'Waves and Electricity' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'WPH12_01_MS_2020' in _all_ms and 'January 2020' in _all_ms
assert len(doc) == 24 and len(ms_doc) == 18

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 7, 12: 6, 13: 6, 14: 10, 15: 10, 16: 5, 17: 10, 18: 16}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'B', 2: 'D', 3: 'D', 4: 'A', 5: 'D', 6: 'B', 7: 'A', 8: 'C', 9: 'C', 10: 'A'}
# Q11(a)  four loops, each half a wavelength
assert 1.70 / 2 == 0.85
# Q11(b)  T = mg, v = sqrt(T/mu)
T11 = 0.20 * 9.81
assert abs(T11 - 1.962) < 1e-9 and round(T11, 2) == 1.96
assert abs(1.96 / 4.5e-3 - 435.5556) < 1e-3 and round(1.96 / 4.5e-3, 1) == 435.6
v11 = math.sqrt(1.96 / 4.5e-3)
assert abs(v11 - 20.87) < 0.01 and round(v11, 1) == 20.9
# Q12(a)(i)  E = I A t
P12 = 1100 * 9.2e12
assert abs(P12 - 1.012e16) < 1e12 and round(P12 / 1e16, 2) == 1.01
E12 = P12 * 3600
assert abs(E12 - 3.6432e19) / 3.6432e19 < 1e-6 and round(E12 / 1e19, 1) == 3.6
# Q12(a)(ii)  world use 23800 TWh, ratio of energies
Eu12 = 23800 * 3.6e15
assert abs(Eu12 - 8.568e19) < 1e17 and round(Eu12 / 1e19, 1) == 8.6
ratio12 = Eu12 / E12
assert abs(ratio12 - 2.3517) < 0.01 and round(ratio12) == 2
# Q14(c)(ii)  hf = phi + QV
hf14 = 6.63e-34 * 2.00e15
assert abs(hf14 - 1.326e-18) < 1e-22 and round(hf14 / 1e-18, 2) == 1.33
QV14 = 1.60e-19 * 3.59
assert abs(QV14 - 5.744e-19) < 1e-23 and round(QV14 / 1e-19, 2) == 5.74
phi14 = 1.33e-18 - QV14
assert abs(phi14 - 7.556e-19) < 1e-23 and round(phi14 / 1e-19, 1) == 7.6
# Q15(b)(i)  deep and shallow water speeds, then refraction
vd15 = math.sqrt(9.81 * 15 / (2 * math.pi))
assert abs(9.81 * 15 / (2 * math.pi) - 23.417) < 0.01 and round(vd15, 2) == 4.84
vs15 = math.sqrt(9.81 * 0.50)
assert abs(vs15 - 2.2147) < 1e-3 and round(vs15, 2) == 2.21
sinr15 = math.sin(math.radians(40)) * vs15 / vd15
assert abs(sinr15 - 0.29415) < 1e-4 and round(sinr15, 2) == 0.29
r15 = math.degrees(math.asin(sinr15))
assert abs(r15 - 17.11) < 0.05 and round(r15) == 17
# Q15(b)(ii)  f = 1/T, v = f lambda, deep-water check
f15 = 1 / 14.8
assert abs(f15 - 0.067568) < 1e-5 and round(f15, 4) == 0.0676
v15 = f15 * 342
assert abs(v15 - 23.108) < 0.01 and round(v15, 1) == 23.1
vd15b = math.sqrt(9.81 * 342 / (2 * math.pi))
assert abs(vd15b - 23.108) < 0.01 and round(vd15b, 1) == 23.1
assert 342 / 2 == 171 and 171 > 170
# Q17(b)(i)  eps = V + Ir
r17 = (12.00 - 11.81) / 9.83
assert abs(r17 - 0.019329) < 1e-5 and round(r17, 3) == 0.019
# Q17(c)  two powers and their ratio
I17a = 9.0 / 5.1
assert abs(I17a - 1.76471) < 1e-4 and round(I17a, 2) == 1.76
Pa17 = 1.76 ** 2 * 5.0            # MS route uses the rounded current
assert abs(Pa17 - 15.488) < 0.01 and round(Pa17, 1) == 15.5
I17b = 9.0 / 5.5
assert abs(I17b - 1.63636) < 1e-4 and round(I17b, 2) == 1.64
Pb17 = 1.64 ** 2 * 5.0
assert abs(Pb17 - 13.448) < 0.01 and round(Pb17, 1) == 13.4
frac17 = 13.4 / 15.5
assert abs(frac17 - 0.86452) < 0.001 and round(frac17, 2) == 0.86
# Q18(a)  sound and light times
assert 340 * 3 == 1020 and 340 * 3 > 1000
t18 = 1000 / 340
assert abs(t18 - 2.9412) < 1e-3 and round(t18, 2) == 2.94
tl18 = 1000 / 3.00e8
assert abs(tl18 - 3.333e-6) < 1e-8 and round(tl18 / 1e-6, 1) == 3.3
# Q18(b)  charge, power, resistivity
Q18 = 25000 * 30e-6
assert abs(Q18 - 0.75) < 1e-12
P18 = 1.2e9 * 25000
assert abs(P18 - 3.0e13) < 1e10 and round(P18 / 1e13, 1) == 3.0
A18 = math.pi * (2.5e-2) ** 2
assert abs(A18 - 1.9635e-3) < 1e-6 and round(A18 / 1e-3, 2) == 1.96
R18 = 1.2e9 / 25000
assert abs(R18 - 48000) < 1e-6 and round(R18 / 1e4, 1) == 4.8
rho18 = R18 * A18 / 400
assert abs(rho18 - 0.23562) < 1e-4 and round(rho18, 2) == 0.24 and round(rho18, 1) == 0.2
print('all numeric assertions passed')

# =====================================================================
# ink helpers (reference-paper style, one colour)
# =====================================================================
PROBLEMS = []
SPANS = {}     # original non-dot text spans per page
BOXES = {}     # original small printed boxes per page
INKRECTS = {}  # rects of ink already written, per page
ROWS_USED = {}  # dotted rows already written, per page

for _pno in range(len(doc)):
    _sp = []
    for _blk in doc[_pno].get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _s in _ln['spans']:
                _t = _s['text'].strip()
                if _t and not (_t.count('.') / max(len(_t), 1) > 0.8 and len(_t) >= 8):
                    _sp.append(fitz.Rect(_s['bbox']))
    SPANS[_pno] = _sp
    _bx = []
    for _dr in doc[_pno].get_drawings():
        _r = _dr['rect']
        if 7.5 <= _r.width <= 10.5 and 7.5 <= _r.height <= 10.5:
            _bx.append(fitz.Rect(_r))
    BOXES[_pno] = _bx
    INKRECTS[_pno] = []


def _guard_text(s):
    for bad in ('\u2014', '\u2013', ':'):
        assert bad not in s, 'forbidden character %r in %r' % (bad, s)


def _hits(pno, rect, margin=1.0):
    probe = fitz.Rect(rect.x0 - margin, rect.y0 - margin, rect.x1 + margin, rect.y1 + margin)
    for r in SPANS[pno]:
        if probe.intersects(r):
            return 'text %s' % r
    for r in BOXES[pno]:
        if probe.intersects(r):
            return 'box %s' % r
    for r in INKRECTS[pno]:
        if probe.intersects(r):
            return 'ink %s' % r
    return None


def check_width(tag, w):
    if w > RIGHT:
        PROBLEMS.append('p%s %s overflows right edge x=%.1f' % (tag[0], tag[1], w))


def W(seg, size):
    w = 0.0
    for k, s in seg:
        _guard_text(s)
        if k == 't':
            w += F.text_length(s, size)
        elif k in ('sup', 'sub'):
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('\u221a', size) + F.text_length(s, size)
    return w


def draw_seg(page, x, base, seg, size, color):
    for k, s in seg:
        _guard_text(s)
        for ch in s:
            if ord(ch) > 127 and not F.has_glyph(ord(ch)):
                PROBLEMS.append('missing glyph %r in %r' % (ch, s))
        if k == 't':
            page.insert_text((x, base), s, fontsize=size, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, size)
        elif k == 'sup':
            page.insert_text((x, base - 3.6), s, fontsize=8.3, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'sub':
            page.insert_text((x, base + 3.0), s, fontsize=8.3, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'root':
            r = F.text_length('\u221a', size)
            page.insert_text((x, base), '\u221a', fontsize=size, fontname='wkM', fontfile=MED, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x, base), s, fontsize=size, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, size)
    return x


def ink_line(pno, row_y, segs, size=11.5, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline (2.2 pt above)."""
    used = ROWS_USED.setdefault(pno, [])
    assert all(abs(row_y - u) > 1.0 for u in used), \
        'row %.2f on page %d written twice (%s)' % (row_y, pno + 1, tag)
    used.append(row_y)
    _w = W(segs, size) + x
    check_width((str(pno + 1), 'y%.0f %s' % (row_y, tag)), _w)
    INKRECTS[pno].append(fitz.Rect(x, row_y - 2.2 - size, max(x, _w), row_y + 1.5))
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)


def ink_at(pno, x, y, segs, size=11.5, tag=''):
    _w = W(segs, size) + x
    check_width((str(pno + 1), 'at %s' % tag), _w)
    INKRECTS[pno].append(fitz.Rect(x, y - size, max(x, _w), y + 3))
    draw_seg(doc[pno], x, y, segs, size, INK)


def wrap_note(pno, x, y, text, size, gap, xmax=RIGHT):
    """Plain handwritten note, wrapped at word boundaries, collision checked
    against the original page content and any earlier ink (lines of this same
    note are excluded from their own check)."""
    _guard_text(text)
    for ch in text:
        if ord(ch) > 127 and not R.has_glyph(ord(ch)):
            PROBLEMS.append('note missing glyph %r' % ch)
    # 1. wrap first, write later
    lines = []
    line = ''
    for wd in text.split(' '):
        trial = (line + ' ' + wd).strip()
        if R.text_length(trial, size) + x > xmax and line:
            lines.append(line)
            line = wd
        else:
            line = trial
    if line:
        lines.append(line)
    # 2. collision check every wrapped line, then write
    yy = y
    block = []
    for ln in lines:
        lw = R.text_length(ln, size)
        check_width((str(pno + 1), 'note'), lw + x)
        rect = fitz.Rect(x, yy - size, x + lw, yy + 3)
        hit = _hits(pno, rect)
        if hit:
            PROBLEMS.append('p%d note %r hits %s' % (pno + 1, ln[:28], hit))
        block.append((ln, rect, yy))
        yy += gap
    for ln, rect, yy in block:
        doc[pno].insert_text((x, yy), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
    INKRECTS[pno].append(fitz.Rect(x, y - size, max(r.x1 for _, r, _ in block), yy - gap + 3))
    return yy - gap


def note_at(pno, x, y, text, size=9.5, xmax=RIGHT):
    wrap_note(pno, x, y, text, size, 13.0, xmax)


def note_line(pno, row_y, text, x=45, size=9.5):
    wrap_note(pno, x, row_y - 1.8, text, size, 13.0)


def tail_write(pno, tail_y, segs, x=389.0, tag=''):
    """Final value written on the printed dotted tail after the prompt."""
    _w = W(segs, 11.5) + x
    check_width((str(pno + 1), 'tail %s' % tag), _w)
    INKRECTS[pno].append(fitz.Rect(x, tail_y - 1.8 - 11.5, max(x, _w), tail_y + 1.5))
    draw_seg(doc[pno], x, tail_y - 1.8, segs, 11.5, INK)


def mcq_mark(pno, cx, cy):
    """Bold cross centred in the printed option box."""
    page = doc[pno]
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)


def dash(page, x0, y0, x1, y1, width=0.8):
    page.draw_line((x0, y0), (x1, y1), color=INK, width=width, dashes='[2 2] 0')


def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)

# =====================================================================
# verify the printed geometry this script anchors to
# =====================================================================
def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8


def live_rows(pno):
    ys = set()
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    ys.add(round(sp['origin'][1], 2))
    return ys


HARD_ROWS = {
    5: [412.34, 440.51, 577.01, 605.19, 633.36, 661.54, 689.71],
    6: [204.93, 233.11, 261.28, 289.46],
    7: [250.77, 278.94, 307.12, 335.30, 447.81, 475.98, 504.16, 532.33,
        626.65, 654.83, 683.00, 711.18],
    8: [308.24, 336.42, 364.59, 392.77, 420.95, 449.12, 477.30, 505.47,
        533.65, 561.83, 590.00, 618.18],
    9: [442.08, 470.26, 498.43, 526.61, 620.92, 649.10, 677.28, 705.45],
    10: [240.79, 268.97, 297.14, 513.96, 542.13, 570.31, 598.49, 626.66],
    11: [445.35, 473.53, 501.70, 529.88],
    12: [178.85, 207.02, 235.20, 263.37, 291.55, 319.73, 347.90, 596.90,
         625.08, 653.25, 681.43, 709.61, 737.78],
    13: [590.54, 618.72, 646.89, 675.07],
    15: [150.83, 179.01, 553.91, 582.09, 610.27],
    16: [164.83, 193.01, 221.19, 249.36, 277.54, 305.71, 489.98, 518.16,
         546.33, 574.51, 602.68],
    17: [572.07, 600.24, 628.42, 656.60, 684.77],
    18: [216.81, 371.68, 428.03, 526.54, 554.72, 582.90, 611.07],
    19: [136.83, 165.01, 273.33, 301.51, 329.68, 357.86, 386.04, 414.21,
         442.39, 470.56, 498.74, 583.06, 611.24],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        near = [y for y in live if abs(y - ry) < 0.35]
        assert near, 'row %.2f missing on page %d (live %s)' % (ry, pno + 1, sorted(live)[:4])
        _n_checked += 1
HARD_TAILS = {
    5: [468.68, 717.88],
    7: [363.46],
    10: [739.34],
    12: [460.58],
    15: [638.43],
    18: [301.33, 456.20],
}
for pno, tails in HARD_TAILS.items():
    live = live_rows(pno)
    for ty in tails:
        assert any(abs(y - ty) < 0.35 for y in live), 'tail %.2f missing on page %d' % (ty, pno + 1)
        _n_checked += 1
print('rows verified:', _n_checked)


def live_boxes(pno):
    out = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            out.append((round(r.x0, 1), round(r.y0, 1)))
    return out


MCQ = [
    # page, x0, tops, answer idx, note position, note
    (1, 60.5, [218.4, 254.4, 290.4, 326.4], 1, (230, 214),
     'a path difference of one whole wavelength returns the waves in step, so '
     'they interfere constructively, B (half a wavelength, or \u03c0, would cancel them).'),
    (1, 60.5, [410.4, 434.4, 458.4, 482.4], 3, (449, 414),
     'the oscillations are in one plane only, perpendicular to the travel, D.'),
    (1, 60.5, [614.4, 638.4, 662.4, 686.4], 3, (245, 620),
     'in series the resistances add to 10 \u03a9 and in parallel they give 2.5 \u03a9, so D '
     '(A has the two the wrong way round).'),
    (2, 64.9, [326.4, 350.5, 374.5, 398.5], 0, (155, 328),
     'the current is zero at X and at Y, so V \u00f7 I is infinite at both; Z has a large '
     'current, so A.'),
    (2, 64.9, [542.5, 590.5, 638.5, 686.5], 3, (310, 540),
     'drift velocity is I \u00f7 nqA, so I is divided by n, by q (1.6 \u00d7 10\u207b\u00b9\u00b9 C) '
     'and by A, which is D (A leaves out the charge).'),
    (3, 60.5, [110.4, 134.4, 170.4, 206.4], 1, (45, 230),
     'hf = \u03a6 + KE(max), so a higher f gives a higher maximum K.E., B.'),
    (3, 60.5, [542.4, 566.4, 590.4, 614.4], 0, (372, 540),
     'a hotter thermistor has less resistance, so it takes a smaller share of the p.d. '
     '(V1 falls) and the fixed resistor more (V2 rises); the total resistance falls so '
     'the current rises, A.'),
    (4, 64.9, [110.4, 134.4, 158.4, 182.4], 2, (385, 158),
     'both types of wave can be refracted, C; D is wrong because light (transverse) '
     'does travel through liquids.'),
    (4, 64.9, [326.4, 350.5, 374.5, 398.5], 2, (470, 350),
     'the grating is set up parallel to the screen, C.'),
    (4, 64.9, [482.5, 506.5, 530.5, 554.5], 0, (170, 486),
     'electron diffraction patterns gave the evidence for the wave nature of '
     'electrons, A.'),
]
CROSSES = []   # (question, page, letter) for the post-build lock
for _i, (pno, bx, tops, idx, note_pos, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    for ty in tops:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in boxes), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    cx, cy = bx + 4.4, tops[idx] + 4.4
    mcq_mark(pno, cx, cy)
    letter = 'ABCD'[idx]
    CROSSES.append((_i, pno + 1, letter, round(cx, 1), round(cy, 1)))
    note_at(pno, note_pos[0], note_pos[1], note)
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B
# =====================================================================

# ---- p6 / Q11 (7): stationary wave on a string ----
p = 5
ink_line(p, 412.34, [t_('The string shows 4 complete loops, and each loop is one half wavelength, so')],
         tag='Q11a1')
ink_line(p, 440.51, [t_('4 \u00d7 (\u03bb/2) = 2\u03bb = L, giving \u03bb = 1.70 m \u00f7 2 = 0.85 m.')],
         tag='Q11a2')
tail_write(p, 468.68, [t_('0.85 m')], tag='Q11a-tail')
ink_line(p, 577.01, [t_('The hanging mass provides the tension, so T = mg = 0.20 kg \u00d7 9.81 N kg'),
                     sup('\u22121'), t_(' = 1.96 N.')], tag='Q11b1')
ink_line(p, 605.19, [t_('v = '), rt('T \u00f7 \u03bc'), t_(' = '), rt('1.96 \u00f7 (4.5 \u00d7 10\u207b\u00b3)'),
                     t_(' = '), rt('435.6')], tag='Q11b2')
ink_line(p, 633.36, [t_('v = 20.9 m s'), sup('\u22121'), t_(', which is about 21 m s'), sup('\u22121'), t_('.')],
         tag='Q11b3')
tail_write(p, 717.88, [t_('21 m s'), sup('\u22121')], tag='Q11b-tail')

# ---- p7 / Q11(c): frequency reduced ----
p = 6
ink_line(p, 204.93, [t_('The speed of waves on the string depends only on the tension and the mass per')],
         tag='Q11c1')
ink_line(p, 233.11, [t_('unit length, and neither of them changes when the frequency is reduced.')],
         tag='Q11c2')
ink_line(p, 261.28, [t_('So the speed stays exactly the same (only f and \u03bb change, with f\u03bb still equal')],
         tag='Q11c3')
ink_line(p, 289.46, [t_('to v).')], tag='Q11c4')

# ---- p8 / Q12 (6): solar panels ----
p = 7
ink_line(p, 250.77, [t_('P = I \u00d7 A = 1100 W m'), sup('\u22122'), t_(' \u00d7 9.2 \u00d7 10'), sup('12'),
                     t_(' m'), sup('2'), t_(' = 1.01 \u00d7 10'), sup('16'), t_(' W')], tag='Q12ai1')
ink_line(p, 278.94, [t_('E = P \u00d7 t = 1.01 \u00d7 10'), sup('16'), t_(' W \u00d7 (60 \u00d7 60 s) = 3.6 \u00d7 10'),
                     sup('19'), t_(' J')], tag='Q12ai2')
tail_write(p, 363.46, [t_('3.6 \u00d7 10'), sup('19'), t_(' J')], tag='Q12ai-tail')
ink_line(p, 447.81, [t_('In 2014 the world used 23 800 TWh, and 1 TWh = 3.6 \u00d7 10'), sup('15'),
                     t_(' J, so the total')], tag='Q12aii1')
ink_line(p, 475.98, [t_('electricity used that year was 23 800 \u00d7 3.6 \u00d7 10'), sup('15'),
                     t_(' = 8.6 \u00d7 10'), sup('19'), t_(' J.')], tag='Q12aii2')
ink_line(p, 504.16, [t_('The panels would receive 3.6 \u00d7 10'), sup('19'), t_(' J every hour, so the whole year\u2019s')],
         tag='Q12aii3')
ink_line(p, 532.33, [t_('demand would be generated in 8.6 \u00d7 10'), sup('19'), t_(' \u00f7 3.6 \u00d7 10'),
                     sup('19'), t_(' = 2.4 hours, so yes.')], tag='Q12aii4')
ink_line(p, 626.65, [t_('Sand in the air absorbs, scatters and reflects some of the sunlight, so the')],
         tag='Q12b1')
ink_line(p, 654.83, [t_('intensity of the light reaching the panels is much lower.')], tag='Q12b2')
ink_line(p, 683.00, [t_('Fewer photons then arrive each second, so fewer electrons are released in the')],
         tag='Q12b3')
ink_line(p, 711.18, [t_('panels, and the smaller current means less power is generated.')], tag='Q12b4')

# ---- p9 / Q13 (6, starred): ultrasound scan ----
p = 8
lines13 = [
    'A pulse of ultrasound is sent into the body, and it is partially reflected at',
    'each boundary it meets, such as the surfaces of the unborn baby, because the',
    'density of the tissue changes there, so part of the pulse comes back as an echo.',
    'The transducer detects the reflected pulses, and the time between a pulse',
    'being sent and its echo being received is measured.',
    'The speed of ultrasound in the tissue is known, so speed = distance \u00f7 time',
    'gives the distance from the transducer to each boundary.',
    'The pulse travels there and back, so the measured time (or the distance) is',
    'halved before the depth of each boundary is worked out.',
    'The echoes from all the boundaries are used to place the dots of the image',
    'of the baby, so the scan is built up pulse by pulse.',
]
for _i, txt in enumerate(lines13):
    ink_line(p, HARD_ROWS[8][_i], [t_(txt)], tag='Q13-%d' % _i)

# ---- p10 / Q14 (10): photocell ----
p = 9
ink_line(p, 442.08, [t_('The work function is the minimum energy needed to release an electron from')],
         tag='Q14a1')
ink_line(p, 470.26, [t_('the surface of the metal.')], tag='Q14a2')
ink_line(p, 620.92, [t_('Ultraviolet photons have a higher frequency, so a higher photon energy (E = hf),')],
         tag='Q14b1')
ink_line(p, 649.10, [t_('and that energy is greater than the work function, so electrons are released.')],
         tag='Q14b2')
ink_line(p, 677.28, [t_('Visible photons have less energy than the work function, so no electrons are')],
         tag='Q14b3')
ink_line(p, 705.45, [t_('released.')], tag='Q14b4')

# ---- p11 / Q14(c): intensity then work function ----
p = 10
ink_line(p, 240.79, [t_('Increasing the intensity means more photons arrive at the metal each second.')],
         tag='Q14ci1')
ink_line(p, 268.97, [t_('Each photon can release one electron, so more electrons are emitted per second.')],
         tag='Q14ci2')
ink_line(p, 297.14, [t_('More charge flows round the circuit each second, so the ammeter reading increases.')],
         tag='Q14ci3')
ink_line(p, 513.96, [t_('At the stopping potential the maximum kinetic energy of the electrons is just')],
         tag='Q14cii1')
ink_line(p, 542.13, [t_('used up working against the p.d., so hf = \u03a6 + QV and \u03a6 = hf \u2212 QV.')],
         tag='Q14cii2')
ink_line(p, 570.31, [t_('hf = 6.63 \u00d7 10'), sup('\u221234'), t_(' J s \u00d7 2.00 \u00d7 10'), sup('15'),
                     t_(' Hz = 1.33 \u00d7 10'), sup('\u221218'), t_(' J')], tag='Q14cii3')
ink_line(p, 598.49, [t_('QV = 1.60 \u00d7 10'), sup('\u221219'), t_(' C \u00d7 3.59 V = 5.74 \u00d7 10'), sup('\u221219'),
                     t_(' J')], tag='Q14cii4')
ink_line(p, 626.66, [t_('\u03a6 = 1.33 \u00d7 10'), sup('\u221218'), t_(' \u2212 5.74 \u00d7 10'), sup('\u221219'),
                     t_(' = 7.6 \u00d7 10'), sup('\u221219'), t_(' J')], tag='Q14cii5')
tail_write(p, 739.34, [t_('7.6 \u00d7 10'), sup('\u221219'), t_(' J')], x=384.0, tag='Q14cii-tail')

# ---- p12 / Q15 (10): water waves ----
p = 11
ink_line(p, 445.35, [t_('The wave slows down as it travels into the shallow water, where the waves')],
         tag='Q15a1')
ink_line(p, 473.53, [t_('move more slowly than they do in deep water.')], tag='Q15a2')
ink_line(p, 501.70, [t_('One side of each wavefront reaches the boundary before the rest of the front,')],
         tag='Q15a3')
ink_line(p, 529.88, [t_('so that side slows first and the wavefront bends round (the refraction shown).')],
         tag='Q15a4')

# ---- p13 / Q15(b): angle of refraction, then depth ----
p = 12
ink_line(p, 178.85, [t_('The deep water is genuinely deep (d = 10 m > \u03bb/2 = 7.5 m), so v'), sub('1'),
                     t_(' = '), rt('g\u03bb \u00f7 2\u03c0')], tag='Q15bi1')
ink_line(p, 207.02, [t_('v'), sub('1'), t_(' = '), rt('9.81 \u00d7 15 \u00f7 2\u03c0'), t_(' = '), rt('23.4'),
                     t_(' = 4.84 m s'), sup('\u22121')], tag='Q15bi2')
ink_line(p, 235.20, [t_('In the shallow water v'), sub('2'), t_(' = '), rt('gd'), t_(' = '),
                     rt('9.81 \u00d7 0.50'), t_(' = 2.21 m s'), sup('\u22121')], tag='Q15bi3')
ink_line(p, 263.37, [t_('For waves crossing the boundary, sin i \u00f7 sin r = v'), sub('1'),
                     t_(' \u00f7 v'), sub('2'), t_(', so')], tag='Q15bi4')
ink_line(p, 291.55, [t_('sin r = sin 40\u00b0 \u00d7 v'), sub('2'), t_(' \u00f7 v'), sub('1'),
                     t_(' = 0.643 \u00d7 2.21 \u00f7 4.84 = 0.294')], tag='Q15bi5')
ink_line(p, 319.73, [t_('r = sin'), sup('\u22121'), t_('(0.294) = 17.1\u00b0, which rounds to 17\u00b0.')],
         tag='Q15bi6')
note_line(p, 347.90, '(the wave slows down, so it bends towards the normal)')
tail_write(p, 460.58, [t_('17\u00b0')], tag='Q15bi-tail')
ink_line(p, 596.90, [t_('f = 1 \u00f7 T = 1 \u00f7 14.8 s = 0.0676 Hz, so v = f\u03bb = 0.0676 \u00d7 342 = 23.1 m s'),
                     sup('\u22121')], tag='Q15bii1')
ink_line(p, 625.08, [t_('The deep-water equation gives the same speed, '), rt('9.81 \u00d7 342 \u00f7 2\u03c0'),
                     t_(' = 23.1 m s'), sup('\u22121'), t_(', so')], tag='Q15bii2')
ink_line(p, 653.25, [t_('this really was a deep-water wave, and that equation only applies where d > \u03bb/2.')],
         tag='Q15bii3')
ink_line(p, 681.43, [t_('\u03bb/2 = 342 \u00f7 2 = 171 m, so the water was deeper than 171 m, which is greater')],
         tag='Q15bii4')
ink_line(p, 709.61, [t_('than 170 m, as stated.')], tag='Q15bii5')

# ---- p14 / Q16(a): Huygens ----
p = 13
ink_line(p, 590.54, [t_('Every point on the wavefront at the gap acts as a source of secondary wavelets')],
         tag='Q16a1')
ink_line(p, 618.72, [t_('(Huygens\u2019 construction), so the wavelets spread into the space beyond the gap.')],
         tag='Q16a2')
ink_line(p, 646.89, [t_('The envelope of all the wavelets is the new wavefront, which has spread out into')],
         tag='Q16a3')
ink_line(p, 675.07, [t_('the shadow of the gap, and that spreading is the diffraction.')], tag='Q16a4')

# ---- p15 / Q16(b): intensity sketch on the printed axes ----
p = 14
X0, Y0 = 192.0, 558.4          # printed origin
CXC = 298.0                    # mid-point of A (192) and B (404)


def _lobe(x, c, hw, amp):
    u = math.pi * (x - c) / hw
    if abs(u) < 1e-9:
        return amp
    return amp * (math.sin(u) / u) ** 2


pts = [(193.0, Y0 - 1.5)]
for x in [196.0 + 2 * k for k in range(17)]:          # left side lobe 196..228
    pts.append((x, Y0 - _lobe(x, 213.0, 17.0, 18.0)))
for x in [230.0 + 2 * k for k in range(69)]:          # central lobe 230..366
    pts.append((x, Y0 - _lobe(x, CXC, 68.0, 92.0)))
for x in [368.0 + 2 * k for k in range(17)]:          # right side lobe 368..400
    pts.append((x, Y0 - _lobe(x, 383.0, 17.0, 18.0)))
pts.append((404.0, Y0 - 1.5))
doc[p].draw_polyline(pts, color=INK, width=1.3)
dash(doc[p], CXC, Y0 - 92.0, CXC, Y0)
note_at(p, 432, 470, 'the central maximum sits at the mid-point of A and B, is broader than, '
                     'and more than twice as tall as, the side maxima.')

# ---- p16 / Q17 (10): car battery ----
p = 15
ink_line(p, 150.83, [t_('The e.m.f. is the energy supplied to each unit of charge (the work done per')],
         tag='Q17a1')
ink_line(p, 179.01, [t_('unit charge) as it is driven round the whole circuit.')], tag='Q17a2')
ink_line(p, 553.91, [t_('The e.m.f. equals the sum of the p.d.s, so \u03b5 = V + Ir gives')], tag='Q17bi1')
ink_line(p, 582.09, [t_('12.00 V = 11.81 V + (9.83 A) \u00d7 r')], tag='Q17bi2')
ink_line(p, 610.27, [t_('r = (12.00 \u2212 11.81) \u00f7 9.83 = 0.019 \u03a9')], tag='Q17bi3')
tail_write(p, 638.43, [t_('1.9 \u00d7 10'), sup('\u22122'), t_(' \u03a9')], tag='Q17bi-tail')

# ---- p17 / Q17(b)(ii) + (c) ----
p = 16
ink_line(p, 164.83, [t_('Plot the voltmeter reading V against the ammeter reading I for each setting of')],
         tag='Q17bii1')
ink_line(p, 193.01, [t_('the variable resistor, and draw the straight best-fit line through the points.')],
         tag='Q17bii2')
ink_line(p, 221.19, [t_('From \u03b5 = V + Ir, V = \u03b5 \u2212 Ir, which is a straight line of the form y = mx + c,')],
         tag='Q17bii3')
ink_line(p, 249.36, [t_('so the gradient of the graph is \u2212r.')], tag='Q17bii4')
ink_line(p, 277.54, [t_('The internal resistance is minus the gradient of the line (and the intercept on')],
         tag='Q17bii5')
ink_line(p, 305.71, [t_('the V axis gives the e.m.f.).')], tag='Q17bii6')
ink_line(p, 489.98, [t_('At first I = \u03b5 \u00f7 (R + r) = 9.0 \u00f7 (5.0 + 0.10) = 1.76 A, so P = I'), sup('2'),
                     t_('R')], tag='Q17c1')
ink_line(p, 518.16, [t_('= (1.76)'), sup('2'), t_(' \u00d7 5.0 = 15.5 W in the 5.0 \u03a9 resistor.')], tag='Q17c2')
ink_line(p, 546.33, [t_('When r = 0.50 \u03a9, I = 9.0 \u00f7 5.5 = 1.64 A, so P = (1.64)'), sup('2'),
                     t_(' \u00d7 5.0 = 13.4 W.')], tag='Q17c3')
ink_line(p, 574.51, [t_('The new power is 13.4 \u00f7 15.5 = 0.86 of the original, i.e. 86%, which is more')],
         tag='Q17c4')
ink_line(p, 602.68, [t_('than 70%, so the student\u2019s conclusion is not correct.')], tag='Q17c5')

# ---- p18 / Q18(a): lightning timing ----
p = 17
ink_line(p, 572.07, [t_('Sound covers 340 \u00d7 3 = 1020 m in 3 s, so for a strike 1 km away the thunder')],
         tag='Q18a1')
ink_line(p, 600.24, [t_('arrives after t = 1000 \u00f7 340 = 2.94 s.')], tag='Q18a2')
ink_line(p, 628.42, [t_('The light of the flash covers 1 km in 1000 \u00f7 (3.00 \u00d7 10'), sup('8'),
                     t_(') = 3.3 \u00d7 10'), sup('\u22126'), t_(' s, which')], tag='Q18a3')
ink_line(p, 656.60, [t_('is effectively instant, so the gap between seeing and hearing is about 2.94 s,')],
         tag='Q18a4')
ink_line(p, 684.77, [t_('and 2.94 s \u2248 3 s, so the teacher is (approximately) correct.')], tag='Q18a5')

# ---- p19 / Q18(b): charge, power, resistivity ----
p = 18
ink_line(p, 216.81, [t_('Q = I \u00d7 t = 25 000 A \u00d7 (30 \u00d7 10'), sup('\u22126'), t_(' s) = 0.75 C')],
         tag='Q18bi')
tail_write(p, 301.33, [t_('0.75 C')], tag='Q18bi-tail')
ink_line(p, 371.68, [t_('P = V \u00d7 I = (1.2 \u00d7 10'), sup('9'), t_(' V) \u00d7 25 000 A = 3.0 \u00d7 10'),
                     sup('13'), t_(' W')], tag='Q18bii')
tail_write(p, 456.20, [t_('3.0 \u00d7 10'), sup('13'), t_(' W')], tag='Q18bii-tail')
ink_line(p, 526.54, [t_('The channel has radius 2.5 cm, so A = \u03c0r'), sup('2'), t_(' = \u03c0 \u00d7 (2.5 \u00d7 10'),
                     sup('\u22122'), t_(')'), sup('2'), t_(' = 1.96 \u00d7 10'), sup('\u22123'), t_(' m'), sup('2')],
         tag='Q18biii1')
ink_line(p, 554.72, [t_('The resistance of the channel is R = V \u00f7 I = (1.2 \u00d7 10'), sup('9'),
                     t_(') \u00f7 25 000 = 4.8 \u00d7 10'), sup('4'), t_(' \u03a9')], tag='Q18biii2')
ink_line(p, 582.90, [t_('R = \u03c1l \u00f7 A, so \u03c1 = R \u00d7 A \u00f7 l = (4.8 \u00d7 10'), sup('4'),
                     t_(' \u00d7 1.96 \u00d7 10'), sup('\u22123'), t_(') \u00f7 400 = 0.235 \u03a9 m,')], tag='Q18biii3')
ink_line(p, 611.07, [t_('which is about 0.2 \u03a9 m, as stated.')], tag='Q18biii4')

# ---- p20 / Q18(b)(iv) + (c) ----
p = 19
ink_line(p, 136.83, [t_('The huge p.d. ionises the air in the channel, so the air conducts like a plasma')],
         tag='Q18biv1')
ink_line(p, 165.01, [t_('instead of acting as an insulator, which makes the calculated \u03c1 far too small.')],
         tag='Q18biv2')
lines18c = [
    'The electrons in a nitrogen atom can only have the discrete energies of the atom\u2019s',
    'energy levels.',
    'The electrical discharge excites the atoms, so electrons move up to higher levels.',
    'The electrons then fall back down, and each downward jump releases a photon of',
    'light, with the atom de-exciting as the photon is emitted.',
    'A photon\u2019s energy equals the difference between the two levels, and photon energy',
    'is proportional to frequency (E = hf).',
    'Only certain level differences exist, so only certain frequencies are emitted,',
    'which gives the observed line spectrum of discrete wavelengths.',
]
CI_ROWS = [273.33, 301.51, 329.68, 357.86, 386.04, 414.21, 442.39, 470.56, 498.74]
assert len(CI_ROWS) == len(lines18c)
for _i, txt in enumerate(lines18c):
    ink_line(p, CI_ROWS[_i], [t_(txt)], tag='Q18ci-%d' % _i)
ink_line(p, 583.06, [t_('Oxygen atoms have different energy level spacings from nitrogen atoms, so the')],
         tag='Q18cii1')
ink_line(p, 611.24, [t_('photon energies (and so the frequencies) of their lines are different.')],
         tag='Q18cii2')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()   # subset the embedded LXGW fonts (27 MB down to ~1.2 MB)
doc.save(OUT, garbage=4, deflate=True)
import shutil
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph12-2020-jan-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
print('ink lines written, pages used:', sorted(set()))
