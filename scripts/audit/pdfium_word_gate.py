"""Word-level PDFium paint gate.

Renders each page with PDFium and checks that every MuPDF word that paints
ink in the MuPDF raster also paints ink in the PDFium raster at the same
bbox. Catches the partial text-loss class (PDFium parses a page but refuses
to paint specific text runs) that an ink-fraction ratio cannot see on pages
that also carry ink annotations.

A word is flagged when mupdf_ink >= 0.04 and pdfium_ink < 0.10 * mupdf_ink,
i.e. PDFium paints essentially NOTHING of a run MuPDF paints.  The earlier
ratio of 0.35 was too tight for renderer anti-aliasing noise and produced
two false-positive classes that both renderers paint perfectly:
  * printed mid-gray diagram shades (gray ~169-201) straddle the 200 ink
    threshold, so a hair of AA shifts the whole shade across it (WPH11 Jan
    2020 trolley-figure 'Y', pdf/mu = 0.34),
  * thin printed formula-sheet symbols ('+', 'x') rasterise ~0.3x thinner
    in PDFium than in MuPDF (pdf/mu = 0.24-0.31).
A run PDFium actually refuses to paint comes in at pdf/mu near zero, far
below 0.10, so every real failure is still caught.

Usage: python3 scripts/pdfium_word_gate.py DIR [DIR ...]
"""

import sys
import os
import glob

import fitz
import numpy as np
import pypdfium2 as pdfium

S = 2.0  # render scale


def crop_ink(img_arr, bbox, scale):
    h, w = img_arr.shape
    x0, y0, x1, y1 = bbox
    a, b = int(y0 * scale), int(y1 * scale)
    c, d = int(x0 * scale), int(x1 * scale)
    a, b = max(0, min(a, h)), max(0, min(b, h))
    c, d = max(0, min(c, w)), max(0, min(d, w))
    if b <= a or d <= c:
        return 0.0
    r = img_arr[a:b, c:d]
    if r.size == 0:
        return 0.0
    return float((r < 200).mean())


def check(path):
    mdoc = fitz.open(path)
    pdoc = pdfium.PdfDocument(path)
    bad = []
    for pno in range(mdoc.page_count):
        words = mdoc[pno].get_text('words')
        if not words:
            continue
        m_pix = mdoc[pno].get_pixmap(matrix=fitz.Matrix(S, S), colorspace=fitz.csGRAY, alpha=False)
        m_img = np.frombuffer(m_pix.samples, dtype=np.uint8).reshape(m_pix.height, m_pix.width)
        p_img = np.asarray(pdoc[pno].render(scale=S).to_pil().convert('L'))
        for w in words:
            bbox = fitz.Rect(w[:4])
            if bbox.width < 3 or bbox.height < 4:
                continue
            mi = crop_ink(m_img, w[:4], S)
            if mi < 0.04:
                continue
            pi = crop_ink(p_img, w[:4], S)
            if pi < 0.10 * mi:
                bad.append((pno + 1, w[4], round(mi, 3), round(pi, 3)))
    mdoc.close()
    pdoc.close()
    return bad


def main():
    roots = sys.argv[1:] or ['/home/z/my-project/public/papers']
    files = []
    for r in roots:
        if os.path.isdir(r):
            files += sorted(glob.glob(os.path.join(r, '*.pdf')))
        else:
            files.append(r)
    failures = 0
    for f in files:
        bad = check(f)
        if bad:
            failures += 1
            sample = ', '.join(f'p{p} {t!r}(mu={m},pdf={q})' for p, t, m, q in bad[:5])
            more = f' +{len(bad) - 5} more' if len(bad) > 5 else ''
            print(f'BROKEN  {os.path.basename(f)}: {len(bad)} unpainted words -> {sample}{more}')
        else:
            print(f'ok      {os.path.basename(f)}')
    print()
    print('files failing:', failures)


if __name__ == '__main__':
    main()
