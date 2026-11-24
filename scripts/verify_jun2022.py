"""Coverage audit for the June 2022 solved paper: every MS point must appear."""
import fitz

OUT = '/home/z/my-project/download/wph11-2022-june-solved.pdf'
doc = fitz.open(OUT)
print('pages:', doc.page_count)

EXPECT = {
    1: ['so 150 \u00d7 1000 \u00f7 750.', 'upthrust is constant'],
    2: ['work is a scalar;', 'gradient of the linear'],
    3: ['g = 2d \u00f7 t\u00b2 is too big:', 'only B increases.'],
    4: ['P in series: F in each', 'negative displacement.'],
    5: ['W = F s with s along', 'N cm\u207b\u00b9.'],
    7: ['Both forces act on the same object', 'same force.'],
    8: ['F: magnetic force from the disc', 'R: normal reaction from table', 'R = W + F'],
    9: ['elastic limit is the maximum stress', '\u03b5 = 0.126 \u00f7 6.00 = 0.021',
        '\u03c3 = 13.4 \u00d7 10', '\u03c3 = 1.40 \u00d7 10'],
    11: ['reaction force'],
    12: ['Taking moments about the pivot P', 'W = 1.35 \u00f7 0.025 = 54.0 N',
         '5.50 kg \u00f7 2.6 kg = 2.1 coats', 'maximum is two coats.'],
    13: ['Kinetic energy of the car before braking', 'efficiency = 73.9 \u00d7 10'],
    14: ['drag forces on the car increase', 'efficiency falling',
         'useful electrical energy.'],
    16: ['upthrust on a submerged bulb equals', 'bulb sinks.',
         'weight of liquid displaced decreases'],
    17: ['scale: 1 cm : 10 N', 'accepted answer 55 \u00b1 2 N', '55 N', '70 N', '24 N', '43\u00b0'],
    18: ['using a protractor', 'T cos \u03b8 = W', 'T = m g \u00f7 cos \u03b8'],
    19: ['momentum is conserved.', '151.3 kg', 'friction and air resistance',
         '\u03a3F = 176 N', 'e.c.f. with m = 150 kg'],
    20: ['Newton\u2019s third law', 'it decelerates during the collision.'],
    21: ['resolving the initial velocity', '34.1', 'misprint',
         'cos 41\u00b0 = 39.2', '260 m > 255 m'],
    22: ['4.905 t', 'Quadratic formula', '6.6 s'],
    23: ['viscosity of a liquid decreases', 'Volume:  V =', '4.76 \u00d7 10'],
    24: ['Stokes\u2019 drag', '2.54 \u00d7 10', 'laminar'],
    25: ['far less viscous', 'proportional to', 'laminar flow, as Stokes\u2019 law requires.'],
}

fail = 0
for pno, keys in sorted(EXPECT.items()):
    txt = doc[pno].get_text()
    for k in keys:
        if k not in txt:
            print(f'MISSING on page idx {pno}: {k!r}')
            fail += 1
print('coverage:', 'ALL PRESENT' if fail == 0 else f'{fail} missing')

# MCQ crosses: look for the 4 short ink lines of each cross near the box tops
BOX = [(1, [218.5, 266.5, 314.5, 362.5], 2), (1, [662.5, 686.5, 710.5, 734.5], 1),
       (2, [86.5, 110.5, 134.5, 158.5], 3), (2, [458.5, 482.5, 506.5, 530.5], 2),
       (3, [170.5, 194.5, 218.5, 242.5], 1), (3, [650.5, 674.5, 698.5, 722.5], 1),
       (4, [326.5, 350.5, 374.5, 398.5], 3), (4, [674.5, 698.5, 722.5, 746.5], 3),
       (5, [278.5, 314.5, 350.5, 386.5], 3), (5, [518.5, 566.5, 614.5, 662.5], 1)]
ok = 0
for pno, ys, idx in BOX:
    y = ys[idx]
    found = False
    for d in doc[pno].get_drawings():
        for it in d['items']:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) < 10 and abs(p1.y - p2.y) < 10:
                    if abs((p1.y + p2.y) / 2 - (y + 3.4)) < 3 and 58 < p1.x < 72:
                        found = True
    if found: ok += 1
    else: print(f'NO CROSS at page idx {pno} y={y}')
print(f'crosses: {ok}/10')

# ink bounds: no text beyond x=551 or below y=830 on content pages
bad = []
for pno in range(28):
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['bbox'][2] > 556 or s['bbox'][3] > 832:
                    bad.append((pno, round(s['bbox'][2], 1), round(s['bbox'][3], 1), s['text'][:30]))
print('out-of-bounds ink spans:', bad if bad else 'none')
