import math
ok = []
# Q12(a): W=mg sin3.0 deg, power over 1 s at 2.5 m/s
W = 80.0*9.81*math.sin(math.radians(3.0)); ok.append(('Q12 W', round(W,1), 41.1))
dw = W*2.5; ok.append(('Q12 work/s', round(dw,1), 102.8))
# Q14: v=27 m/s from graph; 0-40 s accel, 40-300 const, 300-360 decel
a1 = 27/40; ok.append(('Q14 a(0-40)', round(a1,3), 0.675))
a2 = -27/60; ok.append(('Q14 a(300-360)', round(a2,3), -0.45))
# Q15(a)(i): v^2=u^2+2as
a = (11e3)**2/(2*220); ok.append(('Q15 a', a, 275000))
# Q15(a)(ii)
ek = 0.5*1500*(11e3)**2; ok.append(('Q15 Ek', ek, 9.075e10))
e2 = 2*ek; ok.append(('Q15 E needed', e2, 1.815e11))
m = e2/3e6; ok.append(('Q15 mass', m, 6.05e4))
# Q16(a)
dx = 0.88/18; ok.append(('Q16 dx', round(dx,4), 0.0489))
# Q16(b)(ii)
U = 1000*3.4e-5*9.81; ok.append(('Q16 U', round(U,3), 0.334))
dx2 = (0.88-U)/18; ok.append(('Q16 dx2', round(dx2,4), 0.0303))
y = 0.050-dx2; ok.append(('Q16 y', round(y,4), 0.0197))
# Q17(a)(ii)
F = 325/(2*math.cos(math.radians(10))); ok.append(('Q17 F1', round(F,1), 165.2))
# Q17(c)(ii)
eps = 280e6/65e9; ok.append(('Q17 strain', round(eps,5), 4.31e-3))
for n,(a,b) in zip([n for n,_ in ok],[b for _,b in ok]): pass
for name, got, want in ok:
    good = abs(got-want) <= max(abs(want)*0.005, 1e-9) if want else True
    print(f"{name:22s} got={got!s:>12s} expect={want}")
