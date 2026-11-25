"""Deep scan of p12 (Q15 paths/dots) and p9 graph image (curve extraction)."""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-june-qp.pdf')

print('=== p12 all drawings ===')
for d in qp[11].get_drawings():
    r = d['rect']
    print(f"   type={d['type']} rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) items={len(d['items'])} fill={d.get('fill')}")

print('=== p12 images ===')
for img in qp[11].get_image_info():
    bb = img['bbox']
    print(f"   image bbox=({bb[0]:.1f},{bb[1]:.1f},{bb[2]:.1f},{bb[3]:.1f}) size={img['width']}x{img['height']}")

print('=== p9 images ===')
for img in qp[8].get_image_info():
    bb = img['bbox']
    print(f"   image bbox=({bb[0]:.1f},{bb[1]:.1f},{bb[2]:.1f},{bb[3]:.1f}) size={img['width']}x{img['height']}")

print('=== p12 text spans (path labels, X, ball position) ===')
for b in qp[11].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            x0, y0, x1, y1 = s['bbox']
            if 100 < y0 < 480 and s['text'].strip():
                print(f"   ({x0:.1f},{y0:.1f}) {s['text']!r}")
