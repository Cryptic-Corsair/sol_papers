"""Render crops of Oct 2022 QP figure areas for visual inspection."""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-oct-qp.pdf'
doc = fitz.open(SRC)

crops = [
    (9,  fitz.Rect(60, 420, 480, 780), 'oct22_p10_graph'),      # Q12 graph
    (21, fitz.Rect(60, 90, 500, 510), 'oct22_p22_freebody'),    # Q18 free-body
    (23, fitz.Rect(60, 80, 500, 350), 'oct22_p24_slope'),       # Q19 slope
    (15, fitz.Rect(60, 140, 500, 350), 'oct22_p16_wall'),       # Q15 wall
]
for pno, clip, name in crops:
    pix = doc[pno].get_pixmap(matrix=fitz.Matrix(1.8, 1.8), clip=clip)
    pix.save(f'/tmp/render/{name}.png')
    print(name, pix.width, pix.height)
