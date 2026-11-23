"""Q19 page (QP 1-idx 23 = 0-idx 22): dotted rows and printed text, with y positions."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')
p = doc[22]
rows = []
for b in p.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                rows.append((round(s['origin'][1], 1), round(s['bbox'][0], 1)))
print('dotted rows (y, x):', sorted(rows))

print('\nprinted text (y, text):')
for b in p.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        txt = ''.join(s['text'] for s in l['spans']).strip()
        if txt and '....' not in txt:
            print(f"  y={round(l['spans'][0]['origin'][1],1):>7}  {txt[:90]}")
