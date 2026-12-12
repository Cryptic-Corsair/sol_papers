"""Extract exact bezier points of paths P/Q on p12 and all p9 graph-area drawings."""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-june-qp.pdf')

print('=== p12 path bezier details ===')
for d in qp[11].get_drawings():
    r = d['rect']
    if d['type'] == 's' and len(d['items']) == 2 and r.width > 150:
        for it in d['items']:
            print('   ', it[0], [f'({p.x:.1f},{p.y:.1f})' if hasattr(p, 'x') else p for p in it[1:]],
                  'dashes' if d.get('dashes') else 'solid')

print()
print('=== p9 drawings in graph area ===')
for d in qp[8].get_drawings():
    r = d['rect']
    if 170 < r.y0 < 380 and 180 < r.x0 < 460:
        print(f"   type={d['type']} rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) items={len(d['items'])} "
              f"width={d.get('width')} dashes={d.get('dashes')}")
        if len(d['items']) <= 3 and d['type'] == 's':
            for it in d['items']:
                args = [f'({p.x:.1f},{p.y:.1f})' if hasattr(p, 'x') else p for p in it[1:]]
                print('       ', it[0], args)
