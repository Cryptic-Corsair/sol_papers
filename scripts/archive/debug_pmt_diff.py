"""Debug the PMT logo corner diff: render before/after emptying the forms."""
import fitz
import numpy as np
from PIL import Image

src = 'work/june2019/qp.pdf'
doc = fitz.open(src)
forms = []
for x in range(1, doc.xref_length()):
    try:
        s = doc.xref_stream(x)
    except Exception:
        continue
    if s and b'(PMT)Tj' in s:
        forms.append(x)
print('forms:', forms)

CLIP = fitz.Rect(535, 0, 595, 40)
M = fitz.Matrix(4, 4)

def grab(page):
    pix = page.get_pixmap(matrix=M, clip=CLIP, alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return arr.copy()

before = grab(doc[0])
for x in forms:
    doc.update_stream(x, b'')
after = grab(doc[0])
doc.close()

print('shapes', before.shape, after.shape)
diff = (before != after).any(axis=2)
ys, xs = np.where(diff)
if ys.size:
    print('changed bbox px: x %d-%d y %d-%d (strip w=%d h=%d)' %
          (xs.min(), xs.max(), ys.min(), ys.max(), before.shape[1], before.shape[0]))
    print('changed bbox pt: x %.1f-%.1f y %.1f-%.1f' %
          (535 + xs.min() / 4, 535 + xs.max() / 4, ys.min() / 4, ys.max() / 4))
    print('changed px count:', ys.size)

H, W = before.shape[:2]
sheet = Image.new('RGB', (W, H * 2 + 8), 'white')
sheet.paste(Image.frombytes('RGB', (W, H), before.tobytes()), (0, 0))
sheet.paste(Image.frombytes('RGB', (W, H), after.tobytes()), (0, H + 8))
sheet.save('/tmp/render/pmt-debug.png')
print('saved /tmp/render/pmt-debug.png')
