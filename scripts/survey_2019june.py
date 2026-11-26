"""Survey the June 2019 WPH01 QP geometry - dot rows, rules, option boxes, ink bands."""
import fitz
import numpy as np
import collections
import json

doc = fitz.open('/home/z/my-project/work/june2019/qp.pdf')

def dot_rows(pno):
    """y positions of dotted answer rows - many tiny same-y dot items spanning the width."""
    ys = collections.defaultdict(list)
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width <= 2.0 and r.height <= 2.0:
            ys[round(r.y0, 1)].append(r.x0)
    out = []
    for y, xs in ys.items():
        if len(xs) >= 100:
            xs.sort()
            out.append((y, min(xs), max(xs), len(xs)))
    return sorted(out)

def rules(pno):
    """long horizontal rules (dividers)."""
    out = []
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width > 300 and r.height < 2.5:
            out.append((round(r.y0, 1), round(r.width, 1)))
    return sorted(set(out))

def ink_bands(pno, dpi=150):
    """y bands of printed dark ink (text/figures), excluding the dot rows and margins."""
    page = doc[pno]
    pm = page.get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72), colorspace=fitz.csGRAY)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width).astype(int)
    # answer column only, exclude outer margins and the PMT stamp area (top right)
    x0, x1 = int(40 * dpi / 72), int(555 * dpi / 72)
    sub = a[:, x0:x1]
    darkrow = (sub < 160).sum(axis=1)
    bands = []
    inband = False
    for y, c in enumerate(darkrow):
        if c > 2 and not inband:
            inband, y0 = True, y
        elif c <= 2 and inband:
            inband = False
            if (y - y0) * 72 / dpi >= 3.0:   # at least 3 pt tall
                bands.append((round(y0 * 72 / dpi, 1), round(y * 72 / dpi, 1)))
    if inband:
        bands.append((round(y0 * 72 / dpi, 1), round(pm.height * 72 / dpi, 1)))
    return bands

def option_boxes(pno):
    """small square boxes + their letters from OCR-free geometry (vector rects)."""
    page = doc[pno]
    rects = []
    for d in page.get_drawings():
        r = d['rect']
        if 5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5:
            rects.append(fitz.Rect(r))
    merged = []
    for r in rects:
        dup = False
        for i, u in enumerate(merged):
            if abs(r.x0 - u.x0) < 3 and abs(r.y0 - u.y0) < 3:
                dup = True
                if r.get_area() > u.get_area():
                    merged[i] = fitz.Rect(r)
                break
        if not dup:
            merged.append(fitz.Rect(r))
    return sorted(merged, key=lambda r: (round(r.y0, 1), r.x0))

SURVEY = {}
for pno in range(len(doc)):
    SURVEY[pno] = {
        'dots': dot_rows(pno),
        'rules': rules(pno),
        'boxes': [(round(r.x0, 1), round(r.y0, 1)) for r in option_boxes(pno)],
    }

with open('/home/z/my-project/work/june2019/survey.json', 'w') as f:
    json.dump(SURVEY, f, indent=1)

for pno in range(len(doc)):
    s = SURVEY[pno]
    ds = ', '.join(f'{y:.0f}' for y, x0, x1, n in s['dots'])
    rs = ', '.join(f'{y:.0f}(w{w:.0f})' for y, w in s['rules'])
    print(f'p{pno+1:02d} dots[{len(s["dots"])}]: {ds}')
    if rs:
        print(f'      rules: {rs}')
    if s['boxes']:
        print(f'      boxes: {s["boxes"]}')
