"""Deep survey: figures on p8, p16, p18, p22; tail labels; graph axes."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2021-jan-qp.pdf')

# ---- tail labels: find words followed by dot runs ----
print('--- tail labels ---')
for pno in range(len(d)):
    for b in d[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans'])
            if '= ...' in txt:
                print(f"p{pno+1}: '{txt[:70]}' y={round(l['spans'][0]['origin'][1],1)} x0={round(l['bbox'][0],1)}")

# ---- page 8: plank figure ----
print('\n--- p8 drawings (all) ---')
for dr in d[7].get_drawings():
    r = dr['rect']
    if 40 < r.x0 < 560 and r.width > 3 and r.height > 3:
        print(' ', dr['type'], [round(v,1) for v in r], 'stroke', dr.get('color'), 'w', dr.get('width'))

# words on p8 between y 100-420 to see figure text
print('--- p8 figure words y<430 ---')
for wd in d[7].get_text('words'):
    if wd[1] < 430 and wd[0] > 40 and wd[0] < 560:
        print('  ', round(wd[0],1), round(wd[1],1), repr(wd[4]))

# ---- page 22: free-body diagram ----
print('\n--- p22 drawings (all) ---')
for dr in d[21].get_drawings():
    r = dr['rect']
    if 40 < r.x0 < 560 and r.width > 3 and r.height > 3:
        print(' ', dr['type'], [round(v,1) for v in r], 'stroke', dr.get('color'), 'fill', dr.get('fill'), 'w', dr.get('width'))
print('--- p22 words y 80-410 ---')
for wd in d[21].get_text('words'):
    if 80 < wd[1] < 410 and 40 < wd[0] < 560:
        print('  ', round(wd[0],1), round(wd[1],1), repr(wd[4]))

# ---- page 16: stress-strain graph axes ----
print('\n--- p16 drawings ---')
for dr in d[15].get_drawings():
    r = dr['rect']
    if 40 < r.x0 < 560 and r.width > 5 and r.height > 5:
        print(' ', dr['type'], [round(v,1) for v in r], 'stroke', dr.get('color'), 'w', dr.get('width'), 'items', len(dr['items']))
print('--- p16 words y>200 ---')
for wd in d[15].get_text('words'):
    if wd[1] > 200 and 40 < wd[0] < 560:
        print('  ', round(wd[0],1), round(wd[1],1), repr(wd[4]))

# ---- page 18: linear-section graph ----
print('\n--- p18 drawings ---')
for dr in d[17].get_drawings():
    r = dr['rect']
    if 40 < r.x0 < 560 and r.width > 5 and r.height > 5:
        print(' ', dr['type'], [round(v,1) for v in r], 'stroke', dr.get('color'), 'w', dr.get('width'), 'items', len(dr['items']))
print('--- p18 words y 100-280 ---')
for wd in d[17].get_text('words'):
    if 100 < wd[1] < 280 and 40 < wd[0] < 560:
        print('  ', round(wd[0],1), round(wd[1],1), repr(wd[4]))

# ---- page 14: bungee stage diagram words ----
print('\n--- p14 words y>230 ---')
for wd in d[13].get_text('words'):
    if wd[1] > 230 and 40 < wd[0] < 560:
        print('  ', round(wd[0],1), round(wd[1],1), repr(wd[4]))

# ---- page 20: strings diagram ----
print('\n--- p20 words 100-350 ---')
for wd in d[19].get_text('words'):
    if 100 < wd[1] < 350 and 40 < wd[0] < 560:
        print('  ', round(wd[0],1), round(wd[1],1), repr(wd[4]))
