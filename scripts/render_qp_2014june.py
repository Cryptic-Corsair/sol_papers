import fitz, os

os.makedirs('/tmp/q14j', exist_ok=True)
doc = fitz.open('/home/z/my-project/work/sources/wph01-2014-june-qp.pdf')
pages = [3, 4, 5, 7, 8, 12, 17, 20, 22, 24, 25]
for p in pages:
    pix = doc[p - 1].get_pixmap(matrix=fitz.Matrix(1.55, 1.55))
    pix.save(f'/tmp/q14j/qp-p{p:02d}.png')
    print(p, pix.width, pix.height)
