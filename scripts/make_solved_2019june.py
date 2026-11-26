"""Solved paper for Edexcel WPH01/01 June 2019 (Physics on the Go).

Method carried over from the January 2019 build, with the dotted-line
placement corrected - every line of ink is measured from its true rendered
pixels and placed so its ink bottom sits about 3 pt above the dots of its
row (a bit above, never touching, never floating). Every number is
recomputed with asserts. No em dashes, no en dashes, no colons anywhere.
"""
import fitz
import math
import os
import re
import subprocess
import numpy as np

SRC = '/home/z/my-project/work/june2019/qp.pdf'
MSF = '/home/z/my-project/work/sources/wph01-2019-june-ms.pdf'
OUT = '/home/z/my-project/download/wph01-2019-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
TEXDIR = '/home/z/my-project/work/tex3'

INK = (0.078, 0.161, 0.522)          # dark blue #142985

INK_X = 67.5                          # answer text left edge (main text column)
RIGHT = 545.0                         # dotted rows run to about 552
DOT_TOP_OFF = 0.0                     # dot items start exactly at row y0
GAP_BELOW = 3.0                       # ink bottom -> dot tops of its row
GAP_ABOVE = 2.4                       # ink top -> obstacle above
MIN_GAP_BELOW = 1.8                   # never tighter than this
MAX_GAP_BELOW = 4.6
PITCH = 28.2                          # printed row pitch
SIZE_HAND = 11.5

doc = fitz.open(SRC)
msdoc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)

# =====================================================================
# identity checks
# =====================================================================
assert len(doc) == 24, f'unexpected page count {len(doc)}'
_all_ms = ''.join(p.get_text() for p in msdoc)
assert 'January 2019' not in _all_ms[:400]
assert 'June 2019' in _all_ms[:400] and 'WPH01' in _all_ms[:400]
assert re.findall(r'Publications Code (WPH01_\d+_MS_\d+)', _all_ms) == ['WPH01_01_MS_1906']

import csv, io
_r = subprocess.run(['tesseract', '/home/z/my-project/work/june2019/qpp-01.png', 'stdout',
                     '--psm', '4'], capture_output=True, text=True)
_ocr1 = _r.stdout
assert 'Tuesday 14 May 2019' in _ocr1, 'cover date not found'
assert 'Physics on the Go' in _ocr1, 'paper title not found'
assert 'WPHO1/01' in _ocr1 or 'WPH01/01' in _ocr1, 'paper reference not found'

MARKS = {11: 5, 12: 6, 13: 11, 14: 10, 15: 11, 16: 12, 17: 15}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
for _m in re.finditer(r'Total for question (\d+)\s+(\d+)', _all_ms):
    _q, _mk = int(_m.group(1)), int(_m.group(2))
    if _q in MARKS:
        assert MARKS[_q] == _mk, f'Q{_q} ms total {_mk} vs {MARKS[_q]}'

# =====================================================================
# every number recomputed with code
# =====================================================================
_g = 9.81
# 13(a) X decelerates 12 -> 0 in 6 s
assert abs((0 - 12) / 6 - (-2)) < 1e-9
# 13(b) overtake, X s=12t - t^2 (u=12, a=-2), Y s=2t^2 (a=4)
assert abs((12 * 4 - 4**2) - (2 * 4**2)) < 1e-9          # both 32 m
assert abs(12 / 3 - 4.0) < 1e-9
# 14(a) weight of sphere and disc
_m_dis = 788 * 1.77e-6
assert abs(_m_dis - 1.39476e-3) < 1e-9
assert abs(_m_dis * _g - 0.013683) < 1e-5                # -> 0.014 N
# 15(a) fall from net height 0.910 m, range 11.9 m
_t_a = math.sqrt(2 * 0.910 / _g)
assert abs(_t_a - 0.430726) < 1e-5
assert abs(11.9 / _t_a - 27.63) < 0.01                   # -> 27.6, about 30
# 15(b) rise 0.910 - 0.400 = 0.510 m
_u_v = math.sqrt(2 * _g * 0.510)
assert abs(_u_v - 3.16326) < 1e-4                        # -> 3.16, about 3
# 15(c) Pythagoras with 27.6 and 3.16 (values as used in (a) and (b))
_v_c = math.sqrt(27.6**2 + 3.16**2)
assert abs(_v_c - 27.781) < 1e-2                         # -> 27.8, 28 (2 s.f.)
_th = math.degrees(math.atan(3.16 / 27.6))
assert abs(_th - 6.531) < 1e-2                           # -> 6.5 degrees
# 16(b) wire over the nail at 70 degrees
_tens = (10.8 / 2) / math.cos(math.radians(70))
assert abs(_tens - 15.786) < 0.01                        # -> 15.8 N
_stress = _tens / 3.3e-7
assert abs(_stress - 4.78e7) / 4.78e7 < 0.01             # -> 4.8e7 Pa
_strain = _stress / 1.3e11
assert abs(_strain - 3.68e-4) / 3.68e-4 < 0.01           # -> 3.7e-4
_dx = _strain * 0.70
assert abs(_dx - 2.576e-4) < 1e-7                        # -> 2.6e-4 m = 0.26 mm
assert _dx * 1000 < 1.0                                  # safe
# 17(a) estimate, average force about 3 N over 0.28 m
assert abs(3 * 0.28 - 0.84) < 1e-9
# 17(b) height gain 1.2 sin 7, m = 153 g
_dh = 1.2 * math.sin(math.radians(7.0))
assert abs(_dh - 0.146238) < 1e-5
assert abs(0.153 * _g * _dh - 0.21953) < 1e-4            # -> 0.22 J
# 17(d)(i) max kinetic energy at 1.3 m/s
assert abs(0.5 * 0.153 * 1.3**2 - 0.129285) < 1e-6       # -> 0.13 J

