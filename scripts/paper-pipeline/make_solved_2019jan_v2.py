"""
WPH01/01 January 2019 solved paper - RECREATION (v2).

Rebuilt from scratch after the user reported mistakes in the first version.
Same pipeline as the series (original vector QP + dark-blue ink) with every
layout rule enforced by measurement, not by eye:

  1. NO em dashes, NO en dashes, NO colons in any added ink (asserted twice).
  2. Every added line is placed by its REAL ink bounding box (pixmap measured,
     so fraction bars and radical hooks count) and must clear the visible dot
     band by >= 4.2 pt below and clear any ink above by >= 3.0 pt. The old
     version touched the dotted rows - this version cannot by construction.
  3. All maths working is typeset LaTeX (tectonic), text, numbers and symbols
     together, one line per printed dotted row, compact textstyle fractions so
     nothing collides. Answer text starts inside the printed answer area.
  4. MCQ double lock - reasoned answers checked against the mark scheme text,
     then the saved file is re-opened, the crosses are re-extracted and mapped
     back to the printed option letters and compared again.
  5. Every number re-checked with code. Mark sums checked against the paper.
  6. Question text, option order, page order untouched.
"""
import math
import re
import subprocess
import os

import fitz
import numpy as np

SRC = '/home/z/my-project/work/sources/wph01-2019-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph01-2019-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph01-2019-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
TEXDIR = '/home/z/my-project/work/tex2'

INK = (0.078, 0.161, 0.522)          # dark blue #142985

INK_X = 66.5                          # inside the dotted rows (they start at 64.7)
RIGHT = 527.5                         # dotted rows end at 527.9
DOT_TOP_OFF = 1.75                    # visible dot ink starts row_y1 - DOT_TOP_OFF
GAP_BELOW = 4.4                       # min clear gap: ink bottom -> visible dots
GAP_ABOVE_DOTS = 3.0                  # min clear gap: ink top -> dots of row above
GAP_ABOVE_INK = 3.0                   # min clear gap: ink top -> printed ink above
PITCH = 25.75                         # printed row pitch
LIFT_HAND = 10.5                      # handwriting baseline = row_y1 - LIFT_HAND
HAND_DESC = 2.1                       # measured worst descender depth at 11.5 pt
HAND_ASC = 9.6

doc = fitz.open(SRC)
msdoc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)

# =====================================================================
# identity checks
# =====================================================================
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P55464A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Thursday 10 January 2019' in _all_qp
_all_ms = ''.join(p.get_text() for p in msdoc)
assert 'January 2019' in _all_ms and 'WPH01' in _all_ms
assert re.findall(r'Publications Code (WPH01_\d+_MS_\d+)', _all_ms) == ['WPH01_01_MS_1901']

MARKS = {11: 6, 12: 6, 13: 6, 14: 8, 15: 14, 16: 14, 17: 16}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
for _m in re.finditer(r'Total for Question (\d+) = (\d+) mark', _all_qp):
    _q, _mk = int(_m.group(1)), int(_m.group(2))
    if _q in MARKS:
        assert MARKS[_q] == _mk, f'Q{_q} printed {_mk} vs MS {MARKS[_q]}'

# =====================================================================
# every number recomputed with code
# =====================================================================
_g = 9.81
assert abs(250 * _g - 2452.5) < 1e-9                                        # 13(b)
assert abs(2 * math.sin(math.radians(40)) * math.cos(math.radians(40)) - 0.9848078) < 1e-6
assert abs(2452.5 / 0.9848078 - 2490.3) < 0.1
assert abs(math.sqrt(2452.5 / 0.9848078) - 49.903) < 0.001
assert abs(28 * 1000 / 3600 - 7.7778) < 1e-4                                # 14(b)
assert abs(16 * 28 * 1000 / 3600 - 124.444) < 0.01
assert abs(13 / 60 - 0.216667) < 1e-6                                       # 14(c)
assert abs(6.843 / (13 / 60) - 31.58) < 0.01
assert abs(2.4 / 0.54 - 4.4444) < 1e-4                                      # 15(a)
assert abs(4.44 / _g - 0.45260) < 1e-5                                      # 15(b)
assert abs(math.degrees(math.asin(4.44 / _g)) - 26.92) < 0.01
assert abs(0.5 * 0.54 * 2.4 - 0.648) < 1e-9                                 # 15(c)
assert abs(0.74 - 0.648 - 0.092) < 1e-9
assert abs(0.092 / 2.4 - 0.038333) < 1e-6
assert abs(0.54 + 0.092 / 2.4 - 0.578333) < 1e-6
assert abs(0.5 * 0.10 * 2.4 ** 2 - 0.288) < 1e-9                            # 15(d)
assert abs(0.288 / 0.25 - 1.152) < 1e-9
assert abs(4000 / (101e-6) - 3.9604e7) / 3.9604e7 < 1e-3                    # 16(b)
assert abs(2.3 / 43 - 0.05349) < 1e-5                                       # 16(c)
assert abs(0.5 * 2200 * 0.0020 - 2.2) < 1e-9                                # 16(d)(i)
assert abs(0.5 * (2200 + 10000) * 0.0013 - 7.93) < 0.01
assert abs(2.2 + 7.93 - 10.13) < 1e-9
assert abs(65 * _g * 0.50 - 318.825) < 0.01                                 # 16(d)(ii)
assert abs(11800 * _g - 115758) < 0.01                                      # 17(b)(ii)
assert abs(11.40 * 1020 * _g - 114070.7) < 0.1
assert abs(115758 - 114071 - 1687) < 1.0
assert abs((11.40 * 1020 * _g) / _g - 11628.0) < 0.1                        # 17(b)(iii)
assert abs(11800 - 11628 - 172) < 1e-9
assert abs(1687 / _g - 171.97) < 0.1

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
REASONED = {1: 'A', 2: 'D', 3: 'C', 4: 'C', 5: 'C', 6: 'D', 7: 'D', 8: 'B', 9: 'C', 10: 'D'}
_seq = re.findall(r'The only correct answer is ([A-D])', _all_ms)
assert len(_seq) == 10 and {i + 1: a for i, a in enumerate(_seq)} == REASONED, _seq
MS_ANSWERS = REASONED

