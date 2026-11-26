"""
PDF-space measurement of ink-to-dotted-row geometry.
For every blue WenKai span and every dotted-row span ('.' dominant) we report
  * the anchor delta   dot_origin_y - ink_origin_y   (what the generator set)
  * the dot span font, size, color, bbox top relative to its origin
Across papers this reveals whether the visual gap really differs.
"""
import fitz

PAPERS = [
    '/home/z/my-project/download/6ph01-2016-june-solved.pdf',   # screenshot reference
    '/home/z/my-project/download/wph11-2023-june-solved.pdf',
    '/home/z/my-project/download/wph11-2023-oct-solved.pdf',
    '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf',    # raw QP for the new paper
]

def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

for pdf in PAPERS:
    doc = fitz.open(pdf)
    print('=' * 76)
    print(pdf.split('/')[-1])
    deltas = []
    dot_fonts = {}
    for pno in range(len(doc)):
        d = doc[pno].get_text('dict')
        spans = []
        for blk in d['blocks']:
            for ln in blk.get('lines', []):
                for sp in ln['spans']:
                    spans.append(sp)
        dots = [sp for sp in spans if is_dots(sp['text'])]
        for sp in dots:
            key = (sp['font'], round(sp['size'], 1), sp['color'])
            dot_fonts.setdefault(key, 0)
            dot_fonts[key] += 1
        for sp in spans:
            c = sp['color']
            r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
            if not (b - r > 40 and b - g > 25):      # blue ink only
                continue
            oy = sp['origin'][1]
            best = None
            for dsp in dots:
                doy = dsp['origin'][1]
                if doy > oy - 1 and doy - oy < 15:
                    if best is None or doy < best:
                        best = doy
            if best is not None:
                deltas.append(round(best - oy, 2))
    print('  ink spans with a dotted row below within 15 pt:', len(deltas))
    if deltas:
        ds = sorted(deltas)
        print('  anchor delta (dot origin - ink origin) pt: min %.2f  median %.2f  max %.2f'
              % (ds[0], ds[len(ds)//2], ds[-1]))
        hist = {}
        for v in deltas:
            hist[v] = hist.get(v, 0) + 1
        print('  delta histogram:', dict(sorted(hist.items())))
    print('  dotted span fonts:', dot_fonts)
    # sample one dot span geometry on a middle page
    for pno in [min(10, len(doc)-1)]:
        d = doc[pno].get_text('dict')
        for blk in d['blocks']:
            for ln in blk.get('lines', []):
                for sp in ln['spans']:
                    if is_dots(sp['text']):
                        print('  sample dot span p%d: font=%s size=%.1f color=%s origin=(%.1f,%.1f) bbox=%s'
                              % (pno+1, sp['font'], sp['size'], sp['color'],
                                 sp['origin'][0], sp['origin'][1],
                                 [round(v,1) for v in sp['bbox']]))
                        break
                else:
                    continue
                break
            else:
                continue
            break