# =====================================================================
# lint - the user rule - no em dashes, no en dashes, no colons
# =====================================================================
def lint(s, kind):
    for bad, name in ((':', 'colon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
        assert bad not in s, f'{name} in {kind} - {s!r}'
    return s

# =====================================================================
# mark scheme MCQ answers + reasoned double lock
# =====================================================================
REASONED = {1: 'B', 2: 'A', 3: 'C', 4: 'C', 5: 'D', 6: 'B', 7: 'C', 8: 'B', 9: 'C', 10: 'C'}
_seq = re.findall(r'The only correct answer is ([A-D])', _all_ms)
assert len(_seq) == 10 and {i + 1: a for i, a in enumerate(_seq)} == REASONED, _seq
MS_ANSWERS = REASONED

# =====================================================================
# dotted rows of the printed answer areas (surveyed on the vector dots,
# then asserted live against the drawings of this very file)
# =====================================================================
SURVEYED_ROWS = {
    7:  [216.6, 244.8, 315.1, 343.3, 413.6, 441.8, 536.2, 564.4, 592.6, 620.6],
    8:  [353.5, 381.7, 409.9, 438.0, 466.2, 494.4, 522.6, 550.8, 578.9, 607.1,
         635.3, 663.5, 691.7],
    9:  [486.2, 514.4, 542.6, 570.7, 598.9, 627.1],
    10: [112.6, 140.6, 168.8, 197.0, 225.2, 253.4, 281.5, 309.7, 337.9,
         460.4, 488.5, 516.7, 544.9, 573.1, 601.3, 629.4, 657.6, 685.8],
    12: [128.3, 156.4, 184.3, 212.3, 240.4, 268.3, 296.3,
         424.4, 451.9, 479.5, 507.0, 534.5, 562.0],
    13: [313.2, 341.4, 369.6, 397.8, 425.9, 454.1, 482.3, 510.5],
    14: [126.5, 154.7, 182.9, 211.1, 239.2,
         309.6, 337.7, 365.9, 394.1, 422.3, 450.5, 478.6, 506.8, 535.0, 563.2],
    15: [381.5, 409.7, 437.9, 466.0, 494.2, 522.4, 550.6, 578.8, 606.8, 635.0,
         663.2, 691.4],
    16: [365.6, 393.7, 421.9, 450.1, 478.3, 506.5, 534.6, 562.8, 591.0, 619.2,
         647.4, 675.5, 703.7],
    17: [459.0, 487.2, 515.3, 543.5, 571.7, 599.9],
    18: [244.7, 272.9, 301.1, 329.2, 357.4, 385.6],
    19: [188.5, 216.6, 244.8, 273.0, 301.2, 329.4, 357.5, 385.7, 413.9, 442.1,
         584.3, 612.5, 640.7, 668.9],
    20: [274.4, 302.6, 330.8, 359.0, 387.2, 415.3, 443.5, 471.7, 499.9, 528.1],
}

def detect_dot_rows(pno):
    ys = {}
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width <= 2.0 and r.height <= 2.0:
            ys.setdefault(round(r.y0, 1), 0)
            ys[round(r.y0, 1)] += 1
    return sorted(y for y, n in ys.items() if n >= 100)

for _pno, _rows in SURVEYED_ROWS.items():
    live = detect_dot_rows(_pno)
    for r in _rows:
        assert any(abs(r - x) < 0.6 for x in live), f'row {r} not found on page idx {_pno}'
    assert len(live) == len(_rows), f'page idx {_pno} rows {live} vs surveyed {_rows}'

ROWS = SURVEYED_ROWS

# tail answer labels (y0 of the dots on the label line, value baseline, x start)
TAILS = {
    ('Time =', 10):                 {'dots': 366.12},
    ('Weight of sphere and disc =', 12): {'dots': 324.36},
    ('Initial velocity =', 14):     {'dots': 591.24},
    ('Angle to horizontal =', 14):  {'dots': 619.44},
    ('Work done =', 17):            {'dots': 627.96},
    ('Transfer to gravitational potential energy =', 18): {'dots': 413.76},
    ('Maximum kinetic energy =', 19): {'dots': 696.96},
}
for _k, _v in TAILS.items():
    _pno, _y = _k[1], _v['dots']
    _found = [d for d in doc[_pno].get_drawings()
              if abs(d['rect'].y0 - _y) < 0.6 and d['rect'].x0 > 436 and d['rect'].width < 3]
    assert len(_found) > 30, f'tail dots for {_k[0]} not found'
TAIL_X = 439.0                            # values start after the printed '='

# =====================================================================
# printed ink bands per page (obstacles), from the untouched original
# =====================================================================
DPI = 300
S = DPI / 72.0

def page_bands(pno):
    pm = doc[pno].get_pixmap(matrix=fitz.Matrix(S, S), colorspace=fitz.csGRAY)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width).astype(int)
    x0, x1 = int(45 * S), int(546 * S)
    sub = a[:, x0:x1]
    darkrow = (sub < 165).sum(axis=1)
    bands = []
    inb = False
    for y, c in enumerate(darkrow):
        if c > 2 and not inb:
            inb, yb = True, y
        elif c <= 2 and inb:
            inb = False
            if (y - yb) / S >= 3.0:
                cols = (sub[yb:y] < 165).sum(axis=0)
                xs = np.where(cols > 0)[0]
                bands.append((yb / S, y / S, 45 + xs[0] / S, 45 + xs[-1] / S))
    return [(round(a0, 1), round(b0, 1), round(c0, 1), round(d0, 1)) for a0, b0, c0, d0 in bands]

BANDS = {p: page_bands(p) for p in range(len(doc))}

def obstacle_above(pno, x0, x1, y_top, floor):
    """bottom of the nearest printed ink (or dot row) above the wanted top."""
    lim = floor
    for (b0, b1, c0, c1) in BANDS[pno]:
        if b1 <= y_top + 0.5 and c1 > x0 - 1 and c0 < x1 + 1:
            lim = max(lim, b1)
    for r in STAMPED.get(pno, []):
        if r.y1 <= y_top + 0.5 and r.x1 > x0 - 1 and r.x0 < x1 + 1:
            lim = max(lim, r.y1)
    for yy in DOT_Y_ALL.get(pno, []):
        if yy + 0.5 <= y_top + 0.5 and y_top - yy < PITCH + 2:
            lim = max(lim, yy + 0.5)
    return lim

def obstacle_below(pno, x0, x1, y_bottom, ceil_=841.0):
    top = ceil_
    for (b0, b1, c0, c1) in BANDS[pno]:
        if b0 >= y_bottom - 0.5 and c1 > x0 - 1 and c0 < x1 + 1:
            top = min(top, b0)
    for r in STAMPED.get(pno, []):
        if r.y0 >= y_bottom - 0.5 and r.x1 > x0 - 1 and r.x0 < x1 + 1:
            top = min(top, r.y0)
    return top

STAMPED = {}
DOT_Y_ALL = {}
for _p, _rows in ROWS.items():
    DOT_Y_ALL[_p] = list(_rows)
for _k, _v in TAILS.items():
    DOT_Y_ALL.setdefault(_k[1], []).append(_v['dots'])

# =====================================================================
# ink measurement for prose lines (true pixel bbox of each string)
# =====================================================================
_scratch = fitz.open()
_sp = _scratch.new_page(width=700, height=200)
_MEAS_CACHE = {}

def hand_ink(text, size=SIZE_HAND):
    """(width, asc, desc) of the true ink box, baseline at y=150."""
    key = (text, size)
    if key in _MEAS_CACHE:
        return _MEAS_CACHE[key]
    p = _scratch[0]
    p.insert_text((40, 150), text, fontsize=size, fontname='wkM', fontfile=MED, color=INK)
    Z = 6
    pm = p.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(30, 100, 660, 190))
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
    gray = a.mean(axis=2)
    ys, xs = np.where(gray < 200)
    assert len(xs), f'empty ink for {text!r}'
    x0, x1 = xs[0] / Z + 30, xs[-1] / Z + 30
    y0, y1 = ys[0] / Z + 100, ys[-1] / Z + 100
    out = (x1 - x0, 150 - y0, y1 - 150)
    _MEAS_CACHE[key] = out
    return out

