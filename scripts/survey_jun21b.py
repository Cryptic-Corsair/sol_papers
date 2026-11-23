"""Check MCQ reason space and locate diagram graphics on key pages."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2021-june-qp.pdf')

# MCQ option y-ranges (top box, bottom box) per question
mcq = [(1, 194.5, 266.5), (1, 386.5, 530.5), (2, 110.5, 206.5), (2, 350.5, 482.5),
       (3, 146.5, 290.5), (3, 410.5, 554.5), (4, 494.5, 566.5), (5, 470.5, 542.5),
       (6, 374.5, 446.5), (7, 230.5, 446.5)]
print('--- text spans with x0>405 inside option y-ranges ---')
for pno, y0, y1 in mcq:
    hits = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['bbox'][0] > 405 and y0 - 6 < s['origin'][1] < y1 + 14:
                    hits.append((round(s['bbox'][0], 1), round(s['origin'][1], 1), s['text'][:38]))
    print(f'p{pno+1} y[{y0}-{y1}]:', hits if hits else 'clear')

print('--- drawings bboxes on annotation pages ---')
for pno in (9, 13, 17, 19, 21):
    boxes = []
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width > 15 and r.height > 8:
            boxes.append((round(r.x0), round(r.y0), round(r.x1), round(r.y1)))
    # merge into one overall region list, crude: print all
    print(f'p{pno+1}:', boxes[:14])

print('--- graph axis text on p22 (Q18 graph) ---')
for b in doc[21].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and s['bbox'][1] < 500:
                print(f'  ({round(s["bbox"][0])},{round(s["bbox"][1])})-({round(s["bbox"][2])},{round(s["bbox"][3])}) {t[:30]!r}')