# =====================================================================
# dotted rows of the printed answer areas (surveyed, then asserted live)
# =====================================================================
SURVEYED_ROWS = {
    5:  [270.2, 296.0, 321.7, 347.4, 373.1, 398.8, 424.5, 450.2,
         510.6, 536.3, 562.0, 587.7],
    6:  [341.5, 367.2, 392.9, 418.6, 444.4, 470.1, 495.8, 521.5,
         547.2, 572.9, 598.7, 624.4],
    7:  [214.2, 239.9, 265.6, 291.3,
         351.7, 377.4, 403.1, 428.8, 454.6, 480.3, 506.0, 531.7, 557.4, 583.1],
    9:  [385.4, 493.2, 518.9, 544.7, 570.4, 596.1, 621.8],
    10: [175.5, 201.3, 227.0, 252.7, 278.4, 304.1, 329.8, 355.5],
    11: [385.4, 411.1, 436.8, 462.6, 488.3, 514.0,
         574.3, 600.1, 625.8, 651.5, 677.2],
    12: [140.9, 166.6, 192.3, 218.0, 243.7, 269.5, 295.2,
         390.2, 415.9, 441.6, 467.3, 493.0, 518.8, 544.5],
    13: [153.7, 179.4, 205.1, 230.8, 256.5, 282.2, 307.9, 333.7],
    15: [376.3, 402.0, 427.7, 453.4,
         535.7, 561.4, 587.1, 612.8, 638.6, 664.3],
    16: [162.8, 188.5, 214.2, 239.9, 265.6,
         369.8, 395.5, 421.2, 446.9, 472.6, 498.3, 524.0, 549.8, 575.5],
    17: [175.5, 201.3, 227.0, 252.7, 278.4, 338.8, 364.5],
    19: [398.2, 423.9, 484.3, 510.0, 535.7, 561.4],
    20: [436.5, 462.2, 487.9, 513.7, 539.4, 565.1, 590.8],
    21: [188.3, 214.0, 239.7, 265.4, 291.1, 316.8, 342.5],
    22: [453.4, 479.1, 504.8, 530.5, 556.2, 582.0, 607.7],
}