# =====================================================================
# LaTeX snippet compiler - ink measured from rendered pixels
# =====================================================================
os.makedirs(TEXDIR, exist_ok=True)
TEXDOCS = {}

class TexDoc:
    def __init__(self, name, lines, size=10):
        self.name = name
        self.lines = [lint(ln, 'tex ' + name) for ln in lines]
        self.size = size
        self.pdf = None
        self.meas = []

    def compile(self):
        tex = [
            f'\\documentclass[{self.size}pt]{{article}}',
            '\\usepackage{amsmath}',
            '\\usepackage[paperwidth=620pt, paperheight=200pt, margin=6pt]{geometry}',
            '\\usepackage{xcolor}',
            '\\definecolor{ink}{HTML}{142985}',
            '\\pagestyle{empty}',
            '\\setlength{\\parindent}{0pt}',
            '\\setlength{\\topskip}{0pt}',
            '\\setlength{\\parskip}{0pt}',
            '\\begin{document}',
            '\\color{ink}',
        ]
        for ln in self.lines:
            tex.append('$' + ln + '$')
            tex.append('\\newpage')
        tex.append('\\end{document}')
        src = os.path.join(TEXDIR, self.name + '.tex')
        with open(src, 'w') as f:
            f.write('\n'.join(tex) + '\n')
        r = subprocess.run(['tectonic', self.name + '.tex'], cwd=TEXDIR,
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError(f'tectonic failed for {self.name}\n{r.stderr[-1500:]}')
        self.pdf = fitz.open(os.path.join(TEXDIR, self.name + '.pdf'))
        assert self.pdf.page_count == len(self.lines), \
            f'{self.name} - {self.pdf.page_count} pages for {len(self.lines)} snippets'
        Z = 6
        for pno in range(self.pdf.page_count):
            page = self.pdf[pno]
            pm = page.get_pixmap(matrix=fitz.Matrix(Z, Z))
            arr = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n)
            gray = arr[:, :, :3].mean(axis=2)
            dark = gray < 200
            cols = dark.sum(axis=0)
            rws = dark.sum(axis=1)
            xs = np.where(cols > 0)[0]
            ys = np.where(rws > 0)[0]
            assert len(xs) and len(ys), f'{self.name} snippet {pno} rendered empty'
            x0, x1 = xs[0] / Z, xs[-1] / Z
            y0, y1 = ys[0] / Z, ys[-1] / Z
            ink = fitz.Rect(x0, y0, x1 + 0.5, y1 + 0.5)
            ink_h = ink.y1 - ink.y0
            if len(self.lines[pno]) > 60:
                assert ink_h < 0.62 * self.size + 9.0, \
                    f'{self.name} snippet {pno} too tall ({ink_h:.1f} pt) - wrapped?'
            self.meas.append(ink)
        return self

    def stamp(self, pno, i, x_left, ink_bottom):
        ink = self.meas[i]
        h = ink.y1 - ink.y0
        rect = fitz.Rect(x_left, ink_bottom - h, x_left + (ink.x1 - ink.x0), ink_bottom)
        page = doc[pno]
        page.show_pdf_page(rect, self.pdf, i, clip=ink)
        return rect


def texdoc(name, lines, size=10):
    t = TexDoc(name, lines, size)
    TEXDOCS[name] = t
    return t

