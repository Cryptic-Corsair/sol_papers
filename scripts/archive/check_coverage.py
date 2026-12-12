"""List every ink span (WenKai fonts) per page of the solved PDF, grouped by page."""
import fitz, collections

doc = fitz.open('/home/z/my-project/download/wph11-2020-jan-solved.pdf')
print('pages:', len(doc))
for pno in range(len(doc)):
    spans = []
    d = doc[pno].get_text('dict')
    for b in d['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'WenKai' in s['font'] or 'wk' in s['font'].lower():
                    spans.append((round(s['bbox'][1]), s['text']))
    if spans:
        spans.sort()
        print(f'--- page {pno+1} ({len(spans)} spans) ---')
        for y, txt in spans[:60]:
            print(f'   y={y}: {txt}')
        if len(spans) > 60:
            print(f'   ... {len(spans)-60} more')
