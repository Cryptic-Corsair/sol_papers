"""PDFium health sweep v2: ratio-based.

For every page compare the ink fraction (pixels darker than 200) rendered by
PyMuPDF against the ink fraction rendered by PDFium. Text that PDFium refuses
to paint shows up as pdfium_ink / mupdf_ink far below 1. A ratio < 0.55 is
flagged: layout differences between engines are normally a few percent.

Usage:
    python3 scripts/pdfium_health_sweep.py [root]
"""

import sys
import os
import glob

import fitz
import numpy as np
import pypdfium2 as pdfium

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/z/my-project/public/papers'

files = sorted(glob.glob(os.path.join(ROOT, '*.pdf')))


def ink(pixbytes, w, h):
    arr = np.frombuffer(pixbytes, dtype=np.uint8)
    return float((arr < 200).mean())


for path in files:
    name = os.path.basename(path)
    try:
        mdoc = fitz.open(path)
        pdoc = pdfium.PdfDocument(path)
    except Exception as e:
        print(f'{name}: OPEN FAILED {e}')
        continue
    flags = []
    for pno in range(mdoc.page_count):
        m = mdoc[pno]
        pix = m.get_pixmap(matrix=fitz.Matrix(0.8, 0.8), colorspace=fitz.csGRAY, alpha=False)
        m_ink = ink(pix.samples, pix.width, pix.height)
        img = pdoc[pno].render(scale=0.8).to_pil().convert('L')
        p_ink = float((np.asarray(img) < 200).mean())
        if m_ink < 0.02:
            continue  # near-empty page (blank verso), both engines agree
        ratio = p_ink / m_ink if m_ink else 1.0
        if ratio < 0.55:
            flags.append((pno + 1, round(m_ink, 4), round(p_ink, 4), round(ratio, 2)))
    mdoc.close()
    pdoc.close()
    if flags:
        preview = ', '.join(f'p{p}(mu={m},pdf={pf},r={r})' for p, m, pf, r in flags[:8])
        more = f' +{len(flags) - 8} more' if len(flags) > 8 else ''
        print(f'BROKEN  {name}: {len(flags)} pages -> {preview}{more}')
    else:
        print(f'ok      {name}')
