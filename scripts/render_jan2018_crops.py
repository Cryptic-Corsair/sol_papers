"""Render the key crops of the WPH02 Jan 2018 QP for visual reading of the
custom-encoded numbers (garbled in text extraction)."""
import fitz

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2018-jan.pdf'
OUT = '/home/z/my-project/work/jan2018'
import os
os.makedirs(OUT, exist_ok=True)

CROPS = [
    ('q7-diode', 4, (40, 220, 560, 640)),
    ('q11-circuit', 8, (30, 95, 570, 470)),
    ('q12-numbers', 9, (30, 50, 570, 160)),
    ('q13-graph', 11, (30, 50, 570, 420)),
    ('q14-graph', 14, (30, 80, 570, 360)),
    ('q15-numbers', 16, (30, 50, 570, 330)),
    ('q16-graph', 17, (30, 55, 570, 310)),
    ('q17-graph', 19, (30, 85, 570, 420)),
]

doc = fitz.open(SRC)
mat = fitz.Matrix(2.1, 2.1)
for name, pno, rect in CROPS:
    pix = doc[pno].get_pixmap(matrix=mat, clip=fitz.Rect(*rect))
    path = f'{OUT}/{name}.png'
    pix.save(path)
    print(path, pix.width, 'x', pix.height)
doc.close()