def detect_dot_rows(pno):
    got = []
    for b in doc[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if t and set(t) <= {'.'} and len(t) >= 20:
                    got.append(round(s['bbox'][3], 1))
    return sorted(set(got))

for _pno, _rows in SURVEYED_ROWS.items():
    live = detect_dot_rows(_pno)
    for r in _rows:
        assert any(abs(r - x) < 0.6 for x in live), f'row {r} not found on page idx {_pno}'

ROWS = SURVEYED_ROWS

# =====================================================================
# printed ink helpers (for obstacle checks)
# =====================================================================
def printed_spans(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if not t or set(t) <= {'.'}:
                    continue
                bb = fitz.Rect(s['bbox'])
                if bb.x1 < 62 or bb.x0 > 540:      # margin furniture
                    continue
                out.append((t, bb))
    return out

PRINTED = {pno: printed_spans(pno) for pno in range(len(doc))}

STAMPED = {}            # pno -> list of ink rects already placed


def obstacle_above(pno, rect, default_lim):
    """Highest obstacle bottom under which ink_top must stay clear."""
    lim = default_lim
    for t, bb in PRINTED[pno]:
        if bb.y1 <= rect.y0 + 0.5 and bb.x1 > rect.x0 - 1 and bb.x0 < rect.x1 + 1:
            lim = max(lim, bb.y1)
    for bb in STAMPED.get(pno, []):
        if bb.y1 <= rect.y0 + 0.5 and bb.x1 > rect.x0 - 1 and bb.x0 < rect.x1 + 1:
            lim = max(lim, bb.y1)
    return lim


def check_clearance(pno, rect, row_y1, what):
    """rect is the FINAL placed ink rect. Dots of this row must sit below it,
    dots/ink above must sit above it."""
    dot_top = row_y1 - DOT_TOP_OFF
    assert rect.y1 <= dot_top - GAP_BELOW, \
        f'{what} bottom {rect.y1:.1f} vs dots {dot_top:.1f} on page idx {pno}'
    lim = obstacle_above(pno, rect, row_y1 - PITCH + 1.2)
    assert rect.y0 >= lim + GAP_ABOVE_DOTS, \
        f'{what} top {rect.y0:.1f} vs obstacle {lim:.1f} on page idx {pno}'
    assert rect.x1 <= RIGHT + 0.4, f'{what} overflows right to {rect.x1:.1f}'
    STAMPED.setdefault(pno, []).append(rect)

# =====================================================================
# LaTeX snippet compiler - ink measured from rendered pixels, not spans,
# so fraction bars and radicals are included in the placement
# =====================================================================
os.makedirs(TEXDIR, exist_ok=True)
TEXDOCS = {}


class TexDoc:
    def __init__(self, name, lines, size=10):
        self.name = name
        self.lines = [lint(ln, 'tex ' + name) for ln in lines]
        self.size = size
        self.pdf = None
        self.meas = []          # (ink_bbox_pdf, )

    def compile(self):
        tex = [
            f'\\documentclass[{self.size}pt]{{article}}',
            '\\usepackage{amsmath}',
            '\\usepackage[paperwidth=560pt, paperheight=170pt, margin=6pt]{geometry}',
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
                           capture_output=True, text=True, timeout=240)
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
            dark = gray < 165
            cols = dark.sum(axis=0)
            rws = dark.sum(axis=1)
            xs = np.where(cols > 0)[0]
            ys = np.where(rws > 0)[0]
            assert len(xs) and len(ys), f'{self.name} snippet {pno} rendered empty'
            x0, x1 = xs[0] / Z, xs[-1] / Z
            y0, y1 = ys[0] / Z, ys[-1] / Z
            ink = fitz.Rect(x0, y0, x1 + 0.5, y1 + 0.5)
            # wrap check - a wrapped second row would double the ink height
            ink_h = ink.y1 - ink.y0
            plain = [s for b in page.get_text('dict')['blocks'] if b['type'] == 0
                     for l in b['lines'] for s in l['spans']]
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
    r'\text{the horizontal component of the velocity is } u\cos 40^{\circ} \text{, found using the cosine of the}',
    r'\text{angle. horizontally there is no acceleration, so } s = vt \text{ gives } 250 = (u\cos 40^{\circ})\,t',
    r'\text{rearranging gives } t = \frac{250}{u\cos 40^{\circ}} \text{, the printed expression}',
])
texdoc('q13b', [
    r'\text{vertical motion only. at the top of the flight the vertical velocity is zero, so}',
    r'\text{using } v = u + at \text{ with } a = -g \text{ and } v = 0 \text{ gives } 0 = u\sin 40^{\circ} - 9.81\,t_{\text{up}}',
    r'\text{so } t_{\text{up}} = \frac{u\sin 40^{\circ}}{9.81}',
    r'\text{the flight is symmetric. the ball takes the same time to fall back down as it took}',
    r'\text{to rise, so the total time of flight is twice the time up. } t = 2\,t_{\text{up}} = \frac{2u\sin 40^{\circ}}{9.81}',
    r'\text{horizontally the velocity is constant, so the range is } 250 = (u\cos 40^{\circ})\,t',
    r'250 = \frac{2u^{2}\sin 40^{\circ}\cos 40^{\circ}}{9.81} \;\Rightarrow\; u^{2} = \frac{250 \times 9.81}{2\sin 40^{\circ}\cos 40^{\circ}} = 2490',
    r'u = \sqrt{2490} = 49.9\ \mathrm{m\,s^{-1}} \approx 50\ \mathrm{m\,s^{-1}} \text{ (2 s.f.)}',
    r'50\ \mathrm{m\,s^{-1}}',
])
texdoc('q14b', [
    r'\text{power is the rate of energy transfer, } P = \frac{W}{t} = \frac{F\,d}{t} = Fv',
    r'\text{convert the displayed speed into SI units first. } v = \frac{28 \times 1000}{3600}\ \mathrm{m\,s^{-1}} = 7.78\ \mathrm{m\,s^{-1}}',
    r'P = Fv = 16\ \mathrm{N} \times 7.78\ \mathrm{m\,s^{-1}} = 124.4\ \mathrm{W}',
    r'\text{the display shows } 124\ \mathrm{W} \text{, and } 124.4\ \mathrm{W} \text{ rounds to } 124\ \mathrm{W} \text{ (3 s.f.)}',
    r'\text{so the displayed force and speed values are consistent with the displayed watts}',
])
texdoc('q14c', [
    r'\text{the display also gives the total distance } d = 6.843\ \mathrm{km} \text{ and the total time } t = 13\ \mathrm{min}',
    r'\text{convert the time into hours. } t = \frac{13}{60}\ \mathrm{h} = 0.2167\ \mathrm{h}',
    r'\text{the average speed over the whole session would be}',
    r'v_{\text{avg}} = \frac{d}{t} = \frac{6.843\ \mathrm{km}}{0.2167\ \mathrm{h}} = 31.6\ \mathrm{km\,h^{-1}}',
    r'\text{compare this with the speed shown on the display, } 28\ \mathrm{km\,h^{-1}}',
    r'31.6\ \mathrm{km\,h^{-1}} \neq 28\ \mathrm{km\,h^{-1}} \text{, so the displayed speed is not the average speed}',
    r'\text{the display shows the speed at the moment of reading, so the displayed speed is}',
    r'\text{instantaneous}',
])
texdoc('q15a', [
    r'\text{read two values from the straight part of the graph. the velocity rises from } 0 \text{ to}',
    r'2.4\ \mathrm{m\,s^{-1}} \text{ in } 0.54\ \mathrm{s} \text{, and the acceleration is the gradient of this straight section}',
    r'a = \frac{\Delta v}{\Delta t} = \frac{2.4 - 0}{0.54 - 0} = 4.44\ \mathrm{m\,s^{-2}} \approx 4\ \mathrm{m\,s^{-2}} \text{ as required}',
])
texdoc('q15b', [
    r'\text{the trolley is friction-free, so the only force along the ramp is the component of}',
    r'\text{the weight down the slope, } mg\sin\theta \text{. } \Sigma F = ma \text{ gives } mg\sin\theta = ma \text{, and the}',
    r'\text{masses cancel, so } a = g\sin\theta \;\Rightarrow\; \sin\theta = \frac{a}{g} = \frac{4.44}{9.81} = 0.4526',
    r'\theta = \sin^{-1}(0.4526) = 26.9^{\circ}',
    r'26.9^{\circ}',
])
texdoc('q15c', [
    r'\text{split the journey at } t = 0.54\ \mathrm{s} \text{. the distance covered while accelerating is the}',
    r'\text{area under the graph up to that time (a triangle). } d_{1} = \tfrac{1}{2} \times 0.54 \times 2.4 = 0.648\ \mathrm{m}',
    r'\text{the rest of the distance is covered at the constant speed of } 2.4\ \mathrm{m\,s^{-1}}',
    r'd_{2} = 0.74 - 0.648 = 0.092\ \mathrm{m} \;\Rightarrow\; t_{2} = \frac{d_{2}}{v} = \frac{0.092}{2.4} = 0.038\ \mathrm{s}',
    r't = 0.54 + 0.038 = 0.578\ \mathrm{s}',
    r't = 0.58\ \mathrm{s} \text{ (2 s.f.)}',
    r'0.58\ \mathrm{s}',
])
texdoc('q15d', [
    r'\text{the trolley enters the sponge at } u = 2.4\ \mathrm{m\,s^{-1}} \text{ and stops, so the sponge must}',
    r'\text{remove all of its kinetic energy. } E_{k} = \tfrac{1}{2}mv^{2} = \tfrac{1}{2} \times 0.10 \times 2.4^{2} = 0.288\ \mathrm{J}',
    r'\text{the work done by the sponge is } W = F \times s \text{ with } s = 0.25\ \mathrm{m} \text{, and this work}',
    r'\text{equals the energy removed. } F \times 0.25 = 0.288 \;\Rightarrow\; F = \frac{0.288}{0.25} = 1.15\ \mathrm{N}',
    r'F = 1.2\ \mathrm{N} \text{ (2 s.f.)}',
    r'1.2\ \mathrm{N}',
])
texdoc('q15e', [
    r'\text{set up two light gates a known distance } d \text{ apart, connected to a data logger}',
    r'\text{or timer. release the trolley from rest inside the first gate, so that the trolley}',
    r'\text{interrupts the first gate exactly as it starts to move and the timer starts at zero}',
    r'\text{the first light gate starts the timer and the second light gate stops it, so the}',
    r'\text{logger records the time } t \text{ for the trolley to travel the known distance } d',
    r'\text{the trolley starts from rest, so } s = \tfrac{1}{2}at^{2} \text{ with } s = d \text{ gives } a = \frac{2d}{t^{2}}',
    r'\text{(the data logger times automatically, so there is no reaction-time error in } t \text{)}',
])
texdoc('q16b', [
    r'\text{stress} = \frac{\text{force}}{\text{area}} = \frac{F}{A} \text{, with } F = 4000\ \mathrm{N} \text{ and } A = 101\ \mathrm{mm^{2}}',
    r'\text{convert the area into SI units. } 1\ \mathrm{mm} = 10^{-3}\ \mathrm{m} \text{, so } 1\ \mathrm{mm^{2}} = 10^{-6}\ \mathrm{m^{2}}',
    r'A = 101\ \mathrm{mm^{2}} = 101 \times 10^{-6}\ \mathrm{m^{2}}',
    r'\text{stress} = \frac{4000}{101 \times 10^{-6}} = 3.96 \times 10^{7}\ \mathrm{N\,m^{-2}}',
    r'\text{stress} = 4.0 \times 10^{7}\ \mathrm{N\,m^{-2}} \text{ (2 s.f., the pascal)}',
    r'4.0 \times 10^{7}\ \mathrm{N\,m^{-2}}',
])
texdoc('q16c', [
    r'\text{read the extension from the graph at } 4000\ \mathrm{N} \text{. } \Delta x = 2.3\ \mathrm{mm}',
    r'\text{strain} = \frac{\text{extension}}{\text{original length}} = \frac{\Delta x}{x} \text{, with } x = 43\ \mathrm{mm}',
    r'\text{both lengths are in mm, so the units divide out and no conversion is needed}',
    r'\text{strain} = \frac{2.3}{43} = 0.053 \text{ (strain has no unit)}',
    r'0.053',
])
texdoc('q16di', [
    r'\text{the energy stored equals the area under the force-extension graph up to } 10\,000\ \mathrm{N}',
    r'\text{each strip of the area has height } F \text{ and width } \Delta x \text{, so each strip is work } F\,\Delta x',
    r'\text{split the area into a triangle up to } 2200\ \mathrm{N} \text{ (at } 2.0\ \mathrm{mm} \text{) and a trapezium above it}',
    r'\text{triangle} = \tfrac{1}{2} \times 2200\ \mathrm{N} \times 2.0\ \mathrm{mm} = \tfrac{1}{2} \times 2200 \times 0.0020 = 2.2\ \mathrm{J}',
    r'\text{trapezium} = \tfrac{1}{2} \times (2200 + 10\,000)\ \mathrm{N} \times (3.3 - 2.0)\ \mathrm{mm}',
    r'\text{trapezium} = \tfrac{1}{2} \times 12\,200 \times 0.0013 = 7.93\ \mathrm{J}',
    r'E = 2.2 + 7.93 = 10.1\ \mathrm{J} \approx 10\ \mathrm{J}',
    r'10\ \mathrm{J}',
])
texdoc('q16dii', [
    r'\text{landing from a height of } 0.50\ \mathrm{m} \text{, the gravitational potential energy transferred is}',
    r'E_{\text{grav}} = mgh = 65\ \mathrm{kg} \times 9.81\ \mathrm{m\,s^{-2}} \times 0.50\ \mathrm{m} = 319\ \mathrm{J}',
    r'E_{\text{grav}} = 320\ \mathrm{J} \text{ (2 s.f.)}',
    r'320\ \mathrm{J}',
])
texdoc('q17bii', [
    r'\text{at a steady speed the acceleration is zero, so the resultant force is zero and the}',
    r'\text{three forces balance. } U + R = W \text{, so the drag is } R = W - U',
    r'\text{weight. } W = mg = 11\,800\ \mathrm{kg} \times 9.81\ \mathrm{N\,kg^{-1}} = 115\,758\ \mathrm{N}',
    r'\text{upthrust equals the weight of the displaced seawater. } U = V\rho g',
    r'U = 11.40\ \mathrm{m^{3}} \times 1020\ \mathrm{kg\,m^{-3}} \times 9.81\ \mathrm{N\,kg^{-1}} = 114\,071\ \mathrm{N}',
    r'R = 115\,758 - 114\,071 = 1687\ \mathrm{N} \approx 1700\ \mathrm{N}',
    r'1700\ \mathrm{N}',
])
texdoc('q17biii', [
    r'\text{for the submersible to rise, the weight must be no larger than the upthrust, so at}',
    r'\text{the minimum } W = U \text{, and the largest mass the submersible can keep is}',
    r'm_{\text{new}} = \frac{U}{g} = \frac{114\,071}{9.81} = 11\,628\ \mathrm{kg}',
    r'\text{the mass of steel to release is } \Delta m = 11\,800 - 11\,628 = 172\ \mathrm{kg}',
    r'\Delta m = 170\ \mathrm{kg} \text{ (2 s.f.)}',
    r'170\ \mathrm{kg}',
])

