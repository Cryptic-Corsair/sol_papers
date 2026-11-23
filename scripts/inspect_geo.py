"""Inspect option boxes + axes geometry on MCQ and sketch pages."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')

def dump(pno, ymin=0, ymax=900, kinds='sfr'):
    page = d[pno]
    print(f'===== PAGE {pno+1} =====')
    for dr in page.get_drawings():
        r = dr['rect']
        if not (ymin <= r.y0 <= ymax):
            continue
        ops = ''.join(i[0] for i in dr['items'])
        if dr['type'] in kinds and (max(r.width, r.height) < 20 or (dr['type'] == 's' and min(r.width, r.height) < 3 and max(r.width, r.height) > 60)):
            print(f"  {dr['type']} ops={ops:6} rect=({r.x0:.0f},{r.y0:.0f},{r.x1:.0f},{r.y1:.0f}) w={dr.get('width')} fill={dr.get('fill')} col={dr.get('color')}")

dump(1, 80, 700)      # page 2: Q1/Q2 option boxes
dump(7, 600, 841)     # page 8: Q11 sketch axes region
dump(9, 380, 841)     # page 10: Q13(b) axes region
dump(21, 150, 500)    # page 22: Q19(a) blank area