# =====================================================================
# SECTION B - every maths part, full LaTeX working
# =====================================================================
texdoc('q13a', [
    r'\text{X starts at time } = 0 \text{ with an initial velocity of } 12\ \mathrm{m\,s^{-1}}',
    r'\text{its velocity decreases at a steady rate (a uniform deceleration) until it comes to}',
    r'\text{rest at } 6\ \mathrm{s}',
    r'\text{the deceleration is constant. } a = \frac{0 - 12}{6} = -2\ \mathrm{m\,s^{-2}} \text{ (a deceleration of } 2\ \mathrm{m\,s^{-2}}\text{)}',
])
texdoc('q13b', [
    r'\text{from the graph, X has } u = 12\ \mathrm{m\,s^{-1}} \text{ and } a = -2\ \mathrm{m\,s^{-2}} \text{ (from (a)), and Y}',
    r'\text{starts from rest with a gradient of } \frac{8 - 0}{2} = 4\ \mathrm{m\,s^{-2}}',
    r'\text{Y overtakes X when they have travelled the same distance in the same time, so } s_{X} = s_{Y}',
    r'\text{using } s = ut + \tfrac{1}{2}at^{2} \text{ for X. } s_{X} = 12t + \tfrac{1}{2}(-2)t^{2} = 12t - t^{2}',
    r'\text{using } s = ut + \tfrac{1}{2}at^{2} \text{ for Y. } s_{Y} = 0 \times t + \tfrac{1}{2}(4)t^{2} = 2t^{2}',
    r'12t - t^{2} = 2t^{2} \;\Rightarrow\; 12t = 3t^{2}',
    r'\text{dividing by } t \text{ (} t = 0 \text{ is the start, not the overtake). } 12 = 3t',
    r't = \frac{12}{3} = 4.0\ \mathrm{s}',
    r'4.0\ \mathrm{s}',
])
texdoc('q13c', [
    r'\text{the camera records a fixed number of frames per second (for example 25), so the}',
    r'\text{time between frames is known (each frame } = \tfrac{1}{25}\ \mathrm{s} \text{ of elapsed time)}',
    r'\text{place markers a known distance apart along the track, or scale distances off an}',
    r'\text{object of known length that is visible in the recording}',
    r'\text{count the frames the vehicle takes to travel from one marker to the next, which}',
    r'\text{gives the time for that known distance, so the velocity there follows from } v = \frac{d}{t}',
    r'\text{this velocity is instantaneous because the time interval is very small}',
    r'\text{repeating this at many positions gives a velocity for each time (frame count } \times \tfrac{1}{25}\ \mathrm{s} \text{),}',
    r'\text{and plotting velocity against time produces the velocity-time graph}',
])
texdoc('q14a', [
    r'\text{the sphere floats at rest, fully submerged, so the upthrust on it equals its weight}',
    r'\text{read the density of ethanol at } 23\,^{\circ}\mathrm{C} \text{ from the graph (dashed lines). } \rho = 788\ \mathrm{kg\,m^{-3}}',
    r'\text{the upthrust equals the weight of ethanol displaced. } U = m_{\text{displaced}}\,g = \rho V g',
    r'\rho V = 788 \times 1.77 \times 10^{-6} = 1.39 \times 10^{-3}\ \mathrm{kg}',
    r'U = 1.39 \times 10^{-3} \times 9.81 = 0.0137\ \mathrm{N}',
    r'W = U = 0.0137\ \mathrm{N} \approx 0.014\ \mathrm{N} \text{ as required (2 s.f.)}',
    r'0.014\ \mathrm{N}',
])
texdoc('q15a', [
    r'\text{at the net the ball moves horizontally, so its vertical velocity is zero there. the fall}',
    r'\text{from the net to the ground is free fall from rest through the net height } s = 0.910\ \mathrm{m}',
    r'\text{using } s = \tfrac{1}{2}at^{2} \text{ with } a = g \text{ gives } 0.910 = \tfrac{1}{2} \times 9.81 \times t^{2}',
    r't^{2} = \frac{2 \times 0.910}{9.81} = 0.1855 \;\Rightarrow\; t = 0.431\ \mathrm{s}',
    r'\text{horizontally there is no acceleration (air resistance ignored), so the horizontal}',
    r'\text{component of the velocity is constant, and } v_{h} = \frac{11.9}{t}',
    r'v_{h} = \frac{11.9}{0.431} = 27.6\ \mathrm{m\,s^{-1}}',
    r'27.6\ \mathrm{m\,s^{-1}} \approx 30\ \mathrm{m\,s^{-1}} \text{ (1 s.f.) as required}',
])
texdoc('q15b', [
    r'\text{the ball rises from } 0.400\ \mathrm{m} \text{ to } 0.910\ \mathrm{m} \text{, so the vertical rise is } s = 0.510\ \mathrm{m}',
    r'\text{at the highest point (the net) the vertical velocity is zero, so using } v^{2} = u^{2} + 2as',
    r'0 = u^{2} - 2 \times 9.81 \times 0.510',
    r'u = \sqrt{2 \times 9.81 \times 0.510} = \sqrt{10.0} = 3.16\ \mathrm{m\,s^{-1}}',
    r'3.16\ \mathrm{m\,s^{-1}} \approx 3\ \mathrm{m\,s^{-1}} \text{ as required}',
])
texdoc('q15c', [
    r'\text{the horizontal and vertical motions are independent, so the initial speed follows}',
    r'\text{from Pythagoras with the two components found in (a) and (b)}',
    r'v^{2} = v_{h}^{2} + u_{v}^{2} = 27.6^{2} + 3.16^{2} = 761.8 + 10.0 = 771.8',
    r'v = \sqrt{771.8} = 27.8\ \mathrm{m\,s^{-1}}',
    r'v = 28\ \mathrm{m\,s^{-1}} \text{ (2 s.f.)}',
    r'\text{the angle is the direction of the resultant velocity above the horizontal, so the}',
    r'\text{vertical component is opposite and the horizontal adjacent. } \tan\theta = \frac{u_{v}}{v_{h}}',
    r'\theta = \tan^{-1}\!\left(\frac{3.16}{27.6}\right) = 6.5^{\circ}',
    r'28\ \mathrm{m\,s^{-1}}',
    r'6.5^{\circ}',
])
texdoc('q16b', [
    r'\text{the picture hangs symmetrically, so each side of the wire carries half of the weight.}',
    r'\text{the downward force on each side is } \frac{10.8}{2} = 5.4\ \mathrm{N}',
    r'\text{resolve along the wire. the component of the tension along the vertical balances this}',
    r'\text{force, so } T\cos 70^{\circ} = 5.4\ \mathrm{N}',
    r'T = \frac{5.4}{\cos 70^{\circ}} = 15.8\ \mathrm{N}',
    r'\text{stress} = \frac{\text{force}}{\text{area}} = \frac{15.8}{3.3 \times 10^{-7}} = 4.8 \times 10^{7}\ \mathrm{Pa}',
    r'\text{Young modulus } E = \frac{\text{stress}}{\text{strain}} \;\Rightarrow\; \text{strain} = \frac{4.8 \times 10^{7}}{1.3 \times 10^{11}} = 3.7 \times 10^{-4}',
    r'\text{strain} = \frac{\text{extension}}{\text{original length}} \;\Rightarrow\; \Delta x = 3.7 \times 10^{-4} \times 0.70',
    r'\Delta x = 2.6 \times 10^{-4}\ \mathrm{m} = 0.26\ \mathrm{mm}',
    r'0.26\ \mathrm{mm} < 1\ \mathrm{mm} \text{, so the extension stays well within the safety limit}',
    r'\text{and it would be safe to use this copper wire}',
])
texdoc('q17a', [
    r'\text{work done } = \text{ area under the force-distance graph}',
    r'\text{the graph rises steeply to about } 2.4\ \mathrm{N} \text{ within the first } 0.05\ \mathrm{m} \text{, then climbs gently}',
    r'\text{to about } 4.8\ \mathrm{N} \text{ at } 0.28\ \mathrm{m} \text{. its area is close to a rectangle of height equal to the}',
    r'\text{average force, about } 3\ \mathrm{N} \text{ (dashed line on the graph), over the full } 0.28\ \mathrm{m}',
    r'W = F \times d = 3 \times 0.28 = 0.84\ \mathrm{J}',
    r'\text{(an estimate between } 0.8\ \mathrm{J} \text{ and } 0.9\ \mathrm{J} \text{ is acceptable)}',
    r'0.84\ \mathrm{J}',
])
texdoc('q17b', [
    r'\text{the car moves } 1.2\ \mathrm{m} \text{ along the slope, so the height gained is the vertical component}',
    r'\text{of that distance (dashed line on the diagram). } \Delta h = 1.2\sin 7.0^{\circ} = 0.146\ \mathrm{m}',
    r'\text{convert the mass into kg first. } m = 153\ \mathrm{g} = 0.153\ \mathrm{kg}',
    r'\Delta E_{\text{grav}} = mg\Delta h = 0.153 \times 9.81 \times 0.146',
    r'\Delta E_{\text{grav}} = 0.22\ \mathrm{J} \text{ (2 s.f.)}',
    r'0.22\ \mathrm{J}',
])
texdoc('q17di', [
    r'\text{convert the mass first. } m = 153\ \mathrm{g} = 0.153\ \mathrm{kg}',
    r'E_{k} = \tfrac{1}{2}mv^{2} = \tfrac{1}{2} \times 0.153 \times 1.3^{2}',
    r'E_{k} = 0.13\ \mathrm{J} \text{ (2 s.f.)}',
    r'0.13\ \mathrm{J}',
])

# ---- small blue labels for the printed graphs and diagrams ----
texdoc('glabels', [
    r'23',
    r'788',
    r'P',
    r'E',
    r'Y',
    r'\Delta h',
    r'\text{average force } \approx 3\ \mathrm{N}',
], 9)
texdoc('fbd', [r'U', r'D', r'W'], 10.5)

for _name, _t in TEXDOCS.items():
    _t.compile()
print(f'compiled {len(TEXDOCS)} LaTeX snippets')

# =====================================================================
# placement engine - ink bottom a bit above the dots, verified
# =====================================================================
GAPLOG = []

