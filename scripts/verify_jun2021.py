"""Verify: dump all ink (blue) text spans per page from the solved PDF."""
import fitz

doc = fitz.open('/home/z/my-project/download/wph11-2021-june-solved.pdf')
for pno in range(len(doc)):
    items = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                c = s['color']
                r = (c >> 16) & 255, (c >> 8) & 255, c & 255
                # our ink blues: 20,41,133 (ink) / 112,130,189 (light); QP prints are dark gray/black
                if abs(r[0] - 20) < 30 and abs(r[2] - 133) < 40:
                    items.append((round(s['origin'][1], 1), round(s['bbox'][0]), s['text']))
    if items:
        items.sort()
        print(f'=== page {pno+1} ===')
        # merge same-row fragments (sup/sub runs)
        rows, cur, cur_y = [], [], None
        for y, x, t in items:
            if cur_y is None or abs(y - cur_y) < 6:
                cur.append((x, t)); cur_y = y if cur_y is None else cur_y
            else:
                rows.append(cur); cur = [(x, t)]; cur_y = y
        rows.append(cur)
        for row in rows:
            row.sort()
            print('   ', ''.join(t for _, t in row))
