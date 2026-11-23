"""Survey QP geometry: dot answer-lines, option boxes, axes, answer tails."""
import fitz, collections, json

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')
survey = {}

for pno in range(len(d)):
    page = d[pno]
    info = {'dots': [], 'boxes': [], 'axes': [], 'tails': []}
    # dot runs = text spans that are mostly dots
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / max(len(t), 1) > 0.8:
                    info['dots'].append([round(s['bbox'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1)])
    # small square boxes + long solid lines
    for dr in page.get_drawings():
        r = dr['rect']
        if dr['type'] == 's' and 7 < r.width < 14 and 7 < r.height < 14 and abs(r.width - r.height) < 3:
            info['boxes'].append([round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)])
        if dr['type'] == 's' and dr.get('width', 0) and dr['width'] >= 0.9:
            if r.height < 2.5 and r.width > 90:
                info['axes'].append(['H', round(r.y0, 1), round(r.x0, 1), round(r.x1, 1)])
            if r.width < 2.5 and r.height > 90:
                info['axes'].append(['V', round(r.x0, 1), round(r.y0, 1), round(r.y1, 1)])
    # answer tails: printed label followed by dots on same line
    txt = page.get_text('words')
    for i, w in enumerate(txt):
        if w[4] in ('=',) :
            x0, y0 = w[0], w[1]
            # collect following dot words on same row
            xs = [x for x in txt if abs(x[1] - y0) < 2 and x[0] > x0 and set(x[4]) <= {'.'} and len(x[4]) >= 3]
            if xs:
                info['tails'].append([w[3], y0, max(x[2] for x in xs)])
    if any(info.values()):
        survey[pno + 1] = info

for pno, info in sorted(survey.items()):
    print(f"--- page {pno} ---")
    print('  dot-lines:', info['dots'][:14])
    if info['boxes']: print('  boxes:', info['boxes'][:26])
    if info['axes']: print('  axes:', info['axes'][:10])
    if info['tails']: print('  tails:', info['tails'][:8])
