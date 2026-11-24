"""Render one page of a PDF and crop a region, for visual checks.

Usage: python3 crop_region.py <pdf> <page_1based> <out.jpg> [x0 y0 x1 y1 fractions]
"""
import subprocess
import sys
import tempfile
import os
from PIL import Image

pdf, page, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
fr = [float(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else [0.0, 0.0, 1.0, 1.0]
with tempfile.TemporaryDirectory() as td:
    subprocess.run(['pdftoppm', '-r', '110', '-f', str(page), '-l', str(page),
                    '-jpeg', '-jpegopt', 'quality=85', pdf, os.path.join(td, 'p')], check=True)
    imgs = [f for f in os.listdir(td) if f.endswith('.jpg')]
    im = Image.open(os.path.join(td, imgs[0]))
    w, h = im.size
    im.crop((int(fr[0] * w), int(fr[1] * h), int(fr[2] * w), int(fr[3] * h))).save(out, quality=85)
    print('saved', out, im.size)