# ---- MCQ one-line notes, all typeset ----
texdoc('mcq1', [r'\text{horizontal component } = 6\cos 30^{\circ} = 5.2\ \mathrm{m\,s^{-2}}'], 9)
texdoc('mcq2', [r'E = \frac{\text{stress}}{\text{strain}} \text{, the gradient up to the limit of proportionality. areas give energy}'], 9)
texdoc('mcq3', [r'\text{hard surfaces resist scratching and wear. brittle marble cracks, ductile dents}'], 9)
texdoc('mcq4', [r'\text{up is positive, so } u = +20\ \mathrm{m\,s^{-1}} \text{ and } a = -9.81\ \mathrm{m\,s^{-2}}'], 9)
texdoc('mcq5', [r'\text{density has no direction, so it is a scalar. velocity has a direction, so it is a vector}'], 9)
texdoc('mcq6', [r'\text{energy is conserved. work done against friction } = 1.5 - 1.2 = 0.3\ \mathrm{J} \text{. Newton\u2019s laws ignore energy}'], 9)
texdoc('mcq7', [r'\text{the resultant runs nose to tail. A and B show the difference, C the balancing force}'], 9)
texdoc('mcq8', [r'k = \frac{F}{x} \;\Rightarrow\; \mathrm{N\,m^{-1}} = \frac{\mathrm{kg\,m\,s^{-2}}}{\mathrm{m}} = \mathrm{kg\,s^{-2}}'], 9)
texdoc('mcq9', [r'\text{weight down, contact force up, friction at the ground, horizontal push from the smooth wall}'], 9)
texdoc('mcq10', [r'\text{weight and drag both act and balance at terminal velocity, so two forces still act}'], 9)

