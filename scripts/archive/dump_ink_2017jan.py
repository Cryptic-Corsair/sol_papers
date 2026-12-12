"""Dump the ink layer (LXGW WenKai spans) of the Jan 2017 solved paper,
grouped into visual lines per page, for independent MS cross-check."""
import fitz

doc = fitz.open('/home/z/my-project/public/papers/wph02-2017-jan-solved.pdf')
for pno, page in enumerate(doc):
    lines = {}
    for blk in page.get_text('dict')['blocks']:
        if blk['type'] != 0:
            continue
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                f = sp['font']
                if f in ('wkM', 'wkR') or 'LXGW' in f or 'wk' in f:
                    key = (round(sp['origin'][1] / 4), round(sp['bbox'][0] / 60))
                    lines.setdefault(round(sp['origin'][1] / 4), []).append(
                        (sp['bbox'][0], sp['text']))
    if not lines:
        continue
    print(f'--- PAGE {pno + 1} ---')
    for key in sorted(lines):
        segs = sorted(lines[key])
        text = ''.join(t for _, t in segs)
        if text.strip():
            print(f'  y~{key * 4}: {text}')
doc.close()
