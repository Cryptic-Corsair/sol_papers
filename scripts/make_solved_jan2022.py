"""
WPH11/01 January 2022 (P67154A) - solved paper generator.

Layer: original vector QP pages (clean Pearson print, no stamps) + LXGW WenKai
ink aligned to the printed answer grid. House standard for the WPH11/12 family:
INK #142985 for student working, LIGHT #7082bd for mark-scheme alternatives.

Answer methodology (binding):
  * answers come only from the official mark scheme WPH11_01_MS_2201, with the
    scheme's points linked using because / so / and
  * light-blue lines quote the scheme's own or / ecf / allow alternatives
  * diagram ink where it helps, MS wording where it matters:
      Q13(a) vertical component of T constructed on the free-body diagram
      Q14    R and W force arrows beside the lift
      Q16(d) the velocity-length sketch (the MS answer itself, drawn because
             the MS gives no drawing to crop)
      Q18(a) velocity components drawn to scale at the true 25 degrees
Guard rails (playbook section 5.5): identity asserts, mark map, every number
asserted in code, forbidden characters, glyph coverage, row double-use lock,
collision checks against printed text / boxes / earlier ink, overflow checks.
Space policy: answers fit the printed rows, unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-jan-qp.pdf'
MSSRC = '/home/z/my-project/work/sources/wph11-2022-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2022-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue - student working
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue - alternatives
RIGHT = 551.0

# ------------------------------------------------------------------
# identity of both sources (playbook 3.2 - a wrong file cannot build)
# ------------------------------------------------------------------
_ms_check = fitz.open(MSSRC)
_ms_all = '\n'.join(p.get_text() for p in _ms_check)
assert _ms_check.page_count == 14
assert 'Mark Scheme (Results)' in _ms_all
assert 'January 2022' in _ms_all
assert 'WPH11_01_MS_2201' in _ms_all
assert 'Mechanics and Materials' in _ms_all
_ms_check.close()

doc = fitz.open(SRC)
_all = '\n'.join(p.get_text() for p in doc)
assert doc.page_count == 28
assert 'WPH11/01' in _all
assert 'UNIT 1: Mechanics and Materials' in _all
assert 'P67154A' in _all
assert 'The total mark for this paper is 80' in _all
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all
assert 'TOTAL FOR PAPER = 80 MARKS' in _all
assert 'Write your name here' not in _all  # a QP, not an MS

# ------------------------------------------------------------------
# mark map and MCQ key, transcribed from the MS, asserted
# ------------------------------------------------------------------
MARKS = {11: 7, 12: 8, 13: 9, 14: 6, 15: 10, 16: 10, 17: 11, 18: 9}
assert sum(MARKS.values()) == 70, MARKS
assert sum(MARKS.values()) + 10 == 80
assert MARKS[11] == 2 + 2 + 3
assert MARKS[12] == 2 + 4 + 2
assert MARKS[13] == 3 + 3 + 3
assert MARKS[15] == 2 + 4 + 4
assert MARKS[16] == 2 + 2 + 2 + 4
assert MARKS[17] == 2 + 3 + 2 + 4
assert MARKS[18] == 2 + 4 + 3
MS_MCQ = ['A', 'D', 'A', 'C', 'C', 'B', 'B', 'A', 'C', 'B']

# ------------------------------------------------------------------
# every number asserted in code before it is written (playbook rule 6)
# ------------------------------------------------------------------
_g = 9.81

# Q11(b)(i)  m = p / v
_mA = 1.80e17 / 2.19e3
assert abs(_mA - 8.2192e13) < 1e11 and round(_mA / 1e13, 2) == 8.22
# Q11(b)(ii) momentum conservation with the combined mass
_p2 = 1.80e17 + 5.90e12 * 15.0e3
assert abs(_p2 - 2.685e17) < 1e14
_m2 = _mA + 5.90e12
assert abs(_m2 - 8.809e13) < 1e11
_v2 = _p2 / _m2
assert 3040 < _v2 < 3056 and ('%.2e' % _v2).startswith('3.05')

# Q12(b) energy for the lift minus energy returned by the counterweight
_E1 = 2250 * _g * 40.0
_E2 = 1300 * _g * 40.0
assert abs(_E1 - 8.829e5) < 1.0 and abs(_E2 - 5.1012e5) < 1.0
_dE = _E1 - _E2
assert abs(_dE - 3.7278e5) < 1.0
_P = _dE / 30.0
assert abs(_P - 1.2426e4) < 2.0 and abs(_P / 1e3 - 12.426) < 0.01
# Q12(c) efficiency = useful / total, MS path 12.4 / (12.4 + 3.6)
_eff = 12.4 / (12.4 + 3.6)
assert abs(_eff - 0.775) < 1e-9

# Q13(a) 650 = 2 T cos 76
_T = 0.5 * 650.0 / math.cos(math.radians(76.0))
assert abs(_T - 1343.4) < 1.0 and abs(_T / 1e3 - 1.34) < 0.005
# Q13(b)(i) stretched half length from sin 76, strain
_half = 60.0 / math.sin(math.radians(76.0))
assert abs(_half - 61.836) < 0.02 and round(_half, 1) == 61.8
_dx = 2 * _half - 120.0
assert abs(_dx - 3.67) < 0.05 and round(_dx, 1) == 3.7
_eps = _dx / 120.0
assert abs(_eps - 0.0306) < 0.0005 and round(_eps, 3) == 0.031
# Q13(b)(ii) stress and Young modulus
_sig = _T / 3.14e-4
assert abs(_sig - 4.2784e6) < 2e3 and round(_sig / 1e6, 2) == 4.28
_EY = _sig / 0.031
assert abs(_EY - 1.3805e8) < 1e5 and round(_EY / 1e8, 2) == 1.38

# Q15(b)(i) volume, submerged volume, mass of displaced water
_Vcy = math.pi * (1.05e-2) ** 2 * 4.0e-2
assert abs(_Vcy - 1.38544e-5) < 1e-8 and round(_Vcy * 1e5, 2) == 1.39
_Vdis = 0.63 * 1.39e-5           # MS example rounds the cylinder volume first
assert abs(_Vdis - 8.757e-6) < 1e-8
_mcy = 1.0e3 * _Vdis
assert abs(_mcy - 8.757e-3) < 1e-6 and round(_mcy * 1e3, 2) == 8.76
# Q15(b)(ii) gold cylinder, MS path with the rounded intermediate values
_Vm = 8.76e-3 / 8.7e3
assert abs(_Vm - 1.0069e-6) < 1e-9
_mgold = 19.3e3 * 1.0e-6
assert abs(_mgold - 1.93e-2) < 1e-6
_Vneed = _mgold / 1.0e3
assert abs(_Vneed - 1.93e-5) < 1e-8 and _Vneed > 1.39e-5   # so it sinks

# Q16(a) kinetic energy of the ball
_Ek = 0.5 * 12e-3 * (8.0e-2) ** 2
assert abs(_Ek - 3.84e-5) < 1e-8
# Q16(b) elastic energy equals kinetic energy, force
_F16 = _Ek / 0.025
assert abs(_F16 - 1.536e-3) < 1e-7
# Q16(c) stiffness
_k16 = _F16 / 0.05
assert abs(_k16 - 0.03072) < 1e-6 and round(_k16, 3) == 0.031

# Q17(b)(i) Stokes drag and resultant
_drag = 6 * math.pi * 7.1e-2 * 2.25e-3 * 5.2e-3
assert abs(_drag - 1.56583e-5) < 1e-8 and round(_drag * 1e5, 1) == 1.6
_res = 2.3e-5 - 1.6e-5
assert abs(_res - 7e-6) < 1e-9
# Q17(b)(ii) terminal (maximum) speed
_vmax = 2.30e-5 / (6 * math.pi * 7.1e-2 * 2.25e-3)
assert abs(_vmax - 7.6382e-3) < 1e-6 and round(_vmax * 1e3, 1) == 7.6

# Q18(a) components of 35 m/s at 25 degrees
_vx = 35.0 * math.cos(math.radians(25.0))
_vy = 35.0 * math.sin(math.radians(25.0))
assert abs(_vx - 31.7209) < 0.01 and abs(_vy - 14.7915) < 0.01
# Q18(b) time to cross 100 m, then vertical drop in that time
_t18 = 100.0 / 31.7
assert abs(_t18 - 3.1534) < 0.01 and round(_t18, 2) == 3.15
_s18 = -14.8 * _t18 + 0.5 * _g * _t18 ** 2
assert abs(_s18 - 2.135) < 0.03 and _s18 < 3.0    # lands on the other side
# MS alternative, time to descend the 3.0 m bank height
_t3 = (14.8 + math.sqrt(14.8 ** 2 + 4 * 0.5 * _g * 3.0)) / _g
assert abs(_t3 - 3.209) < 0.01 and round(_t3, 2) == 3.21
# light note in 12(b), resultant-force route
_Fres12 = (2250 - 1300) * _g
assert abs(_Fres12 - 9319.5) < 1.0 and abs(_Fres12 / 1e3 - 9.32) < 0.005

print('identity and numeric assertions passed')

# ------------------------------------------------------------------
# ink helpers (dual-colour family standard, full guard rails)
# ------------------------------------------------------------------
PROBLEMS = []
SPANS = {}
BOXES = {}
INKRECTS = {}
ROWS_USED = {}
TAILS_USED = {}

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
    for bad in ('\u2014', '\u2013', ':', ';'):
        assert bad not in s, 'forbidden character %r in %r' % (bad, s)


def _glyphs(s, font, tag):
    for ch in s:
        if ord(ch) > 127 and not font.has_glyph(ord(ch)):
            PROBLEMS.append('%s missing glyph %r in %r' % (tag, ch, s))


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


F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
DX, DY = 0.0, 0.0


def W(seg, size):
    w = 0.0
    for k, s in seg:
        if isinstance(s, str):
            _guard_text(s)
            _glyphs(s, F, 'ink')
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
            page.insert_text((x + DX, base + DY), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, size)
        elif k == 'sup':
            page.insert_text((x + DX, base - 3.6 + DY), s, fontsize=8.3, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'sub':
            page.insert_text((x + DX, base + 3.0 + DY), s, fontsize=8.3, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'root':
            r = F.text_length('\u221a', size)
            page.insert_text((x + DX, base + DY), '\u221a', fontsize=size, fontname=fname, fontfile=ffile, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x + DX, base + DY), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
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


def ink_line(pno, row_y, segs, size=11.5, x=47, tag=''):
    used = ROWS_USED.setdefault(pno, [])
    assert all(abs(row_y - u) > 1.0 for u in used), \
        'row %.2f on page %d written twice (%s)' % (row_y, pno + 1, tag)
    used.append(row_y)
    _w = W(segs, size) + x
    check_width((str(pno + 1), 'y%.0f %s' % (row_y, tag)), _w)
    INKRECTS[pno].append(fitz.Rect(x, row_y - 2.2 - size, max(x, _w), row_y + 1.5))
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)


def light_line(pno, row_y, text, x=47, size=9.5):
    _guard_text(text)
    _glyphs(text, R, 'note')
    used = ROWS_USED.setdefault(pno, [])
    assert all(abs(row_y - u) > 1.0 for u in used), \
        'note row %.2f on page %d written twice' % (row_y, pno + 1)
    used.append(row_y)
    w = R.text_length(text, size) + x
    check_width((str(pno + 1), 'light y%.0f' % row_y), w)
    INKRECTS[pno].append(fitz.Rect(x, row_y - 1.8 - size, w, row_y + 1.5))
    doc[pno].insert_text((x + DX, row_y - 1.8 + DY), text, fontsize=size, fontname='wkR', fontfile=REG, color=LIGHT)


def mcq_reason(pno, y0, lines, x=414, size=9.5):
    yy = y0 + 1
    for ln in lines:
        _guard_text(ln)
        _glyphs(ln, R, 'mcq note')
        w = R.text_length(ln, size) + x
        check_width((str(pno + 1), 'mcq'), w)
        rect = fitz.Rect(x, yy - size, w, yy + 3)
        hit = _hits(pno, rect)
        if hit:
            PROBLEMS.append('p%d mcq note %r hits %s' % (pno + 1, ln[:28], hit))
        doc[pno].insert_text((x + DX, yy + DY), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
        yy += 12.6
    INKRECTS[pno].append(fitz.Rect(x, y0 - size + 1, max(R.text_length(l, size) + x for l in lines), yy - 12.6 + 3))


def cross(page, bx, by):
    # double lock part 1 - the box must exist in the live PDF
    found = [r for r in BOXES[page.number]
             if abs(r.x0 - bx) < 2.5 and abs(r.y0 - by) < 2.5]
    if not found:
        PROBLEMS.append('p%d no option box at (%.1f, %.1f)' % (page.number + 1, bx, by))
    c = (bx + 3.4, by + 3.4)
    a = 3.05
    page.draw_line((c[0] - a, c[1] - a), (c[0] + a, c[1] + a), color=INK, width=1.25)
    page.draw_line((c[0] - a, c[1] + a), (c[0] + a, c[1] - a), color=INK, width=1.25)


def tail_value(pno, tail_y0, segs, tag=''):
    used = TAILS_USED.setdefault(pno, [])
    assert all(abs(tail_y0 - u) > 1.0 for u in used), \
        'tail %.2f on page %d written twice' % (tail_y0, pno + 1)
    used.append(tail_y0)
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                # the printed label ends with '=' ('Strain = ', 'Force = ' ...)
                if s['text'].rstrip().endswith('=') and tail_y0 - 16 < s['origin'][1] < tail_y0 + 3:
                    x = s['bbox'][2] + 5
                    break
    if x is None:
        PROBLEMS.append('p%d tail %s found no = label, using fallback' % (pno + 1, tag))
        x = 442
    _w = W(segs, 11.5) + x
    check_width((str(pno + 1), 'tail %s' % tag), _w)
    INKRECTS[pno].append(fitz.Rect(x, tail_y0 - 1.8 - 11.5, max(x, _w), tail_y0 + 1.5))
    draw_seg(page, x, tail_y0 - 1.8, segs, 11.5, INK)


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


def note(page, x, y, text, color=INK, size=9.5, font='wkR', ffile=REG, check=True):
    _guard_text(text)
    _glyphs(text, R if font == 'wkR' else F, 'diagram note')
    w = (R if font == 'wkR' else F).text_length(text, size) + x
    check_width((str(page.number + 1), 'note'), w)
    if check:
        hit = _hits(page.number, fitz.Rect(x, y - size, w, y + 3))
        if hit:
            PROBLEMS.append('p%d note %r hits %s' % (page.number + 1, text[:28], hit))
    page.insert_text((x + DX, y + DY), text, fontsize=size, fontname=font, fontfile=ffile, color=color)


# ---------- dynamic row extraction (from the pristine QP) ----------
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
    if r:
        ROWS[p] = r
    if t:
        TAILS[p] = t


def Rb(pno, y0, i=0):
    ys = [y for y in ROWS.get(pno, []) if y >= y0 - 1.5]
    return ys[i]


def T_(pno, i):
    return TAILS[pno][i]


def t_(s):
    return ('t', s)


def sup(s):
    return ('sup', s)


def sub(s):
    return ('sub', s)


def rt(s):
    return ('root', s)


def fr(num, den):
    return ('frac', (num, den))


HALF = fr([t_('1')], [t_('2')])

# =====================================================================
# SECTION A - crosses + side reasons (MS: "X is incorrect because ...")
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [446.5, 470.5, 494.5, 518.5], 0,
     ['velocity is 3 m \u00f7 6 s, not',
      '6 m \u00f7 3 s, and displacement',
      'is measured from 0, not \u22121,',
      'so A']),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 3,
     ['mass is a scalar while force',
      'and acceleration are vectors,',
      'so only row D fits all three']),
    (2, 65.1, [566.5, 590.5, 614.5, 638.5], 0,
     ['the velocity changes from',
      'positive to negative, so the',
      'displacement rises, flattens',
      'and then falls, which is A']),
    (3, 60.6, [410.5, 458.5, 506.5, 554.5], 2,
     ['the magnitude adds squares,',
      'v = \u221a(8\u00b2 + 5\u00b2), and the angle',
      'comes from a tangent, with',
      'tan \u03b8 = 8/5, so C']),
    (4, 65.1, [134.5, 170.5, 206.5, 242.5], 2,
     ['from rest, s = \u00bdat\u00b2 gives',
      'a = 2s/t\u00b2, with the 2 above',
      'the line and 0.63 squared,',
      'which is C']),
    (4, 65.1, [542.5, 566.5, 590.5, 614.5], 1,
     ['a greater viscosity reduces',
      'the terminal velocity, giving',
      'a lower gradient, which is B']),
    (5, 60.6, [350.5, 374.5, 398.5, 422.5], 1,
     ['in A, P and R act on the same',
      'object, in C, Q and S do, and',
      'P and S are not the same type',
      'of force, so B is the pair']),
    (5, 60.6, [554.5, 578.5, 614.5, 650.5], 0,
     ['the same stress needs four',
      'times the tension when the',
      'diameter doubles, because',
      'the area is four times, so A']),
    (6, 65.1, [266.5, 290.5, 314.5, 338.5], 2,
     ['moments balance about the',
      'centre of mass, giving C, and',
      'the total reaction equals W']),
    (6, 65.1, [458.5, 482.5, 506.5, 530.5], 1,
     ['one watt is one joule per',
      'second and 1 N = 1 kg m s\u207b\u00b2,',
      'so A, C and D are equivalent,',
      'which leaves B']),
]
_crossed = []
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    _crossed.append('ABCD'[idx])
    mcq_reason(pno, ys[0], reason)
# double lock part 2 - crossed letters equal the MS transcription
assert _crossed == MS_MCQ, (_crossed, MS_MCQ)

# =====================================================================
# SECTION B (MS pages 5-13)
# =====================================================================

# ---- p8 / Q11 (7): asteroids, momentum ----
p = 7
# MS 11(a): total momentum before = total momentum after, provided no
# external resultant force acts
ink_line(p, Rb(p, 340.5, 0), [t_('the total momentum before a collision equals the total momentum after it,')])
ink_line(p, Rb(p, 340.5, 1), [t_('provided no external resultant force acts on the system')])
# MS 11(b)(i): p = mv, m = 8.22 x 10^13 kg
ink_line(p, Rb(p, 529.2, 0), [t_('p = m v gives 1.80 \u00d7 10'), sup('17'), t_(' = m \u00d7 2.19 \u00d7 10'), sup('3'), t_(', so m = 1.80 \u00d7 10'), sup('17'), t_(' \u00f7 2.19 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 529.2, 1), [t_('m = 8.22 \u00d7 10'), sup('13'), t_(' kg, as stated')])
# MS 11(b)(ii): p = mv with combined final mass, momentum conservation,
# v = 2.685e17 / 8.81e13 = 3.05 x 10^3 m s-1 (ecf)
p = 8
ink_line(p, Rb(p, 148.4, 0), [t_('momentum is conserved, so the total momentum before the collision equals the')])
ink_line(p, Rb(p, 148.4, 1), [t_('momentum after, and asteroid B adds its momentum to that of asteroid A')])
ink_line(p, Rb(p, 148.4, 2), [t_('p = 1.80 \u00d7 10'), sup('17'), t_(' + (5.90 \u00d7 10'), sup('12'), t_(' \u00d7 15.0 \u00d7 10'), sup('3'), t_(') = 2.685 \u00d7 10'), sup('17'), t_(' N s')])
ink_line(p, Rb(p, 148.4, 3), [t_('after the collision the combined mass is 8.22 \u00d7 10'), sup('13'), t_(' + 5.90 \u00d7 10'), sup('12')])
ink_line(p, Rb(p, 148.4, 4), [t_('= 8.81 \u00d7 10'), sup('13'), t_(' kg, with the mass of A from (b)(i)')])
ink_line(p, Rb(p, 148.4, 5), [t_('momentum conservation gives  2.685 \u00d7 10'), sup('17'), t_(' = 8.81 \u00d7 10'), sup('13'), t_(' \u00d7 v')])
ink_line(p, Rb(p, 148.4, 6), [t_('v = 2.685 \u00d7 10'), sup('17'), t_(' \u00f7 8.81 \u00d7 10'), sup('13'), t_(' = 3.05 \u00d7 10'), sup('3'), t_(' m s'), sup('\u22121')])
light_line(p, Rb(p, 148.4, 7), 'ecf from (b)(i)')
tail_value(p, T_(p, 0), [t_('3.05 \u00d7 10'), sup('3'), t_(' m s'), sup('\u22121')])

# ---- p10-11 / Q12 (8): lift + counterweight ----
# MS 12(a): work from the motor is reduced, because there is energy transfer
# between the counterweight and the lift (or it reduces the required force)
p = 9
ink_line(p, Rb(p, 450.2, 0), [t_('the amount of work from the electric motor is reduced, because there is')])
ink_line(p, Rb(p, 450.2, 1), [t_('energy transfer between the counterweight and the lift')])
light_line(p, Rb(p, 450.2, 2), 'or the counterweight reduces the force required from the motor')
# MS 12(b): dEgrav for lift and counterweight, conservation of energy,
# P = W/t = 3.728e5 / 30 = 12.4 kW; or resultant force method
p = 10
ink_line(p, Rb(p, 172.3, 0), [t_('energy to raise the lift and people,  \u0394E'), sub('1'), t_(' = m g \u0394h = 2250 \u00d7 9.81 \u00d7 40.0')])
ink_line(p, Rb(p, 172.3, 1), [t_('\u0394E'), sub('1'), t_(' = 8.83 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 2), [t_('the falling counterweight gives back \u0394E'), sub('2'), t_(' = 1300 \u00d7 9.81 \u00d7 40.0 = 5.10 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 3), [t_('by conservation of energy the motor supplies 8.83 \u00d7 10'), sup('5'), t_(' \u2212 5.10 \u00d7 10'), sup('5')])
ink_line(p, Rb(p, 172.3, 4), [t_('= 3.73 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 5), [t_('P = W \u00f7 t = 3.73 \u00d7 10'), sup('5'), t_(' \u00f7 30.0 = 1.24 \u00d7 10'), sup('4'), t_(' W = 12.4 kW')])
light_line(p, Rb(p, 172.3, 6), 'or the resultant force is (2250 \u2212 1300) \u00d7 9.81 = 9.32 kN and P = Fv with v = 40.0 \u00f7 30.0')
# MS 12(c): efficiency = useful output / total input = 12.4 / 16.0 = 0.775
ink_line(p, Rb(p, 459.7, 0), [t_('efficiency = useful power output \u00f7 total power input = 12.4 \u00f7 (12.4 + 3.6)')])
ink_line(p, Rb(p, 459.7, 1), [t_('efficiency = 0.775 = 0.78')])
light_line(p, Rb(p, 459.7, 2), 'ecf from (b)')
tail_value(p, T_(p, 0), [t_('0.78')])

# ---- p12 / Q13(a) (3): Tyrolean traverse tension ----
# MS: vertical component = T cos 76; 650 = 2 x vertical component;
# T = 1.34 x 10^3 N
p = 11
ink_line(p, Rb(p, 612.3, 0), [t_('the climber is in equilibrium, so the vertical components of the two')])
ink_line(p, Rb(p, 612.3, 1), [t_('tensions together balance the weight, and each is T cos 76\u00b0')])
ink_line(p, Rb(p, 612.3, 2), [t_('650 N = 2 \u00d7 T cos 76\u00b0')])
ink_line(p, Rb(p, 612.3, 3), [t_('T = \u00bd \u00d7 650 \u00f7 cos 76\u00b0 = 1343 N')])
ink_line(p, Rb(p, 612.3, 4), [t_('T = 1.34 \u00d7 10'), sup('3'), t_(' N, as stated')])
# diagram ink - vertical component arrow built on the free-body diagram,
# anchored on the right rope, clear of the printed 76 degree arc and labels
pg = doc[p]
arrow(pg, 335, 448.7, 335, 400, INK, 1.0, 5)
INKRECTS[p].append(fitz.Rect(332, 396, 338, 452))
note(pg, 340, 412, 'T cos 76\u00b0', color=INK)
note(pg, 340, 423, 'each rope', color=INK)
INKRECTS[p].append(fitz.Rect(338, 402, 386, 427))

# ---- p13 / Q13(b) (6): strain + Young modulus ----
# MS 13(b)(i): sin 76 gives the stretched length, eps = dx/x = 0.031
p = 12
ink_line(p, Rb(p, 297.5, 0), [t_('the climber hangs at the mid-point, so sin 76\u00b0 gives the stretched length')])
ink_line(p, Rb(p, 297.5, 1), [t_('of each half,  (x + \u0394x) \u00f7 2 = 60 \u00f7 sin 76\u00b0 = 61.8 m')])
ink_line(p, Rb(p, 297.5, 2), [t_('\u0394x = 2 \u00d7 61.8 \u2212 120 = 3.7 m')])
ink_line(p, Rb(p, 297.5, 3), [t_('\u03b5 = \u0394x \u00f7 x = 3.7 \u00f7 120')])
ink_line(p, Rb(p, 297.5, 4), [t_('\u03b5 = 0.031  (about 3%)')])
tail_value(p, T_(p, 0), [t_('0.031')])
# MS 13(b)(ii): sigma = F/A with T from (a), E = sigma/eps with eps from (b)(i)
ink_line(p, Rb(p, 556.7, 0), [t_('\u03c3 = F \u00f7 A = 1343 \u00f7 3.14 \u00d7 10'), sup('\u22124'), t_(', with the tension T from (a)')])
ink_line(p, Rb(p, 556.7, 1), [t_('\u03c3 = 4.28 \u00d7 10'), sup('6'), t_(' Pa')])
ink_line(p, Rb(p, 556.7, 2), [t_('E = \u03c3 \u00f7 \u03b5, with \u03b5 from (b)(i)')])
ink_line(p, Rb(p, 556.7, 3), [t_('E = 4.28 \u00d7 10'), sup('6'), t_(' \u00f7 0.031')])
ink_line(p, Rb(p, 556.7, 4), [t_('E = 1.38 \u00d7 10'), sup('8'), t_(' Pa')])
light_line(p, Rb(p, 556.7, 5), 'ecf from (a) and (b)(i)')
tail_value(p, T_(p, 1), [t_('1.4 \u00d7 10'), sup('8'), t_(' Pa')])

# ---- p14 / Q14* (6): scales in a lift, structured ----
# MS indicative content: the force of the scales on the student is the
# reading; at constant speed resultant is zero, reading 600 N; as the lift
# decelerates reaction < weight because there is a resultant downward force;
# reading less than 600 N, back to 600 N at rest
p = 13
ink_line(p, Rb(p, 377.3, 0), [t_('the force of the scales on the student is the reading on the scales, so')])
ink_line(p, Rb(p, 377.3, 1), [t_('each stage is decided by comparing that force R with his 600 N weight W')])
ink_line(p, Rb(p, 377.3, 2), [t_('at constant speed the resultant force on the student is zero, so R = W')])
ink_line(p, Rb(p, 377.3, 3), [t_('and the reading on the scales would be 600 N')])
ink_line(p, Rb(p, 377.3, 4), [t_('as the lift decelerates the reaction is less than the weight')])
ink_line(p, Rb(p, 377.3, 5), [t_('because there is a resultant downward force on the student')])
ink_line(p, Rb(p, 377.3, 6), [t_('so the reading on the scales is less than 600 N, because the upward')])
ink_line(p, Rb(p, 377.3, 7), [t_('force on the student is less than his weight')])
ink_line(p, Rb(p, 377.3, 8), [t_('and the reading returns to 600 N once the lift is at rest')])
# diagram ink - R (up) and W (down) arrows in the clear space left of the
# lift cage, W drawn longer because the resultant is downward while
# decelerating (MS IC4 and IC5)
pg = doc[p]
arrow(pg, 225, 272, 225, 222, INK, 1.2)
arrow(pg, 240, 222, 240, 278, INK, 1.2)
INKRECTS[p].append(fitz.Rect(222, 218, 244, 280))
note(pg, 212, 226, 'R', color=INK)
note(pg, 232, 292, 'W', color=INK)
INKRECTS[p].append(fitz.Rect(210, 216, 221, 230))
INKRECTS[p].append(fitz.Rect(230, 282, 241, 296))

# ---- p16-17 / Q15 (10): floating hollow cylinder ----
# MS 15(a): upthrust = weight of water displaced; upthrust = weight of the
# cylinder when partially submerged; overall density less than water
p = 15
ink_line(p, Rb(p, 358.9, 0), [t_('there is an upthrust equal to the weight of water displaced, and the')])
ink_line(p, Rb(p, 358.9, 1), [t_('upthrust equals the weight of the cylinder when partially submerged')])
ink_line(p, Rb(p, 358.9, 2), [t_('because the overall density of the cylinder is less than that of water')])
# MS 15(b)(i): V = pi r^2 l, 63% submerged, rho = m/V, m = 8.8e-3 kg
ink_line(p, Rb(p, 533.5, 0), [t_('volume of the cylinder,  V = \u03c0r'), sup('2'), t_('l = \u03c0 \u00d7 (1.05 \u00d7 10'), sup('\u22122'), t_(')'), sup('2'), t_(' \u00d7 4.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 533.5, 1), [t_('V = 1.39 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 533.5, 2), [t_('63% is submerged, so the volume of water displaced is 0.63 \u00d7 1.39 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 533.5, 3), [t_('V'), sub('disp'), t_(' = 8.76 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 533.5, 4), [t_('floating, so the mass of the cylinder equals the mass of water displaced,')])
ink_line(p, Rb(p, 533.5, 5), [t_('m = \u03c1V = 1.0 \u00d7 10'), sup('3'), t_(' \u00d7 8.76 \u00d7 10'), sup('\u22126')])
ink_line(p, Rb(p, 533.5, 6), [t_('m = 8.76 \u00d7 10'), sup('\u22123'), t_(' kg \u2248 8.8 \u00d7 10'), sup('\u22123'), t_(' kg, as stated')])
# MS 15(b)(ii): volume of brass from rho = m/V, mass of same volume of gold,
# volume of water needed to float, comparison and conclusion
p = 16
ink_line(p, Rb(p, 162.4, 0), [t_('the volume of metal is the same for gold and brass, so V'), sub('m'), t_(' = m \u00f7 \u03c1'), sub('brass')])
ink_line(p, Rb(p, 162.4, 1), [t_('V'), sub('m'), t_(' = 8.76 \u00d7 10'), sup('\u22123'), t_(' \u00f7 8.7 \u00d7 10'), sup('3'), t_(' = 1.0 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 162.4, 2), [t_('the mass of the same volume of gold is  m'), sub('gold'), t_(' = \u03c1'), sub('gold'), t_('V'), sub('m'), t_(' = 19.3 \u00d7 10'), sup('3'), t_(' \u00d7 1.0 \u00d7 10'), sup('\u22126')])
ink_line(p, Rb(p, 162.4, 3), [t_('m'), sub('gold'), t_(' = 1.93 \u00d7 10'), sup('\u22122'), t_(' kg')])
ink_line(p, Rb(p, 162.4, 4), [t_('to float it would need to displace 1.93 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3'), t_(' of water, but even')])
ink_line(p, Rb(p, 162.4, 5), [t_('fully submerged it displaces only 1.39 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3'), t_(', so the gold sinks')])

# ---- p18-19 / Q16 (10): pinball launcher ----
# MS 16(a): Ek = 1/2 mv^2 = 3.84 x 10^-5 J
p = 17
ink_line(p, Rb(p, 471.0, 0), [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2'), t_(' = '), HALF, t_(' \u00d7 12 \u00d7 10'), sup('\u22123'), t_(' \u00d7 (8.0 \u00d7 10'), sup('\u22122'), t_(')'), sup('2')])
ink_line(p, Rb(p, 471.0, 1), [t_('E'), sub('k'), t_(' = 3.84 \u00d7 10'), sup('\u22125'), t_(' J \u2248 3.8 \u00d7 10'), sup('\u22125'), t_(' J, as stated')])
# MS 16(b): dEel = 1/2 F dx with dEel = Ek, F = 1.54 x 10^-3 N (ecf)
ink_line(p, Rb(p, 621.6, 0), [t_('all the stored elastic energy becomes kinetic energy,')])
ink_line(p, Rb(p, 621.6, 1), [t_('\u0394E'), sub('el'), t_(' = '), HALF, t_('F\u0394x = 3.84 \u00d7 10'), sup('\u22125'), t_(' J,  with \u0394x = 5.0 \u00d7 10'), sup('\u22122'), t_(' m')])
ink_line(p, Rb(p, 621.6, 2), [t_('F = 3.84 \u00d7 10'), sup('\u22125'), t_(' \u00f7 0.025')])
ink_line(p, Rb(p, 621.6, 3), [t_('F = 1.54 \u00d7 10'), sup('\u22123'), t_(' N')])
tail_value(p, T_(p, 0), [t_('1.54 \u00d7 10'), sup('\u22123'), t_(' N')])
# MS 16(c): F = k dx, k = 0.031 N m-1 (ecf)
p = 18
ink_line(p, Rb(p, 110.4, 0), [t_('Hooke\u2019s law gives F = k \u0394x, with F and \u0394x from (b)')])
ink_line(p, Rb(p, 110.4, 1), [t_('k = 1.54 \u00d7 10'), sup('\u22123'), t_(' \u00f7 5.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 110.4, 2), [t_('k = 0.031 N m'), sup('\u22121')])
light_line(p, Rb(p, 110.4, 3), 'allow ecf from (b)')
tail_value(p, T_(p, 0), [t_('0.031 N m'), sup('\u22121')])
# (d) sketch on the printed axes (origin 202,447, x-axis to 393, L at 345):
# starts at v = 0 at the compressed length L - 5, rises with a decreasing
# positive gradient, levels off horizontal at length = L, final velocity
# 8.0 cm/s marked (this is the MS answer itself - no drawing to crop)
pg = doc[p]
pg.draw_line((315, 443.5), (315, 449.5), color=INK, width=1.0)          # L-5 tick
note(pg, 300, 459.6, 'L \u2212 5', color=INK)
INKRECTS[p].append(fitz.Rect(298, 451, 332, 463))
INKRECTS[p].append(fitz.Rect(313, 442, 317, 451))
N = 16
P0, P1, P2, P3 = (315, 447.0), (326, 410), (331, 372), (347.4, 372)
pts = []
for i in range(N + 1):
    u = i / N
    xq = (1 - u) ** 3 * P0[0] + 3 * u * (1 - u) ** 2 * P1[0] + 3 * u ** 2 * (1 - u) * P2[0] + u ** 3 * P3[0]
    yq = (1 - u) ** 3 * P0[1] + 3 * u * (1 - u) ** 2 * P1[1] + 3 * u ** 2 * (1 - u) * P2[1] + u ** 3 * P3[1]
    pts.append((xq, yq))
for i in range(N):
    pg.draw_line(pts[i], pts[i + 1], color=INK, width=1.3)
pg.draw_line((347.4, 372), (390, 372), color=INK, width=1.3)            # levels off at L
INKRECTS[p].append(fitz.Rect(313, 370, 392, 449))
dash(pg, 203, 372, 345, 372)
note(pg, 206, 368, '8.0 cm s', color=INK)
INKRECTS[p].append(fitz.Rect(204, 358, 206 + F.text_length('8.0 cm s', 9.5) + 14, 372))
# the superscript -1 of the 8.0 cm/s label, drawn right after the measured
# text width so it hugs the label
_x1 = 206 + F.text_length('8.0 cm s', 9.5)
pg.insert_text((_x1, 368 - 3.6), '\u22121', fontsize=8.3, fontname='wkM', fontfile=MED, color=INK)

# ---- p20-21 / Q17 (11): Stokes' law ----
# MS 17(a): small sphere, low speed, laminar flow (max 2)
p = 19
ink_line(p, Rb(p, 158.3, 0), [t_('Stokes\u2019 law is valid for a small sphere, moving at low speed,')])
ink_line(p, Rb(p, 158.3, 1), [t_('through laminar (steady, non-turbulent) flow.')])
# MS 17(b)(i): F = 6 pi eta r v = 1.6e-5 N, subtraction of two forces,
# resultant = 0.7 x 10^-5 N
ink_line(p, Rb(p, 366.8, 0), [t_('r = 4.5 \u00d7 10'), sup('\u22123'), t_(' \u00f7 2 = 2.25 \u00d7 10'), sup('\u22123'), t_(' m, and the drag is F = 6\u03c0\u03b7rv')])
ink_line(p, Rb(p, 366.8, 1), [t_('F = 6\u03c0 \u00d7 7.1 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.25 \u00d7 10'), sup('\u22123'), t_(' \u00d7 5.2 \u00d7 10'), sup('\u22123'), t_(' = 1.6 \u00d7 10'), sup('\u22125'), t_(' N')])
ink_line(p, Rb(p, 366.8, 2), [t_('the driving force and drag are opposite, so the resultant is their')])
ink_line(p, Rb(p, 366.8, 3), [t_('difference,  2.3 \u00d7 10'), sup('\u22125'), t_(' \u2212 1.6 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 366.8, 4), [t_('resultant = 0.7 \u00d7 10'), sup('\u22125'), t_(' N = 7 \u00d7 10'), sup('\u22126'), t_(' N')])
tail_value(p, T_(p, 0), [t_('7 \u00d7 10'), sup('\u22126'), t_(' N')])
# MS 17(b)(ii): F = 6 pi eta rv with F = 2.3e-5 N, v = 7.6 x 10^-3 m s-1
ink_line(p, Rb(p, 602.0, 0), [t_('at the maximum speed the resultant force is zero, so the drag is 2.3 \u00d7 10'), sup('\u22125'), t_(' N')])
ink_line(p, Rb(p, 602.0, 1), [t_('2.3 \u00d7 10'), sup('\u22125'), t_(' = 6\u03c0 \u00d7 7.1 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.25 \u00d7 10'), sup('\u22123'), t_(' \u00d7 v'), sub('max')])
ink_line(p, Rb(p, 602.0, 2), [t_('v'), sub('max'), t_(' = 2.3 \u00d7 10'), sup('\u22125'), t_(' \u00f7 3.01 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 602.0, 3), [t_('v'), sub('max'), t_(' = 7.6 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])
tail_value(p, T_(p, 1), [t_('7.6 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])
# MS 17(c): larger diameter gives larger drag at given speed; lower
# temperature so viscosity greater, greater viscosity larger drag; maximum
# speed decreases
p = 20
ink_line(p, Rb(p, 148.3, 0), [t_('a larger diameter gives a larger drag force at a given speed')])
ink_line(p, Rb(p, 148.3, 1), [t_('a lower temperature makes the liquid more viscous, so a greater')])
ink_line(p, Rb(p, 148.3, 2), [t_('viscosity gives a larger drag force at a given speed')])
ink_line(p, Rb(p, 148.3, 3), [t_('with the same constant driving force the larger drag is balanced at a')])
ink_line(p, Rb(p, 148.3, 4), [t_('lower speed')])
ink_line(p, Rb(p, 148.3, 5), [t_('so the maximum speed will decrease')])

# ---- p22-23 / Q18 (9): motorcyclist projectile ----
# MS 18(a): trigonometry, vx = 31.7 and vy = 14.8 m s-1
p = 21
ink_line(p, Rb(p, 342.4, 0), [t_('using trigonometry on the 35 m s'), sup('\u22121'), t_(' velocity at 25\u00b0 to the horizontal')])
ink_line(p, Rb(p, 342.4, 1), [t_('shown on the diagram,  v'), sub('x'), t_(' = 35 cos 25\u00b0,  v'), sub('y'), t_(' = 35 sin 25\u00b0')])
tail_value(p, T_(p, 0), [t_('31.7 m s'), sup('\u22121')])
tail_value(p, T_(p, 1), [t_('14.8 m s'), sup('\u22121')])
# diagram ink - components drawn to scale at the true 25 degrees (the
# printed ramp is not to scale), in the clear space above the river,
# 1.905 pt per m s-1 so the triangle matches the labelled values
pg = doc[p]
_tx, _ty = 320.0, 152.0          # tail, above the river box top edge (163)
_hx = _tx + _vx * 1.905          # 380.4
_hy = _ty - _vy * 1.905          # 123.8
arrow(pg, _tx, _ty, _hx, _ty, INK, 1.0, 5)
arrow(pg, _hx, _ty, _hx, _hy, INK, 1.0, 5)
dash(pg, _tx, _ty, _hx, _hy)
INKRECTS[p].append(fitz.Rect(_tx - 2, _hy - 2, _hx + 8, _ty + 2))
draw_seg(pg, _hx + 6, _ty + 4, [t_('v'), sub('x'), t_(' = 31.7 m s'), sup('\u22121')], 9.5, INK, 'wkR', REG)
draw_seg(pg, _hx + 6, (_ty + _hy) / 2 + 3, [t_('v'), sub('y'), t_(' = 14.8 m s'), sup('\u22121')], 9.5, INK, 'wkR', REG)
INKRECTS[p].append(fitz.Rect(_hx + 4, _hy - 2, _hx + 92, _ty + 8))
# MS 18(b): s = ux t for the 100 m crossing, s = uy t + 1/2 at^2 with a = -g,
# distance fallen 2.1 m, conclusion 2.1 < 3.0 so lands on the other side
p = 22
ink_line(p, Rb(p, 134.3, 0), [t_('horizontal, v'), sub('x'), t_(' is constant, so the time to cross the 100 m river is')])
ink_line(p, Rb(p, 134.3, 1), [t_('t = 100 \u00f7 31.7 = 3.15 s,  with v'), sub('x'), t_(' from (a)')])
ink_line(p, Rb(p, 134.3, 2), [t_('vertical in this time (down positive),  s = \u2212v'), sub('y'), t_('t + '), HALF, t_(' g t'), sup('2')])
ink_line(p, Rb(p, 134.3, 3), [t_('s = \u221214.8 \u00d7 3.15 + '), HALF, t_(' \u00d7 9.81 \u00d7 3.15'), sup('2')])
ink_line(p, Rb(p, 134.3, 4), [t_('s = \u221246.6 + 48.7 = +2.1 m fallen')])
ink_line(p, Rb(p, 134.3, 5), [t_('2.1 m < 3.0 m, so the rider lands on the other side of the river')])
light_line(p, Rb(p, 134.3, 6), 'or the time to descend 3.0 m is 3.21 s, and 3.15 s < 3.21 s, so he lands on the other side')
# MS 18(c): air resistance opposes the motion, decreases the time in the air
# (or horizontal deceleration / reduced height), horizontal distance reduced
ink_line(p, Rb(p, 454.0, 0), [t_('air resistance acts to oppose the motion of the motorcyclist')])
ink_line(p, Rb(p, 454.0, 1), [t_('so it decreases the time for which he is in the air, and it decelerates')])
ink_line(p, Rb(p, 454.0, 2), [t_('him in the horizontal direction, so his horizontal speed is reduced')])
ink_line(p, Rb(p, 454.0, 3), [t_('the horizontal distance travelled is therefore reduced, so he falls')])
ink_line(p, Rb(p, 454.0, 4), [t_('short of the far bank')])

# =====================================================================
# MS_LEDGER - the anti-invention gate. One entry per credited ink line,
# quoting the exact mark-scheme wording (whitespace-normalised) that the
# line is built from. qa_wph11_2022jan.py runs qa_common.check_ledger,
# which fails the build if any quote is not found verbatim in the
# official MS text extraction (work/sources/wph11-2022-jan-ms.txt).
# =====================================================================
MS_LEDGER = [
    # --- Section A, one per MCQ with its MS distractor analysis ---
    ('mcq1', 'MS p4 Q1', 'A is the only correct answer'),
    ('mcq1b', 'MS p4 Q1', 'B is incorrect because final displacement is measured from 0, not −1'),
    ('mcq1c', 'MS p4 Q1', 'D in incorrect because velocity is 3 m ÷ 6 s, not 6 m ÷ 3 s'),
    ('mcq2', 'MS p4 Q2', 'D is the only correct answer'),
    ('mcq2b', 'MS p4 Q2', 'A is not the correct answer because mass is a scalar and force and acceleration are vectors'),
    ('mcq3', 'MS p4 Q3', 'A is the only correct answer'),
    ('mcq3b', 'MS p4 Q3', 'C is incorrect because the velocity is always positive'),
    ('mcq4', 'MS p4 Q4', 'C is the only correct answer'),
    ('mcq4b', 'MS p4 Q4', 'B is incorrect because the magnitude is the sum of the squares not the difference and a tangent is required for the angle, not a sine.'),
    ('mcq5', 'MS p4 Q5', 'C is the only correct answer'),
    ('mcq5b', 'MS p4 Q5', 'A is incorrect because the 2 should be above the line, and the 0.63 should be squared'),
    ('mcq6', 'MS p4 Q6', 'B is the only correct answer'),
    ('mcq6b', 'MS p4 Q6', 'A is incorrect because a greater viscosity would reduce terminal velocity giving a lower gradient'),
    ('mcq7', 'MS p4 Q7', 'B is the only correct answer'),
    ('mcq7b', 'MS p4 Q7', 'A is incorrect because force P and R act on the same object'),
    ('mcq7c', 'MS p4 Q7', 'D is incorrect because forces P and S are not the same type of force.'),
    ('mcq8', 'MS p4 Q8', 'A is the only correct answer'),
    ('mcq8b', 'MS p4 Q8', 'B is incorrect because doubling the diameter gives four times the cross section, requiring four times the tension for the same stress.'),
    ('mcq9', 'MS p4 Q9', 'C is the only correct answer'),
    ('mcq9b', 'MS p4 Q9', 'A is incorrect because moments must balance about the centre of mass.'),
    ('mcq9c', 'MS p4 Q9', 'D is incorrect because the total reaction must be equal to the weight.'),
    ('mcq10', 'MS p4 Q10', 'B is the only correct answer'),
    ('mcq10b', 'MS p4 Q10', 'A is incorrect because one watt is defined as one joule per second'),
    ('mcq10c', 'MS p4 Q10', 'C is incorrect because a 1 N = 1 kg m s−2'),
    # --- Q11 momentum ---
    ('q11a-l1', 'MS p5 11(a)', 'Sum of momenta before (collision) = sum of momenta after (collision)'),
    ('q11a-l2', 'MS p5 11(a)', 'Provided no external/unbalanced/resultant force acts'),
    ('q11bi-l1', 'MS p5 11(b)(i)', 'Use of p = m v'),
    ('q11bi-l2', 'MS p5 11(b)(i)', 'm = 8.22 × 10'),
    ('q11bii-l1', 'MS p5 11(b)(ii)', 'Use of momentum conservation'),
    ('q11bii-l2', 'MS p5 11(b)(ii)', 'Use of p = m v with combined final mass'),
    ('q11bii-l3', 'MS p5 11(b)(ii)', '1.80 × 1017 N s + (5.90 × 1012 kg × 15.0 × 103 m s−1)'),
    ('q11bii-l4', 'MS p5 11(b)(ii)', '(8.219 × 1013 kg + 5.90 × 1012 kg) × v'),
    ('q11bii-l5', 'MS p5 11(b)(ii)', 'Use of momentum conservation'),
    ('q11bii-l6', 'MS p5 11(b)(ii)', 'v = 2.685 × 1017 N s ÷ 8.81 × 1013 kg = 3.048 × 103 m s−1'),
    ('q11bii-tail', 'MS p5 11(b)(ii)', 'v = 3.05 × 10'),
    ('q11bii-light', 'MS p5 11(b)(ii)', 'ecf from (i)'),
    # --- Q12 lift ---
    ('q12a-l1', 'MS p6 12(a)', 'Amount of work from the electric motor is reduced'),
    ('q12a-l2', 'MS p6 12(a)', 'Because there is energy transfer between the counterweight and the lift'),
    ('q12a-light', 'MS p6 12(a)', 'Because the counterweight reduces the force required from the motor'),
    ('q12b-l1', 'MS p6 12(b)', 'Use of ΔW = FΔx or ΔEgrav = mgΔh'),
    ('q12b-l2', 'MS p6 12(b)', 'For lift ΔEgrav = mgΔh'),
    ('q12b-l3', 'MS p6 12(b)', 'For counterweight ΔEgrav = mgΔh'),
    ('q12b-l4', 'MS p6 12(b)', 'Energy required = 8.829 × 105 J − 5.101 × 105 J = 3.728 × 105 J'),
    ('q12b-l5', 'MS p6 12(b)', 'Use of P  = W / t'),
    ('q12b-l6', 'MS p6 12(b)', 'P = 12.4 (kW)'),
    ('q12b-light', 'MS p6 12(b)', 'Calculates resultant force'),
    ('q12c-l1', 'MS p6 12(c)', 'Use of efficiency = useful power output ÷ total power input'),
    ('q12c-l2', 'MS p6 12(c)', 'Efficiency = 12.4 kW÷ (12.4 + 3.6) kW = 0.775'),
    ('q12c-tail', 'MS p6 12(c)', 'Efficiency = 0.78'),
    ('q12c-light', 'MS p6 12(c)', 'ecf from (b)'),
    # --- Q13 Tyrolean traverse ---
    ('q13a-l1', 'MS p7 13(a)', 'Vertical component of tension ='),
    ('q13a-l2', 'MS p7 13(a)', 'Use of 650 N = 2 × vertical component of tension'),
    ('q13a-l3', 'MS p7 13(a)', '650 N = 2 T cos 76°'),
    ('q13a-l4', 'MS p7 13(a)', 'T = ½ × 650 N ÷ cos 76° = 1 343 N'),
    ('q13a-tail-ink', 'MS p7 13(a)', 'T = 1.34 × 10'),
    ('q13a-draw', 'MS p7 13(a)', 'Vertical component of tension ='),
    ('q13bi-l1', 'MS p7 13(b)(i)', 'Use of sin76° or cos 14° to find new length of cord'),
    ('q13bi-l2', 'MS p7 13(b)(i)', '(x + Δx) ÷ 2 = 60 m ÷ sin 76° = 61.8 m'),
    ('q13bi-l3', 'MS p7 13(b)(i)', 'Δx = (61.8 × 2) m − 120.0 m = 3.7 m'),
    ('q13bi-l4', 'MS p7 13(b)(i)', 'Use of ε = Δx ÷ x'),
    ('q13bi-l5', 'MS p7 13(b)(i)', 'ε = 3.7 m ÷ 120 m = 0.031'),
    ('q13bi-tail', 'MS p7 13(b)(i)', 'ε = 0.03 or 3%'),
    ('q13bii-l1', 'MS p7 13(b)(ii)', 'Use of σ = F ÷ A with F = tension from (a)'),
    ('q13bii-l2', 'MS p7 13(b)(ii)', 'σ = 1.34 × 103 N ÷ 3.14 × 10−4 m2 = 4.28 MPa'),
    ('q13bii-l3', 'MS p7 13(b)(ii)', 'Use of E = σ ÷ ε'),
    ('q13bii-l4', 'MS p7 13(b)(ii)', 'E = 4.28× 106 Pa ÷ 0.031'),
    ('q13bii-tail', 'MS p7 13(b)(ii)', 'E = 1.4 × 10'),
    ('q13bii-light', 'MS p7 13(b)(ii)', 'ecf from (a) and (b)(i)'),
    # --- Q14 scales in a lift ---
    ('q14-l1', 'MS p8 14*', 'The force of the lift/scales on the student is the reading on the scales'),
    ('q14-l2', 'MS p8 14*', 'Weight/W = Reaction/R'),
    ('q14-l3', 'MS p8 14*', 'At constant speed, the resultant force on the student is zero'),
    ('q14-l4', 'MS p8 14*', 'At constant speed the reading on the scales would be 600 N.'),
    ('q14-l5', 'MS p8 14*', 'As lift decelerates reaction is less than weight'),
    ('q14-l6', 'MS p8 14*', 'As the lift decelerates there is a resultant downward force (on the student).'),
    ('q14-l7', 'MS p8 14*', 'As the lift decelerates the reading on the scales will be less than 600 N'),
    ('q14-l8', 'MS p8 14*', '(because the upward force on the student is less than his weight)'),
    ('q14-l9', 'MS p8 14*', 'At rest the reading on the scales would be 600 N'),
    ('q14-draw', 'MS p8 14*', 'The reaction/contact force is the reading on the scales'),
    # --- Q15 floating cylinder ---
    ('q15a-l1', 'MS p9 15(a)', 'There is an upthrust which is equal to the weight of water displaced'),
    ('q15a-l2', 'MS p9 15(a)', 'The upthrust is equal to the weight of the cylinder (when it’s partially submerged)'),
    ('q15a-l3', 'MS p9 15(a)', 'The (overall) density (of the cylinder) is less than the density of the water.'),
    ('q15bi-l1', 'MS p9 15(b)(i)', 'Use of Volume = πr2l'),
    ('q15bi-l2', 'MS p9 15(b)(i)', 'volume of cylinder= π × (1.05 cm)2 × 4 cm = 1.39 × 10'),
    ('q15bi-l3', 'MS p9 15(b)(i)', 'Use of 63% with their volume'),
    ('q15bi-l4', 'MS p9 15(b)(i)', '= 0.63 × 1.39 × 10−5 m3 = 8.76 × 10'),
    ('q15bi-l5', 'MS p9 15(b)(i)', 'mass of cylinder = mass of water displaced'),
    ('q15bi-l6', 'MS p9 15(b)(i)', 'Use of ρ = m / V'),
    ('q15bi-l7', 'MS p9 15(b)(i)', 'm = 8.8 × 10'),
    ('q15bii-l1', 'MS p9 15(b)(ii)', 'volume of gold = volume of brass'),
    ('q15bii-l2', 'MS p9 15(b)(ii)', 'Use of ρ = m / V to calculate the volume of brass'),
    ('q15bii-l3', 'MS p9 15(b)(ii)', 'Use of ρ = m / V to calculate the mass of the same volume of gold'),
    ('q15bii-l4', 'MS p9 15(b)(ii)', 'mass of gold = 1.00 × 10−6 m3 × 19.3 × 103 kg m−3 = 0.019 3 kg'),
    ('q15bii-l5', 'MS p9 15(b)(ii)', 'volume of water required = 0.019 3 kg ÷ (1.00 × 103 kg m−3) = 1.93 × 10−5 m3'),
    ('q15bii-l6', 'MS p9 15(b)(ii)', '1.93 × 10−5 m3 > 1.39 × 10−5 m3'),
    # --- Q16 pinball ---
    ('q16a-l1', 'MS p10 16(a)', 'Use of Ek = ½ m v2'),
    ('q16a-l2', 'MS p10 16(a)', 'Ek = 0.5 × 12 × 10−3 kg × (8.0 × 10−2 m s−1)2 = 3.84 × 10−5 J'),
    ('q16b-l1', 'MS p10 16(b)', 'Use of ΔEel = ½ F Δx'),
    ('q16b-l2', 'MS p10 16(b)', 'ΔEel = Ek = 3.84 × 10−5 J = 0.5 × F × 0.05 m'),
    ('q16b-l3', 'MS p10 16(b)', 'F = 3.84 × 10−5 J ÷ 0.025 m = 1.54 × 10−3 N'),
    ('q16b-tail', 'MS p10 16(b)', 'F = 1.5 × 10'),
    ('q16c-l1', 'MS p10 16(c)', 'Use of F = k Δx'),
    ('q16c-l2', 'MS p10 16(c)', 'k = 1.54 × 10−3 N ÷ 0.05 m = 0.031 N m−1'),
    ('q16c-tail', 'MS p10 16(c)', 'k = 0.03 N m'),
    ('q16c-light', 'MS p10 16(c)', 'allow ecf from (b)'),
    ('q16d-draw1', 'MS p10 16(d)', 'Line has initially decreasing positive gradient'),
    ('q16d-draw2', 'MS p10 16(d)', 'Line starts at v = 0 and a non-zero value of length'),
    ('q16d-draw3', 'MS p10 16(d)', 'Line levels off to horizontal at length = L'),
    ('q16d-draw4', 'MS p10 16(d)', 'Final velocity marked as 8.0 cm s−1'),
    ('q16d-draw5', 'MS p10 16(d)', 'Original compressed length marked as'),
    # --- Q17 Stokes ---
    ('q17a-l1', 'MS p11 17(a)', 'Object must be a sphere'),
    ('q17a-l1b', 'MS p11 17(a)', 'Low speed/velocity'),
    ('q17a-l2', 'MS p11 17(a)', 'Laminar flow'),
    ('q17bi-l1', 'MS p11 17(b)(i)', 'Use of F = 6π η r v'),
    ('q17bi-l2', 'MS p11 17(b)(i)', 'drag force = 6π × 7.1 × 10−2 Pa s × 2.25 × 10−3 m × 5.2 × 10−3 m s−1'),
    ('q17bi-l3', 'MS p11 17(b)(i)', 'Subtraction of two forces'),
    ('q17bi-l4', 'MS p11 17(b)(i)', 'Resultant force = 2.3 × 10−5 N − 1.6 × 10−5 N = 0.7 × 10−5 N'),
    ('q17bi-tail', 'MS p11 17(b)(i)', 'Resultant force = 7 × 10'),
    ('q17bii-l1', 'MS p11 17(b)(ii)', 'Use of F = 6π η r v with F = 2.3 × 10−5 N'),
    ('q17bii-l2', 'MS p11 17(b)(ii)', '2.30 × 10−5 N = 6π × 7.10 × 10−2 Pa s × 2.25 × 10−3 m × v'),
    ('q17bii-l3', 'MS p11 17(b)(ii)', 'v = 2.30 × 10−5 N ÷ (6π × 7.10 × 10−2 Pa s × 2.25 × 10−3 m) = 7.64 × 10−3 m s−1'),
    ('q17bii-tail', 'MS p11 17(b)(ii)', 'v = 7.6 × 10'),
    ('q17c-l1', 'MS p11 17(c)', 'Larger diameter gives larger drag force (at given speed)'),
    ('q17c-l2', 'MS p11 17(c)', 'Lower temperature so viscosity is greater'),
    ('q17c-l3', 'MS p11 17(c)', 'Greater viscosity gives larger drag force (at given speed)'),
    ('q17c-l4', 'MS p11 17(c)', 'Greater viscosity gives lower speed (for the same constant force)'),
    ('q17c-l5', 'MS p11 17(c)', 'Maximum speed will decrease'),
    # --- Q18 projectile ---
    ('q18a-l1', 'MS p12 18(a)', 'Use of appropriate trigonometry'),
    ('q18a-l2', 'MS p12 18(a)', 'vx =35 m s−1 × cos 25° = 31.7 m s−1'),
    ('q18a-l2b', 'MS p12 18(a)', 'vy =35 m s−1 × sin 25° = 14.8 m s−1'),
    ('q18a-tail1', 'MS p12 18(a)', 'vx =32 m s−1 and vy =15 m s−1'),
    ('q18a-draw', 'MS p12 18(a)', 'Use of appropriate trigonometry'),
    ('q18b-l1', 'MS p12 18(b)', 'Use of s = ux t to find time taken to travel 100 m horizontally'),
    ('q18b-l2', 'MS p12 18(b)', 'time taken to travel 100 m = 100 m ÷ 31.7 m s−1 = 3.15 s'),
    ('q18b-l3', 'MS p12 18(b)', 'Use of s = uy t + ½ a t2 with a = − g to find distance fallen in time t'),
    ('q18b-l4', 'MS p12 18(b)', 'vertical displacent = 14.8 × 3.15 − 0.5 × 9.81 × 3.152 = − 2.12 m'),
    ('q18b-l5', 'MS p12 18(b)', 'Distance fallen = 2.1 m'),
    ('q18b-l6', 'MS p12 18(b)', '2.1 m < 3.0 m so rider lands on other side of river'),
    ('q18b-light', 'MS p12 18(b)', 'Time = 3.21 s'),
    ('q18b-light2', 'MS p12 18(b)', '3.15 s < 3.21 s so rider lands on other side'),
    ('q18c-l1', 'MS p13 18(c)', 'Air resistance act to oppose the motion of the motorcyclist'),
    ('q18c-l2', 'MS p13 18(c)', 'So it decreases the time for which the motorcyclist is in the air'),
    ('q18c-l3', 'MS p13 18(c)', 'There is deceleration in the horizontal direction'),
    ('q18c-l3b', 'MS p13 18(c)', 'Speed in horizontal direction is reduced'),
    ('q18c-l4', 'MS p13 18(c)', 'Horizontal distance travelled is reduced (dependent on MP1 or MP2)'),
]

# ---------- save ----------
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('crossed MCQ letters', _crossed)