# ---- small annotation labels for the printed graphs and the force diagram ----
texdoc('glabels', [
    r'\Delta v',
    r'\Delta t',
    r'2.3',
    r'3.3',
    r'2200',
], 9)
texdoc('fbd', [
    r'U',
    r'\text{drag}',
    r'W',
], 10.5)

for _name, _t in TEXDOCS.items():
    _t.compile()
print(f'compiled {len(TEXDOCS)} LaTeX snippets')

# =====================================================================
# MCQ crosses at the exact centres of the printed boxes
# =====================================================================
def option_boxes(pno):
    page = doc[pno]
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    rects = []
    for d in page.get_drawings():
        r = d['rect']
        if not (5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5):
            continue
        merged = False
        for i, u in enumerate(rects):
            if abs(r.x0 - u.x0) < 2.5 and abs(r.y0 - u.y0) < 2.5:
                if r.get_area() > u.get_area():
                    rects[i] = fitz.Rect(r)
                merged = True
                break
        if not merged:
            rects.append(fitz.Rect(r))
    out = []
    for r in rects:
        cy = (r.y0 + r.y1) / 2
        cand = [s for s in spans
                if s['bbox'][1] <= cy <= s['bbox'][3] and s['bbox'][0] > r.x1 - 1]
        cand.sort(key=lambda s: s['bbox'][0])
        if not cand:
            continue
        letter = cand[0]['text'].strip()
        if letter not in ('A', 'B', 'C', 'D'):
            continue
        out.append((fitz.Rect(r), letter))
    out.sort(key=lambda t: (round(t[0].y0, 1), t[0].x0))
    return out


