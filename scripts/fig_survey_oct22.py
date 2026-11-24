"""Survey figures on Oct 2022 QP pages for diagram-ink placement."""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-oct-qp.pdf'
doc = fitz.open(SRC)

# pages of interest: idx 9 (Q12 graph), 11/12 (Q13), 13 (Q14 balloon),
# 15 (Q15 wall), 17 (Q16 skaters), 21 (Q18 free-body), 23 (Q19 slope)
for pno in [9, 11, 12, 13, 15, 17, 21, 23]:
    page = doc[pno]
    print(f'===== idx {pno} (paper p{pno+1}) =====')
    # images
    for img in page.get_images(full=True):
        xref = img[0]
        try:
            rects = page.get_image_rects(xref)
            for r in rects:
                print(f'  image xref {xref}: {r}')
        except Exception as e:
            print('  image err', e)
    # vector drawings (filtered: non-trivial)
    for d in page.get_drawings():
        r = d['rect']
        if r.width > 25 or r.height > 25:
            items = [it[0] for it in d['items']]
            print(f'  draw type={d["type"]} rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) items={items[:6]}{"..." if len(items)>6 else ""}')
    # text spans (labels) - short ones likely figure labels
    spans = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t and len(t) <= 14:
                    spans.append((round(s['origin'][1],1), round(s['origin'][0],1), t))
    spans.sort()
    print('  labels:', ' | '.join(f'{y}:{x}:{t!r}' for y,x,t in spans[:60]))
    print()
