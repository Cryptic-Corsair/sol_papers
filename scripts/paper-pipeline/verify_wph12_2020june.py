#!/usr/bin/env python3
"""Every number used in the WPH12 June 2020 solved paper, recomputed with code.

Sources: WPH12_01_que_20201013.pdf (QP, cover Friday 15 May 2020) and
WPH12_01_msc_20210113.pdf (official MS, autumn 2020 branding) - the MS for the
paper the archive labels "June 2020" (same convention as WPH11 June 2020).
g = 9.81 is NOT used anywhere in this paper's credited answers.
"""
import math

ok = []

# ---- Q2  path difference 3λ/8 -> phase difference --------------------------
pd = 3 / 8 * 360
assert abs(pd - 135) < 1e-9
ok.append(('Q2', pd))

# ---- Q11(a)  Snell at water->glass ----------------------------------------
r = math.degrees(math.asin(1.33 * math.sin(math.radians(43.0)) / 1.52))
assert abs(r - 36.6) < 0.1, r
ok.append(('Q11a', round(r, 1)))            # MS: 36.6°, quoted answer 37°

# ---- Q11(b)  critical angle at glass-water boundary -----------------------
C = math.degrees(math.asin(1.33 / 1.52))
assert abs(C - 61.0) < 0.1, C
ratio = 1.52 / 1.33
assert abs(ratio - 1.14) < 0.005
assert abs(math.degrees(math.asin(1 / ratio)) - C) < 0.01
ok.append(('Q11b', round(C, 1), round(ratio, 2)))

# ---- Q12(a)  potential divider --------------------------------------------
V = 55 / (12 + 55) * 1.5
assert abs(V - 1.23) < 0.005, V
ok.append(('Q12a', round(V, 2)))            # MS example 1.23 V, answer 1.2 V

# ---- Q13(a)  wavelength of the engine noise -------------------------------
lam = 340 / 850
assert abs(lam - 0.40) < 1e-9
ok.append(('Q13a', lam))                    # MS: 0.40 m; graph wave λ = 0.40 m

# ---- Q14(b)  photon energy vs work functions ------------------------------
E = 6.63e-34 * 6.32e15
assert abs(E - 4.19e-18) < 0.005e-18, E
phi = E - 3.60e-18
assert abs(phi - 5.90e-19) < 0.005e-19, phi
magnesium = 5.89e-19
assert abs(phi - magnesium) < 0.02e-19
ok.append(('Q14b', E, phi))

# ---- Q14(c)(i)  wave-model absorption time --------------------------------
P = 38.0e-3 * 8.10e-20
assert abs(P - 3.08e-21) < 0.005e-21, P
t = 3.62e-19 / P
assert abs(t - 118) < 1, t
ok.append(('Q14ci', P, round(t, 0)))

# ---- Q15(a)  Bohr ionisation energy ---------------------------------------
e, m, k, h = 1.60e-19, 9.11e-31, 8.85e-12, 6.63e-34
num = e**4 * m
den = 8 * k**2 * h**2
E15 = num / den
assert abs(E15 - 2.17e-18) < 0.005e-18, E15
eV = E15 / 1.60e-19
assert abs(eV - 13.56) < 0.05, eV
ok.append(('Q15a', E15, round(eV, 2)))

# ---- Q15(b)  Bohr radius and neutron de Broglie wavelength ----------------
r0 = h**2 * k / (math.pi * m * e**2)
assert abs(r0 - 5.31e-11) < 0.02e-11, r0
p = 1.67e-27 * 1.4e7
assert abs(p - 2.34e-20) < 0.005e-20
lam_n = 6.63e-34 / p
assert abs(lam_n - 2.84e-14) < 0.02e-14, lam_n
ok.append(('Q15b', r0, p, lam_n))

# ---- Q17(d)  mass per unit length -----------------------------------------
v = 659 * 2 * 0.328
mu = 80.0 / v**2
assert abs(mu - 4.3e-4) < 0.05e-4, mu
ok.append(('Q17d', round(v, 1), mu))        # MS example 4.3e-4 kg m^-1

# ---- Q18(a)  circuit powers -----------------------------------------------
Rbc = 2.0 + 2.0
Rp = 1 / (1 / 2.0 + 1 / Rbc)
assert abs(Rp - 1.33) < 0.005, Rp
Rtot = 2.0 + Rp
I = 10.0 / Rtot
assert abs(I - 3.0) < 0.01, I
PA = I**2 * 2.0
assert abs(PA - 18) < 0.1
Vpar = 10.0 - I * 2.0
assert abs(Vpar - 4.0) < 0.01
ID = Vpar / 2.0
assert abs(ID - 2.0) < 0.01
PD = ID**2 * 2.0
assert abs(PD - 8) < 0.1
IBC = I - ID
PB = IBC**2 * 2.0
assert abs(PB - 2) < 0.1
ok.append(('Q18a', round(Rp, 2), I, PA, PD, PB))

print('ALL CHECKS PASSED')
for row in ok:
    print('  ', row)