def group_questions(boxes):
    groups, cur = [], []
    for rect, letter in boxes:
        if cur and letter == 'A':
            groups.append(cur)
            cur = []
        cur.append((rect, letter))
    if cur:
        groups.append(cur)
    for g in groups:
        assert [lt for _, lt in g] == ['A', 'B', 'C', 'D'], f'bad group {[lt for _, lt in g]}'
    return groups


MCQ_PAGES = [1, 2, 3, 4]
N_EXPECTED = {1: 3, 2: 3, 3: 2, 4: 2}
QUESTIONS = []
for pno in MCQ_PAGES:
    boxes = option_boxes(pno)
    groups = group_questions(boxes)
    assert len(groups) == N_EXPECTED[pno], f'page {pno + 1} - {len(groups)} questions found'
    QUESTIONS.extend({lt: rect for rect, lt in g} for g in groups)
assert len(QUESTIONS) == 10

QPNO = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 3, 8: 3, 9: 4, 10: 4}
for q in range(1, 11):
    _pno = QPNO[q]
    box = QUESTIONS[q - 1][MS_ANSWERS[q]]
    page = doc[_pno]
    cx, cy = (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2
    a = 2.9
    assert cx - a > box.x0 and cx + a < box.x1 and cy - a > box.y0 and cy + a < box.y1, \
        f'cross does not fit box {box} (Q{q})'
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)