def place_ink(pno, x_left, h, desc, want_bottom, what):
    """place ink of height h with bottom at want_bottom; raise if crowded above."""
    top = want_bottom - h
    lim = obstacle_above(pno, x_left, x_left + 470.0, top, row_y1(pno, want_bottom) - PITCH + 1.2)
    if top < lim + GAP_ABOVE:
        top = lim + GAP_ABOVE
        want_bottom = top + h
    rect = fitz.Rect(x_left, top, x_left + 470.0, want_bottom)
    rect = fitz.Rect(x_left, top, x_left + 470.0, want_bottom)  # width set by caller
    return top, want_bottom

def row_y1(pno, want_bottom):
    # find the dot row this ink belongs to (the first dots below want_bottom)
    cands = [y for y in DOT_Y_ALL.get(pno, []) if y >= want_bottom - 0.5]
    return min(cands) if cands else want_bottom + PITCH

def check_row_gap(pno, rect, dot_y, what):
    dot_top = dot_y + DOT_TOP_OFF
    gap = dot_top - rect.y1
    assert MIN_GAP_BELOW <= gap <= MAX_GAP_BELOW, \
        f'{what} gap to dots {gap:.2f} (rect y1 {rect.y1:.1f}, dots {dot_top:.1f})'
    lim = obstacle_above(pno, rect.x0, rect.x1, rect.y0, dot_y - PITCH + 1.0)
    assert rect.y0 >= lim + GAP_ABOVE - 0.6, \
        f'{what} top {rect.y0:.1f} vs obstacle {lim:.1f}'
    assert rect.x1 <= RIGHT + 1.0, f'{what} overflows right to {rect.x1:.1f}'
    GAPLOG.append((pno + 1, what, round(gap, 2)))
    STAMPED.setdefault(pno, []).append(fitz.Rect(rect.x0, rect.y0, rect.x1, rect.y1))

def stamp_tex_row(pno, name, i, dot_y, x=INK_X):
    t = TEXDOCS[name]
    ink = t.meas[i]
    h = ink.y1 - ink.y0
    bottom = dot_y + DOT_TOP_OFF - GAP_BELOW
    top = bottom - h
    lim = obstacle_above(pno, x, x + (ink.x1 - ink.x0), top, dot_y - PITCH + 1.0)
    if top < lim + GAP_ABOVE:
        top = lim + GAP_ABOVE
        bottom = top + h
    assert bottom <= dot_y - MIN_GAP_BELOW, f'{name} line {i} dropped onto dots'
    w = ink.x1 - ink.x0
    assert w <= RIGHT - x + 2, f'{name} line {i} too wide ({w:.0f} pt)'
    rect = t.stamp(pno, i, x, bottom)
    rect2 = fitz.Rect(x, bottom - h, x + w, bottom)
    GAPLOG.append((pno + 1, f'{name}[{i}]', round(dot_y - bottom, 2)))
    STAMPED.setdefault(pno, []).append(rect2)
    return rect2

def stamp_hand_row(pno, dot_y, text, x=INK_X, size=SIZE_HAND):
    lint(text, f'hand p{pno + 1}')
    w, asc, desc = hand_ink(text, size)
    bottom = dot_y + DOT_TOP_OFF - GAP_BELOW
    top = bottom - (asc + desc)
    lim = obstacle_above(pno, x, x + w, top, dot_y - PITCH + 1.0)
    if top < lim + GAP_ABOVE:
        top = lim + GAP_ABOVE
        bottom = top + asc + desc
    assert bottom <= dot_y - MIN_GAP_BELOW, f'hand line onto dots - {text[:40]!r}'
    baseline = bottom - desc
    assert w <= RIGHT - x + 2, f'hand line too wide ({w:.0f} pt) - {text[:40]!r}'
    doc[pno].insert_text((x, baseline), text, fontsize=size,
                         fontname='wkM', fontfile=MED, color=INK)
    GAPLOG.append((pno + 1, text[:28], round(dot_y - bottom, 2)))
    STAMPED.setdefault(pno, []).append(fitz.Rect(x, bottom - asc - desc, x + w, bottom))

def stamp_tail(pno, name, i, tail_key, x=TAIL_X):
    """final answer after a printed label, baseline matched to the printed text."""
    dots_y = TAILS[tail_key]['dots']
    t = TEXDOCS[name]
    ink = t.meas[i]
    baseline = dots_y - 0.5
    bottom = baseline + 0.4          # these values have no descenders
    h = ink.y1 - ink.y0
    rect = t.stamp(pno, i, x, bottom)
    GAPLOG.append((pno + 1, f'{name} tail', round(dots_y - bottom, 2)))
    STAMPED.setdefault(pno, []).append(fitz.Rect(x, bottom - h, x + (ink.x1 - ink.x0), bottom))

# =====================================================================
# MCQ crosses at the exact centres of the printed boxes
# =====================================================================
MCQ_BOXES = {
    1:  (1, 60.5, [206.4, 230.4, 254.4, 278.4]),
    2:  (1, 60.5, [554.4, 578.4, 602.4, 626.4]),
    3:  (2, 64.9, [254.4, 278.4, 302.4, 326.5]),
    4:  (2, 64.9, [650.5, 686.5, 710.5, 734.5]),
    5:  (3, 60.5, [146.4, 170.4, 194.4, 218.4]),
    6:  (3, 60.5, [362.4, 410.4, 458.4, 506.4]),
    7:  (4, None, {('A',): (266.4, 194.5), ('B',): (266.4, 367.3),
                   ('C',): (362.5, 194.5), ('D',): (362.5, 367.3)}),
    8:  (4, 64.9, [650.5, 674.5, 698.5, 722.5]),
    9:  (5, 60.5, [278.4, 374.4, 470.4, 566.4]),
    10: (6, 64.9, [158.4, 290.4, 422.5, 554.5]),
}

def detect_boxes(pno):
    squares = []
    for d in doc[pno].get_drawings():
        r = d['rect']
        if d['type'] == 's' and 5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 \
                and abs(r.width - r.height) < 2.5:
            squares.append((round(r.y0, 1), round(r.x0, 1)))
    return sorted(squares)

for q, (pno, xcol, rows) in MCQ_BOXES.items():
    live = detect_boxes(pno)
    letter = MS_ANSWERS[q]
    if isinstance(rows, dict):
        y0, x0 = rows[(letter,)]
        assert (y0, x0) in live, f'Q{q} box {(y0, x0)} not among detected {live}'
    else:
        idx = 'ABCD'.index(letter)
        y0 = rows[idx]
        x0 = xcol
        assert any(abs(y0 - ly) < 0.6 and abs(x0 - lx) < 0.6 for ly, lx in live), \
            f'Q{q} box ({x0},{y0}) not among detected {live}'
    page = doc[pno]
    cx, cy = x0 + 5.2, y0 + 5.2
    a = 2.9
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)
    STAMPED.setdefault(pno, []).append(fitz.Rect(cx - a, cy - a, cx + a, cy + a))
