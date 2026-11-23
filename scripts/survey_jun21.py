"""Survey June 2021 QP: dotted rows, tail rows, text extents, diagram regions."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2021-june-qp.pdf')

def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 60 else rows).append((s['bbox'][0], s['origin'][1]))
    return sorted(rows, key=lambda r: r[1]), sorted(tails, key=lambda r: r[1])

print('--- dotted rows / tails (pages 9-24, idx 8-23) ---')
for p in range(8, 24):
    r, t = rows_of(p)
    if r or t:
        print(f'p{p+1} rows: {[round(y,1) for _, y in r]}')
        print(f'      tails: {[(round(x,1), round(y,1)) for x, y in t]}')

print('--- MCQ pages: max text x1 in option region ---')
for p in range(1, 8):
    mx = 0
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['origin'][1] > 80 and s['bbox'][0] > 50:
                    mx = max(mx, s['bbox'][2])
    print(f'p{p+1} max x1 = {round(mx,1)}')

print('--- (Total for Question) line positions ---')
for p in range(1, 24):
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip().startswith('(Total for Question'):
                    print(f'p{p+1} y={round(s["origin"][1],1)} x={round(s["bbox"][0],1)}: {s["text"].strip()[:44]}')
