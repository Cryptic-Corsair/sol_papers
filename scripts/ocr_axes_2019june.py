"""Calibrate graph axes via tesseract TSV word positions on 300dpi renders."""
import subprocess
import csv
import io
import fitz

doc = fitz.open('/home/z/my-project/work/june2019/qp.pdf')
DPI = 300
S = DPI / 72.0

def ocr_words(pno, crop=None):
    """return list of (text, x0,y0,x1,y1) in PDF pts for words in region."""
    page = doc[pno]
    if crop:
        clip = fitz.Rect(*crop)
    else:
        clip = page.rect
    pm = page.get_pixmap(matrix=fitz.Matrix(S, S), clip=clip)
    img_path = f'/tmp/ocr_p{pno}.png'
    pm.save(img_path)
    r = subprocess.run(['tesseract', img_path, 'stdout', '--psm', '11', 'tsv'],
                       capture_output=True, text=True, timeout=120)
    words = []
    rd = csv.DictReader(io.StringIO(r.stdout), delimiter='\t')
    for row in rd:
        try:
            conf = float(row['conf'])
        except Exception:
            continue
        if conf < 40 or not row['text'].strip():
            continue
        x0 = int(row['left']) / S + clip.x0
        y0 = int(row['top']) / S + clip.y0
        x1 = (int(row['left']) + int(row['width'])) / S + clip.x0
        y1 = (int(row['top']) + int(row['height'])) / S + clip.y0
        words.append((row['text'].strip(), round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)))
    return words

print('== idx 11 density graph region (words) ==')
for w in ocr_words(11, crop=(60, 700, 480, 800)):
    print('  ', w)

print('== idx 17 pull-back graph region ==')
for w in ocr_words(17, crop=(60, 380, 560, 560)):
    print('  ', w)

print('== idx 9 v-t graph region ==')
for w in ocr_words(9, crop=(60, 150, 560, 400)):
    print('  ', w)