print('MCQ crosses placed')

# =====================================================================
# MCQ one-line notes, typeset and parked under each total line
# =====================================================================
texdoc('mcq1', [r'\text{Pa s is the unit of viscosity. } \mathrm{Pa\,s = N\,m^{-2}\,s = (kg\,m\,s^{-2})\,m^{-2}\,s = kg\,m^{-1}\,s^{-1}} \text{, so B}'], 9)
texdoc('mcq2', [r'\text{40 N stretches the specimen 2.0 cm, so 60 N stretches it 3.0 cm. original length } = 9.0 - 3.0 = 6.0\ \mathrm{cm} \text{, so A}'], 9)
texdoc('mcq3', [r'\text{malleable means the clay keeps each new shape it is pressed into. brittle cracks, ductile is for wires, so C}'], 9)
texdoc('mcq4', [r'\text{each spring still feels the full force } F \text{ and stores } E \text{, so the pair stores } 2E \text{, which is C}'], 9)
texdoc('mcq5', [r'\text{neither work nor time has a direction, so both are scalars, which is row D}'], 9)
texdoc('mcq6', [r'\text{total work } = 150 \times 2.1 \times 36 \text{ over } 122\ \mathrm{s} \text{, and } P = \frac{W}{t} \text{ gives B}'], 9)
texdoc('mcq7', [r'\text{components must lead from the tail of the force to its tip to re-form it, which only C does}'], 9)
texdoc('mcq8', [r'\text{the accelerating floor pushes the passenger forwards, but the body lags, so the fall is backwards. this is B}'], 9)
texdoc('mcq9', [r'\text{the wire pulls up and to the left, the weight acts down, so the hinge force must push right. only C balances}'], 9)
texdoc('mcq10', [r'\text{the gradient starts at zero, grows as the particle speeds up, then stays constant. terminal velocity, so C}'], 9)
for _name, _t in list(TEXDOCS.items()):
    if _name.startswith('mcq') and not _t.pdf:
        _t.compile()

TOTAL_TOPS = {1: (1, 304.9), 2: (1, 653.1), 3: (2, 352.4), 4: (2, 760.6),
              5: (3, 249.4), 6: (3, 532.9), 7: (4, 393.7), 8: (4, 753.4),
              9: (5, 635.8), 10: (6, 629.6)}

def rule_under_total(pno, top):
    """thin wide rule a few pt under the total text."""
    best = None
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width > 200 and r.height < 2.5 and top + 8 < r.y0 < top + 20:
            best = r.y1 if best is None else max(best, r.y1)
    return best

for q in range(1, 11):
    pno, top = TOTAL_TOPS[q]
    t = TEXDOCS[f'mcq{q}']
    ink = t.meas[0]
    h = ink.y1 - ink.y0
    w = ink.x1 - ink.x0
    assert w <= 470, f'mcq{q} note too wide ({w:.0f} pt)'
    rl = rule_under_total(pno, top)
    note_top = (rl + 2.6) if rl else (top + 13.4)
    rect = fitz.Rect(81.0, note_top, 81.0 + w, note_top + h)
    below = obstacle_below(pno, rect.x0, rect.x1, rect.y1)
    assert rect.y1 <= below - 2.2, f'mcq{q} note collides below ({rect.y1:.1f} vs {below:.1f})'
    above = obstacle_above(pno, rect.x0, rect.x1, rect.y0, 0.0)
    assert rect.y0 >= above + 1.8, f'mcq{q} note collides above'
    t.stamp(pno, 0, 81.0, note_top + h)
    STAMPED.setdefault(pno, []).append(rect)
print('MCQ notes placed')

# =====================================================================
# Section B prose parts
# =====================================================================
# ---- p8 / Q11(a)(i)(ii)(iii), (b) ----
p = 7
r = ROWS[p]
stamp_hand_row(p, r[0], 'a brittle material undergoes little or no plastic deformation before it breaks.')
stamp_hand_row(p, r[1], 'it snaps just after its limit of proportionality, or shatters under an impact force.')
stamp_hand_row(p, r[2], 'a hard material resists scratching, denting and indentation.')
stamp_hand_row(p, r[3], 'its surface is resistant to plastic deformation, so it is difficult to scratch or dent.')
stamp_hand_row(p, r[4], 'a strong material needs a large stress (a large force per unit cross-sectional area)')
stamp_hand_row(p, r[5], 'to break it.')
stamp_hand_row(p, r[6], 'for glass, the viscosity decreases as the temperature rises (they are inversely related).')
stamp_hand_row(p, r[7], 'at a high temperature the glass flows, because it is no longer brittle and can deform')
stamp_hand_row(p, r[8], 'plastically (it becomes ductile and malleable), so it can be shaped and keeps its shape.')

# ---- p9 / Q12 (6, QWC) - why the book on the bench is not a third-law pair ----
p = 8
r = ROWS[p]
stamp_hand_row(p, r[0], 'F and P both act on the same object (the book), so they cannot be a third-law pair.')
stamp_hand_row(p, r[1], 'a third-law pair always acts on two different bodies. if body A exerts a force on')
stamp_hand_row(p, r[2], 'body B, then body B exerts an equal force on body A in the opposite direction.')
stamp_hand_row(p, r[3], 'F and P are also different types of force. F is friction (bench on book) while P is')
stamp_hand_row(p, r[4], 'the pull applied to the book, but the two forces of a third-law pair must be the')
stamp_hand_row(p, r[5], 'same type of force.')
stamp_hand_row(p, r[6], 'the third-law partner of F (friction of the bench on the book, to the right) is an')
stamp_hand_row(p, r[7], 'equal friction force of the book on the bench, acting on the bench to the left.')
stamp_hand_row(p, r[8], 'the third-law partner of P is the equal and opposite pull of the book on whatever')
stamp_hand_row(p, r[9], 'is pulling it, acting on that object, not on the book.')
stamp_hand_row(p, r[10], 'the book does not need to move for third-law pairs to exist. the pairs act even')
stamp_hand_row(p, r[11], 'when everything is at rest.')
stamp_hand_row(p, r[12], 'the balance of F and P that keeps the book at steady speed is Newton\u2019s first law.')

# ---- p10 / Q13(a) ----
p = 9
r = ROWS[p]
for i in range(4):
    stamp_tex_row(p, 'q13a', i, r[i])

# ---- p11 / Q13(b) with tail, Q13(c) ----
p = 10
r = ROWS[p]
for i in range(8):
    stamp_tex_row(p, 'q13b', i, r[i])
stamp_tail(p, 'q13b', 8, ('Time =', 10))
r2 = r[9:]
for i in range(9):
    stamp_tex_row(p, 'q13c', i, r2[i])

# ---- p13 / Q14(a) with tail, Q14(b)(i) ----
p = 12
r = ROWS[p]
for i in range(6):
    stamp_tex_row(p, 'q14a', i, r[i])
