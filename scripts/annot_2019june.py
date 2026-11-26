"""Build annotated page images with dot-row indices for visual mapping."""
import fitz
from PIL import Image, ImageDraw, ImageFont
import json

doc = fitz.open('/home/z/my-project/work/june2019/qp.pdf')
SURVEY = json.load(open('/home/z/my-project/work/june2019/survey.json'))
OUT = '/home/z/my-project/work/june2019/annot'
import os
os.makedirs(OUT, exist_ok=True)

DPI = 150
S = DPI / 72

def render(pno):
    pm = doc[pno].get_pixmap(matrix=fitz.Matrix(S, S))
    img = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    return img

def annotate(pno):
    img = render(pno)
    d = ImageDraw.Draw(img)
    try:
        fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    except Exception:
        fnt = None
    for i, (y, x0, x1, n) in enumerate(SURVEY[str(pno)]['dots']):
        Y = y * S
        d.line([(x0 * S - 8, Y), (x0 * S + 26, Y)], fill=(255, 0, 0), width=3)
        d.text((x0 * S + 30, Y - 13), f'r{i}', fill=(255, 0, 0), font=fnt)
    for y, w in SURVEY[str(pno)]['rules']:
        Y = y * S
        d.line([(60, Y), (540 * S, Y)], fill=(0, 120, 255), width=2)
    return img

def stack(pnos, name, width=880):
    imgs = [annotate(p) for p in pnos]
    scale = width / imgs[0].width
    imgs = [im.resize((width, int(im.height * scale))) for im in imgs]
    H = sum(im.height for im in imgs) + 10 * (len(imgs) - 1)
    out = Image.new('RGB', (width, H), (230, 230, 230))
    y = 0
    for im in imgs:
        out.paste(im, (0, y))
        y += im.height + 10
    out.save(f'{OUT}/{name}.jpg', quality=80)
    print(name, out.size)

stack([7, 8], 'p08_p09')
stack([10, 11], 'p11_p12')
stack([12, 13], 'p13_p14')
stack([14, 15], 'p15_p16')
stack([18, 19], 'p19_p20')
stack([20], 'p21')
for pno, nm in [(9, 'p10'), (16, 'p17'), (17, 'p18')]:
    im = annotate(pno)
    im.save(f'{OUT}/{nm}.jpg', quality=85)
    print(nm, im.size)

# MCQ montage 2x3 (pages 2-7) at readable width
imgs = [render(p) for p in range(1, 7)]
w = 760
imgs = [im.resize((w, int(im.height * w / im.width))) for im in imgs]
cols, rows = 2, 3
W = cols * w + 30
H = rows * imgs[0].height + 40
out = Image.new('RGB', (W, H), (220, 220, 220))
for i, im in enumerate(imgs):
    out.paste(im, ((i % 2) * (w + 10) + 10, (i // 2) * (im.height + 10) + 10))
out.save(f'{OUT}/mcq_all.jpg', quality=80)
print('mcq_all', out.size)