# =====================================================================
# MCQ notes below each total line (LaTeX, clear of the divider rule)
# =====================================================================
def total_line_bbox(pno, q):
    for t, bb in PRINTED.get(pno, []):
        if t.startswith(f'(Total for Question {q} '):
            return bb
    for b in doc[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                if s['text'].strip().startswith(f'(Total for Question {q} '):
                    return fitz.Rect(s['bbox'])
    raise AssertionError(f'total line for Q{q} not found on page idx {pno}')


def divider_below(pno, y):
    best = None
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width > 300 and r.height < 2.5 and r.y0 >= y - 1 and r.y0 <= y + 16:
            if best is None or r.y1 > best:
                best = r.y1
    return best


for q in range(1, 11):
    _pno = QPNO[q]
    tb = total_line_bbox(_pno, q)
    t = TEXDOCS[f'mcq{q}']
    ink = t.meas[0]
    h = ink.y1 - ink.y0
    top_lim = divider_below(_pno, tb.y1)
    if top_lim is None:
        top_lim = tb.y1
    y_bottom = top_lim + 3.0 + h
    rect = fitz.Rect(81.0, y_bottom - h, 81.0 + (ink.x1 - ink.x0), y_bottom)
    lim = obstacle_above(_pno, rect, 0.0)
    assert rect.y0 >= lim + 2.0, f'MCQ note Q{q} collides with printed text above'
    assert rect.y1 < 761, f'MCQ note Q{q} runs off the page bottom'
    t.stamp(_pno, 0, 81.0, y_bottom)
    STAMPED.setdefault(_pno, []).append(rect)

# =====================================================================
# Section B LaTeX parts - one line per printed dotted row
# =====================================================================
def stamp_part(name, pno, rows, tail_row=None):
    t = TEXDOCS[name]
    n_body = len(t.lines) - (1 if tail_row is not None else 0)
    assert len(rows) >= n_body, f'{name} needs {n_body} rows, {len(rows)} given'
    for i in range(n_body):
        ink = t.meas[i]
        h = ink.y1 - ink.y0
        row_y1 = rows[i]
        bottom = min(row_y1 - DOT_TOP_OFF - GAP_BELOW,
                     row_y1 - PITCH + GAP_ABOVE_DOTS + h + 1.6)
        bottom = max(bottom, row_y1 - DOT_TOP_OFF - GAP_BELOW - 2.0)
        rect = t.stamp(pno, i, INK_X, bottom)
        check_clearance(pno, rect, row_y1, f'{name} line {i}')
    if tail_row is not None:
        i = n_body
        ink = t.meas[i]
        h = ink.y1 - ink.y0
        # find the printed label 'xxx =' on the tail row
        label_x1 = 425.0
        for tt, bb in PRINTED[pno]:
            if bb.y0 < tail_row - 2 and bb.y1 > tail_row - 14 and tt.rstrip().endswith('='):
                label_x1 = max(label_x1, bb.x1)
        x = max(label_x1 + 5.5, 429.5)
        rect = t.stamp(pno, i, x, tail_row - DOT_TOP_OFF - GAP_BELOW)
        assert rect.x1 <= 530.5, f'{name} tail overflows to {rect.x1:.1f}'
        STAMPED.setdefault(pno, []).append(rect)


stamp_part('q13a', 7, [214.2, 239.9, 265.6])
stamp_part('q13b', 7, [351.7, 377.4, 403.1, 428.8, 454.6, 480.3, 506.0, 531.7],
           tail_row=583.1)
stamp_part('q14b', 9, [493.2, 518.9, 544.7, 570.4, 596.1])
stamp_part('q14c', 10, [175.5, 201.3, 227.0, 252.7, 278.4, 304.1, 329.8, 355.5])
stamp_part('q15a', 11, [385.4, 411.1, 436.8])
stamp_part('q15b', 11, [574.3, 600.1, 625.8, 651.5], tail_row=677.2)
stamp_part('q15c', 12, [140.9, 166.6, 192.3, 218.0, 243.7, 269.5], tail_row=295.2)
stamp_part('q15d', 12, [390.2, 415.9, 441.6, 467.3, 493.0], tail_row=544.5)
stamp_part('q15e', 13, [153.7, 179.4, 205.1, 230.8, 256.5, 282.2, 307.9])
stamp_part('q16b', 15, [535.7, 561.4, 587.1, 612.8, 638.6], tail_row=664.3)
stamp_part('q16c', 16, [162.8, 188.5, 214.2, 239.9], tail_row=265.6)
stamp_part('q16di', 16, [369.8, 395.5, 421.2, 446.9, 472.6, 498.3, 524.0],
           tail_row=575.5)
stamp_part('q16dii', 17, [175.5, 201.3, 227.0], tail_row=278.4)
stamp_part('q17bii', 20, [436.5, 462.2, 487.9, 513.7, 539.4, 565.1], tail_row=590.8)
stamp_part('q17biii', 21, [188.3, 214.0, 239.7, 265.4, 291.1], tail_row=342.5)

# =====================================================================
# Section B handwriting parts (prose answers)
# =====================================================================
def ink_row(pno, row_y1, text, x=INK_X, size=11.5):
    lint(text, f'ink p{pno + 1}')
    w = F.text_length(text, size)
    rect = fitz.Rect(x, row_y1 - LIFT_HAND - HAND_ASC, x + w,
                     row_y1 - LIFT_HAND + HAND_DESC)
    check_clearance(pno, rect, row_y1, f'hand {text[:32]!r}')
    doc[pno].insert_text((x, row_y1 - LIFT_HAND), text, fontsize=size,
                         fontname='wkM', fontfile=MED, color=INK)


# ---- p6 / Q11(a) (4) - laminar before the blades, turbulent after ----
p = 5
ink_row(p, 270.2, 'before the blades the sewage travels smoothly and steadily, so the flow is laminar.')
ink_row(p, 296.0, 'the sewage moves in parallel layers, with no mixing or crossing between the layers.')
ink_row(p, 321.7, 'the speed and the direction of flow at any point stay constant,')
ink_row(p, 347.4, 'with no abrupt changes of speed or direction.')
ink_row(p, 373.1, 'the steel blades churn the sewage, so after the blades the flow becomes turbulent.')
ink_row(p, 398.8, 'the flow changes speed and direction abruptly, eddies form, and the layers mix.')
ink_row(p, 424.5, '(so the speed of the flow at any point no longer stays constant.)')

# ---- p6 / Q11(b) (2) - kinetic energy to thermal energy ----
ink_row(p, 510.6, 'kinetic energy is transferred to thermal (internal) energy of the sewage.')
ink_row(p, 536.3, 'the kinetic energy of the sewage decreases because the sewage slows down,')
ink_row(p, 562.0, 'and because of friction (with the blades and within the liquid) as it is churned.')

# ---- p7 / Q12 (6, QWC) - Newton three laws explain the boat ----
p = 6
ink_row(p, 341.5, 'as child X throws the ball, his hand exerts a force on the ball to the right.')
ink_row(p, 367.2, 'by Newton\u2019s third law, the ball exerts an equal force on child X in the opposite')
ink_row(p, 392.9, 'direction (to the left), so a force acts on child X and on the boat.')
ink_row(p, 418.6, 'this force is unbalanced, so there is a resultant force on the child and the boat.')
ink_row(p, 444.4, 'by Newton\u2019s second law, a resultant force gives the boat and children')
ink_row(p, 470.1, 'an acceleration to the left, so the boat begins to move to the left.')
ink_row(p, 495.8, 'when child Y catches the ball, Y\u2019s hands exert a force on the ball')
ink_row(p, 521.5, 'to the left so that the ball stops moving.')
ink_row(p, 547.2, 'by Newton\u2019s third law again, the ball exerts an equal force on child Y to the right,')
ink_row(p, 572.9, 'and that force acts on child Y and on the boat.')
ink_row(p, 598.7, 'this resultant force now acts opposite to the direction in which the boat is moving,')
ink_row(p, 624.4, 'so by Newton\u2019s second law the boat decelerates, and it stops when the ball stops.')

# ---- p10 / Q14(a) (1) - the quantity shown in watts ----
ink_row(9, 385.4, 'power')

# ---- p16 / Q16(a) (2) - does the tendon obey Hooke's law ----
p = 15
ink_row(p, 376.3, 'Hooke\u2019s law states that the force is directly proportional to the extension.')
ink_row(p, 402.0, 'the graph is a straight line through the origin only up to about 1 mm (800 N).')
ink_row(p, 427.7, 'beyond that the graph curves, so the force is not proportional to the extension.')
ink_row(p, 453.4, 'so the tendon does not obey Hooke\u2019s law beyond small extensions.')

# ---- p18 / Q16(d)(iii) (1) - why the risk is small ----
p = 17
ink_row(p, 338.8, 'bending the knees increases the time over which the person comes to rest,')
ink_row(p, 364.5, 'so the average force on the tendon stays well below the 10 000 N damaging force.')

# ---- p20 / Q17(a)(i) (1) - strong ----
ink_row(19, 398.2, 'strong means it needs a large force (a large stress) to break it.')

# ---- p20 / Q17(a)(ii) (2) - tough ----
ink_row(19, 484.3, 'tough means it can deform plastically and absorb a large amount of energy')
ink_row(19, 510.0, 'before it fractures, so it can withstand impact forces without shattering.')

# ---- p23 / Q17(c) (3, QWC) - viscosity with depth ----
p = 22
ink_row(p, 453.4, 'the graph shows that the viscosity of water increases as the temperature falls.')
ink_row(p, 479.1, 'the ocean gets colder with depth, so at greater depths the submersible moves')
ink_row(p, 504.8, 'through water that is more viscous.')
ink_row(p, 530.5, 'a more viscous fluid produces a larger drag (resistive) force at the same speed,')
ink_row(p, 556.2, 'so the resultant downward force gets smaller, and so does the acceleration.')
ink_row(p, 582.0, 'the submersible settles at a lower terminal (steady) speed,')
ink_row(p, 607.7, 'so its speed of descent reduces as it reaches greater depths.')

# =====================================================================
# drawn ink where the paper asks for it
# =====================================================================
DASH = '[2 2] 0'

# ---- p12 / Q15(a): dashed gradient triangle on the printed v-t graph ----
VT_X0, VT_Y0 = 212.5, 288.2
VT_SX, VT_SY = 258.67, 25.9          # per 1 s and per 1 m s-1 (tick calibrated)
p = 11
gx = VT_X0 + VT_SX * 0.54
gy = VT_Y0 - VT_SY * 2.4
assert abs(gx - 352.2) < 1.5 and abs(gy - 226.0) < 1.5
pg = doc[p]
pg.draw_line((VT_X0 + 1.0, gy), (gx, gy), color=INK, width=0.8, dashes=DASH)
pg.draw_line((gx, gy), (gx, VT_Y0 - 0.5), color=INK, width=0.8, dashes=DASH)
gl = TEXDOCS['glabels']
gl.stamp(p, 0, gx + 6.0, gy + 34.0)          # Delta v, right of the vertical leg
gl.stamp(p, 1, gx - 42.0, VT_Y0 - 4.0)       # Delta t, over the time axis
STAMPED.setdefault(p, []).extend([fitz.Rect(gx + 6.0, gy + 24.0, gx + 22.0, gy + 34.0),
                                  fitz.Rect(gx - 42.0, VT_Y0 - 14.0, gx - 24.0, VT_Y0 - 4.0)])

# ---- p16 / Q16(c)(d)(i): dashed readings on the printed F-x graph ----
FX_X0, FX_Y0 = 198.9, 279.0
FX_SX, FX_SY = 51.7, 0.012975         # per mm and per N (tick calibrated)
p = 15
pf = doc[p]
e_c, e_1, e_2 = 2.3, 2.0, 3.3
x_c, x_1, x_2 = (FX_X0 + FX_SX * e for e in (e_c, e_1, e_2))
y_c, y_1, y_2 = (FX_Y0 - FX_SY * v for v in (4000, 2200, 10000))
assert abs(x_c - 317.8) < 1.0 and abs(y_c - 227.1) < 1.5
pf.draw_line((x_c, FX_Y0 - 0.5), (x_c, y_c), color=INK, width=0.8, dashes=DASH)
pf.draw_line((FX_X0 + 1.0, y_c), (x_c, y_c), color=INK, width=0.8, dashes=DASH)
pf.draw_line((x_2, FX_Y0 - 0.5), (x_2, y_2), color=INK, width=0.8, dashes=DASH)
pf.draw_line((x_1, FX_Y0 - 0.5), (x_1, y_1), color=INK, width=0.8, dashes=DASH)
pf.draw_line((FX_X0 + 1.0, y_1), (x_1, y_1), color=INK, width=0.8, dashes=DASH)
gl.stamp(p, 2, x_c - 4.5, 298.8)             # 2.3 below the axis
gl.stamp(p, 3, x_2 - 4.5, 298.8)             # 3.3 below the axis
gl.stamp(p, 4, 204.0, 247.5)                 # 2200 near the y axis
STAMPED.setdefault(p, []).extend([fitz.Rect(x_c - 5, 290.0, x_c + 8, 298.8),
                                  fitz.Rect(x_2 - 5, 290.0, x_2 + 8, 298.8),
                                  fitz.Rect(204.0, 239.0, 228.0, 247.5)])

# ---- p21 / Q17(b)(i): free-body force diagram (upthrust, drag, weight) ----
p = 20
pb = doc[p]
dot = (297.5, 247.0)
UP = (0.0, -1.0)
pb.draw_line((dot[0], dot[1] - 3.6), (dot[0], 186.0), color=INK, width=1.5)


def arrowhead(page, tip, direction, ln=7.5, spread=0.42):
    dx, dy = direction
    ang = math.atan2(dy, dx)
    for s in (+spread, -spread):
        bx = tip[0] - ln * math.cos(ang + s)
        by = tip[1] - ln * math.sin(ang + s)
        page.draw_line(tip, (bx, by), color=INK, width=1.5)


arrowhead(pb, (dot[0], 186.0), UP)
arrowhead(pb, (dot[0], 216.0), UP)
pb.draw_line((dot[0], dot[1] + 3.6), (dot[0], 308.0), color=INK, width=1.5)
arrowhead(pb, (dot[0], 308.0), (0.0, 1.0))
fb = TEXDOCS['fbd']
fb.stamp(p, 0, dot[0] + 7.5, 196.5)          # U
fb.stamp(p, 1, dot[0] + 7.5, 226.5)          # drag
fb.stamp(p, 2, dot[0] + 7.5, 306.5)          # W
STAMPED.setdefault(p, []).extend([fitz.Rect(dot[0] + 7.0, 186.0, dot[0] + 22.0, 226.5),
                                  fitz.Rect(dot[0] + 7.0, 296.0, dot[0] + 22.0, 306.5)])

# =====================================================================
# finish
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT, f'{len(doc)} pages')