stamp_tail(p, 'q14a', 6, ('Weight of sphere and disc =', 12))
r2 = r[7:13]
stamp_hand_row(p, r2[0], 'when the temperature rises, the density of the ethanol decreases (the graph slopes down).')
stamp_hand_row(p, r2[1], 'the sphere still displaces its own volume of ethanol, but each cubic metre of that')
stamp_hand_row(p, r2[2], 'ethanol now has less mass, so the weight of the displaced ethanol is smaller.')
stamp_hand_row(p, r2[3], 'the upthrust on the sphere therefore decreases, while its own weight stays the same.')
stamp_hand_row(p, r2[4], 'the weight is now greater than the upthrust, so there is a resultant force downwards.')
stamp_hand_row(p, r2[5], 'the sphere and disc therefore accelerate downwards, and move down the column.')

# ---- p14 / Q15(a) ----
p = 13
r = ROWS[p]
for i in range(8):
    stamp_tex_row(p, 'q15a', i, r[i])

# ---- p15 / Q15(b), Q15(c) with two tails ----
p = 14
r = ROWS[p]
for i in range(5):
    stamp_tex_row(p, 'q15b', i, r[i])
r2 = r[5:]
for i in range(8):
    stamp_tex_row(p, 'q15c', i, r2[i])
stamp_tail(p, 'q15c', 8, ('Initial velocity =', 14))
stamp_tail(p, 'q15c', 9, ('Angle to horizontal =', 14))

# ---- p16 / Q16(a) QWC ----
p = 15
r = ROWS[p]
stamp_hand_row(p, r[0], 'P (marked on the graph) is the limit of proportionality, the end of the straight-line')
stamp_hand_row(p, r[1], 'section. up to P the force is proportional to the extension, so the wire obeys')
stamp_hand_row(p, r[2], 'Hooke\u2019s law in this region.')
stamp_hand_row(p, r[3], 'E (marked on the graph) is the elastic limit. it lies between the end of the linear')
stamp_hand_row(p, r[4], 'region and the start of the region where the gradient becomes almost constant.')
stamp_hand_row(p, r[5], 'loading up to E stretches the wire elastically. if the force is removed, the wire')
stamp_hand_row(p, r[6], 'returns to its original length. beyond E the wire is deformed plastically and it')
stamp_hand_row(p, r[7], 'keeps some permanent extension.')
stamp_hand_row(p, r[8], 'Y (marked on the graph) is a yield point at the start of the almost-flat section.')
stamp_hand_row(p, r[9], 'beyond Y the wire shows extensive plastic deformation. the extension increases by a')
stamp_hand_row(p, r[10], 'large amount while the force increases very little, which is ductile behaviour.')
stamp_hand_row(p, r[11], 'the copper stretches plastically instead of snapping, so the wire does not break.')

# ---- p17 / Q16(b) ----
p = 16
r = ROWS[p]
for i in range(11):
    stamp_tex_row(p, 'q16b', i, r[i])

# ---- p18 / Q17(a) with tail ----
p = 17
r = ROWS[p]
for i in range(6):
    stamp_tex_row(p, 'q17a', i, r[i])
stamp_tail(p, 'q17a', 6, ('Work done =', 17))

# ---- p19 / Q17(b) with tail ----
p = 18
r = ROWS[p]
for i in range(5):
    stamp_tex_row(p, 'q17b', i, r[i])
stamp_tail(p, 'q17b', 5, ('Transfer to gravitational potential energy =', 18))

# ---- p20 / Q17(c), (d)(i) with tail ----
p = 19
r = ROWS[p]
stamp_hand_row(p, r[0], 'the principle of conservation of energy is not broken. energy is still conserved overall.')
stamp_hand_row(p, r[1], 'the transfer to gravitational potential energy is smaller than the work done in (a)')
stamp_hand_row(p, r[2], 'because the energy stored in the spring is not transferred to gravitational potential')
stamp_hand_row(p, r[3], 'energy alone. resistive forces (friction with the track and air resistance) act on the')
stamp_hand_row(p, r[4], 'car while it moves, and work is done against those resistive forces.')
stamp_hand_row(p, r[5], 'the work done against friction transfers energy to thermal energy of the car, the track')
stamp_hand_row(p, r[6], 'and the surroundings, so that energy is dissipated as internal energy, not destroyed.')
stamp_hand_row(p, r[7], 'if every energy store were counted (gravitational potential, kinetic and thermal),')
stamp_hand_row(p, r[8], 'the total would still equal the work done calculated in (a).')
r2 = r[10:]
stamp_tex_row(p, 'q17di', 0, r2[0])
stamp_tex_row(p, 'q17di', 1, r2[1])
stamp_tex_row(p, 'q17di', 2, r2[2])
stamp_tail(p, 'q17di', 3, ('Maximum kinetic energy =', 19))

# ---- p21 / Q17(d)(ii) QWC ----
p = 20
r = ROWS[p]
stamp_hand_row(p, r[0], 'at release the spring is tightest, so the driving force from the spring is at its maximum.')
stamp_hand_row(p, r[1], 'friction is small at low speed, so the driving force is almost the resultant force.')
stamp_hand_row(p, r[2], 'this is why the graph starts at its largest value.')
stamp_hand_row(p, r[3], 'as the spring untightens, the driving force decreases, so the resultant force (driving')
stamp_hand_row(p, r[4], 'force minus friction) decreases, and the acceleration falls with it, as the graph shows.')
stamp_hand_row(p, r[5], 'the acceleration reaches zero when the driving force has fallen until it equals the')
stamp_hand_row(p, r[6], 'frictional force. the forces are then balanced and the car moves at a steady speed.')
stamp_hand_row(p, r[7], 'once the spring has fully untightened, the driving force is zero, so the only horizontal')
stamp_hand_row(p, r[8], 'force is friction, acting backwards. this gives a small constant resultant force, so the')
stamp_hand_row(p, r[9], 'graph shows a small constant negative acceleration while the car decelerates to a stop.')

# =====================================================================
# drawn ink where the paper asks for it
# =====================================================================
DASH = '[2 2] 0'

# ---- p12 / Q14(a): dashed 23 C / 788 reading lines on the density graph ----
p = 11
DG_X0, DG_SX = 192.85, 10.835          # x of 10 C, pt per 1 C
DG_Y0, DG_SY = 745.4, 10.775           # y of 780, pt per 1 kg m-3
x23 = DG_X0 + 13 * DG_SX
y788 = DG_Y0 - 8 * DG_SY
assert abs(x23 - 333.7) < 0.6 and abs(y788 - 659.6) < 1.2
pg = doc[p]
pg.draw_line((x23, DG_Y0 + 0.5), (x23, y788), color=INK, width=0.8, dashes=DASH)
pg.draw_line((DG_X0 + 0.5, y788), (x23, y788), color=INK, width=0.8, dashes=DASH)
gl = TEXDOCS['glabels']
gl.stamp(p, 0, x23 - 4.0, 761.8)               # 23 below the axis
gl.stamp(p, 1, 161.0, y788 + 3.4)              # 788 beside the y axis
STAMPED.setdefault(p, []).extend([fitz.Rect(x23 - 6, 750, x23 + 10, 762),
                                  fitz.Rect(159, y788 - 7, 186, y788 + 4)])

# ---- p16 / Q16(a): P, E, Y marked on the printed force-extension curve ----
p = 15
PF_X, PF_Y = 220.9, 167.0             # end of the straight line (P)
PE_X, PE_Y = 246.0, 151.5             # elastic limit between knee ends
PY_X, PY_Y = 271.8, 136.1             # start of the low-gradient plateau (Y)
pf = doc[p]
for (xx, yy) in [(PF_X, PF_Y), (PE_X, PE_Y), (PY_X, PY_Y)]:
    pf.draw_line((xx - 2.6, yy), (xx + 2.6, yy), color=INK, width=0.9)
    pf.draw_line((xx, yy - 2.6), (xx, yy + 2.6), color=INK, width=0.9)
gl.stamp(p, 2, PF_X + 4.0, PF_Y + 10.5)        # P below right of its point
gl.stamp(p, 3, PE_X + 4.5, PE_Y + 11.0)        # E below right
gl.stamp(p, 4, PY_X + 4.5, PY_Y + 11.0)        # Y below right
STAMPED.setdefault(p, []).extend([fitz.Rect(PF_X + 3, PF_Y + 3, PF_X + 13, PF_Y + 12),
                                  fitz.Rect(PE_X + 3, PE_Y + 3, PE_X + 13, PE_Y + 12),
                                  fitz.Rect(PY_X + 3, PY_Y + 3, PY_X + 13, PY_Y + 12)])

# ---- p18 / Q17(a): dashed average-force line on the pull-back graph ----
p = 17
PB_X0, PB_SX = 158.05, 1130.0          # x of 0 m, pt per 1 m
PB_Y0, PB_SY = 346.5, 14.175           # y of 0 N, pt per 1 N
y3 = PB_Y0 - 3 * PB_SY
x28 = PB_X0 + 0.28 * PB_SX
assert abs(y3 - 304.0) < 1.0 and abs(x28 - 474.5) < 2.0
pb = doc[p]
pb.draw_line((PB_X0 + 0.5, y3), (x28, y3), color=INK, width=0.8, dashes=DASH)
gl.stamp(p, 6, 240.0, y3 + 16.5)               # average force label under the line
STAMPED.setdefault(p, []).append(fitz.Rect(240, y3 + 8, 240 + 130, y3 + 17))

# ---- p19 / Q17(b): dashed height line on the incline ----
p = 18
pi = doc[p]
pi.draw_line((390.0, 101.6), (390.0, 126.3), color=INK, width=0.8, dashes=DASH)
gl.stamp(p, 5, 394.5, 112.5)                   # Delta h beside the dashed line
STAMPED.setdefault(p, []).append(fitz.Rect(393, 104, 412, 113))

# ---- p13 / Q14(b)(ii): free-body force diagram, to scale (W = U + D) ----
p = 12
DOT = (297.66, 681.66)
R_DOT = 5.2
L_W, L_U, L_D = 60.0, 39.0, 21.0
assert abs((L_U + L_D) - L_W) < 1e-9           # to scale
pf2 = doc[p]

def arrowhead(page, tip, direction, ln=7.0, spread=0.42):
    dx, dy = direction
    ang = math.atan2(dy, dx)
    for s in (+spread, -spread):
        bx = tip[0] - ln * math.cos(ang + s)
        by = tip[1] - ln * math.sin(ang + s)
        page.draw_line(tip, (bx, by), color=INK, width=1.5)

# weight down from the bottom of the dot
pf2.draw_line((DOT[0], DOT[1] + R_DOT - 0.5), (DOT[0], DOT[1] + R_DOT + L_W), color=INK, width=1.5)
arrowhead(pf2, (DOT[0], DOT[1] + R_DOT + L_W), (0.0, 1.0))
# upthrust up, touching the left edge of the dot
pf2.draw_line((DOT[0] - R_DOT + 0.6, DOT[1] - 1.5), (DOT[0] - R_DOT + 0.6, DOT[1] - 1.5 - L_U), color=INK, width=1.5)
arrowhead(pf2, (DOT[0] - R_DOT + 0.6, DOT[1] - 1.5 - L_U), (0.0, -1.0))
# drag up, touching the right edge of the dot, shorter than U
pf2.draw_line((DOT[0] + R_DOT - 0.6, DOT[1] - 1.5), (DOT[0] + R_DOT - 0.6, DOT[1] - 1.5 - L_D), color=INK, width=1.5)
arrowhead(pf2, (DOT[0] + R_DOT - 0.6, DOT[1] - 1.5 - L_D), (0.0, -1.0))
fb = TEXDOCS['fbd']
fb.stamp(p, 0, DOT[0] - R_DOT - 12.0, DOT[1] - 3.0 - L_U + 8.5)     # U left of its arrow
fb.stamp(p, 1, DOT[0] + R_DOT + 3.5, DOT[1] - 3.0 - L_D + 8.5)      # D right of its arrow
fb.stamp(p, 2, DOT[0] - 3.5, DOT[1] + R_DOT + L_W + 9.5)            # W below its arrow
STAMPED.setdefault(p, []).extend([fitz.Rect(DOT[0] - R_DOT - 14, DOT[1] - L_U - 6, DOT[0] - R_DOT + 2, DOT[1] - L_U + 6),
                                  fitz.Rect(DOT[0] + R_DOT + 2, DOT[1] - L_D - 6, DOT[0] + R_DOT + 14, DOT[1] - L_D + 6),
                                  fitz.Rect(DOT[0] - 5, DOT[1] + R_DOT + L_W + 1, DOT[0] + 6, DOT[1] + R_DOT + L_W + 10)])

# =====================================================================
# remove the PMT distributor stamp from every page
# =====================================================================
_nred = 0
for _p in range(len(doc)):
    for _r in doc[_p].search_for('PMT'):
        doc[_p].add_redact_annot(fitz.Rect(_r.x0 - 2, _r.y0 - 2, _r.x1 + 2, _r.y1 + 2))
        _nred += 1
    doc[_p].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
assert _nred >= 24, f'PMT stamps removed {_nred}'
print(f'redacted {_nred} PMT stamps')

# =====================================================================
# gap audit summary + save
# =====================================================================
gaps = [g for (_, _, g) in GAPLOG]
import statistics
print(f'ink lines placed - {len(gaps)}')
print(f'gap to dots - min {min(gaps):.2f}, median {statistics.median(gaps):.2f}, max {max(gaps):.2f} pt')
bad = [x for x in GAPLOG if not (2.2 <= x[2] <= 3.8)]
print('lines outside the 2.2-3.8 band -', bad if bad else 'none')

doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT, f'{len(doc)} pages')
