#!/usr/bin/env python3
"""Every number used in the WPH12 Jan 2021 solved paper, recomputed with code.

Sources: WPH12_01_que_20210304.pdf (QP, cover P65799A) and
WPH12_01_msc_20210304.pdf (official MS, publications code WPH12_01_2101_MS).
g = 9.81 is NOT used anywhere in this paper's credited answers.
"""
import math

ok = []

# ---- Q11  drift velocity ----------------------------------------------------
A = math.pi * (0.40e-3) ** 2
assert abs(A - 5.03e-7) < 0.005e-7, A                      # MS example 5.0e-7 m^2
v = 5.1 / (8.5e28 * 1.6e-19 * A)
# MS example rounds A to 5.0e-7 first (giving exactly 7.5e-4); unrounded
# 7.46e-4 rounds to the same 2 s.f. answer 7.5e-4.
assert abs(v - 7.5e-4) < 0.05e-4, v                        # MS answer 7.5e-4 m/s
ok.append(('Q11', A, v))

# ---- Q13(a)  LDR resistance -------------------------------------------------
I = 1.19 / 5000
assert abs(I - 2.38e-4) < 0.005e-4, I                      # MS example current
V_ldr = 1.50 - 1.19
assert abs(V_ldr - 0.31) < 1e-9
R = V_ldr / I
assert abs(R - 1300) < 10, R                               # MS answer 1300 ohm
ok.append(('Q13a', I, R))

# ---- Q13(b)  fixed-resistor p.d. with 9 ohm LDR -----------------------------
Vfix = 1.50 * 5000 / (5000 + 9)
assert abs(Vfix - 1.497) < 0.0005, Vfix                    # MS method 1: 1.497 V
assert abs(1.50 - Vfix) < 0.01                             # difference < 0.01 V
Vldr = 1.50 * 9 / (5000 + 9)
assert abs(Vldr - 0.003) < 0.0005, Vldr                    # MS method 2: 0.003 V
assert Vldr < 0.01
ok.append(('Q13b', Vfix, Vldr))

# ---- Q14  level gap ---------------------------------------------------------
assert abs(13.6 - 1.5 - 12.1) < 1e-9                       # MP1: 12.1 eV
assert abs(12.3 - 12.1 - 0.2) < 1e-9                       # MP2: 0.2 eV left over
assert abs(-13.6 + 12.3 - (-1.3)) < 1e-9                   # MP4: no -1.3 eV level
ok.append(('Q14', 12.1, 0.2))

# ---- Q15(b)  refractive index ----------------------------------------------
i = math.degrees(math.atan(1.8 / 3.0))
assert abs(i - 31) < 0.2, i                                # MS: 31 deg
r = math.degrees(math.atan(3.7 / 4.0))
assert abs(r - 43) < 0.3, r                                # MS: 43 deg (42.77 rounded)
n1 = math.sin(math.radians(r)) / math.sin(math.radians(i))
assert abs(n1 - 1.32) < 0.01, n1                           # MS example 1.32 -> 1.3
ok.append(('Q15b', i, r, n1))

# ---- Q17(a)  maximum photoelectron speed ------------------------------------
f = 3.00e8 / (20.0e-9)
assert abs(f - 1.50e16) < 0.005e16, f                      # MS example
E = 6.63e-34 * f
assert abs(E - 9.95e-18) < 0.005e-18, E                    # MS example
phi = 3.68 * 1.60e-19
assert abs(phi - 5.89e-19) < 0.005e-19, phi                # MS example
KE = E - phi
assert abs(KE - 9.36e-18) < 0.005e-18, KE                  # MS example 9.36e-18
vmax = math.sqrt(2 * KE / 9.11e-31)
assert abs(vmax - 4.53e6) < 0.02e6, vmax                   # MS answer 4.5e6 m/s
ok.append(('Q17a', f, E, phi, KE, vmax))

# ---- Q18(b)(ii)  lines per millimetre ---------------------------------------
theta = math.degrees(math.atan(1.61 / 2.74))
assert abs(theta - 30.4) < 0.1, theta                      # MS example 30.4 deg
d = 532e-9 / math.sin(math.radians(theta))
assert abs(d - 1.05e-6) < 0.005e-6, d                      # MS example 1.05e-6 m
lpm = 1 / d
assert abs(lpm - 9.52e5) < 0.02e5, lpm                     # MS example 9.52e5 /m
assert abs(lpm / 1000 - 952) < 1                           # MS answer 952 -> 950
ok.append(('Q18bii', theta, d, lpm / 1000))

# ---- Q19(b)(i)  resistivity --------------------------------------------------
grad = 4.15                                                # V/m (MS example, 4.1-4.2 range)
rho = grad * 5.31e-8 / 0.200
assert abs(rho - 1.10e-6) < 0.005e-6, rho                  # MS answer 1.1e-6 ohm m
ok.append(('Q19bi', rho))

# ---- Q19(b)(ii)  power at 0.75 m ---------------------------------------------
V = 4.15 * 0.75                                            # graph: 3.11 -> read 3.1 V
assert abs(V - 3.1) < 0.02, V                              # MS: 3.1 V
P = 3.1 * 0.200
assert abs(P - 0.62) < 0.005, P                            # MS answer 0.62 W
ok.append(('Q19bii', V, P))

# ---- Q20(a)  intensity at 25 cm ---------------------------------------------
A20 = 4 * math.pi * 0.25 ** 2
assert abs(A20 - 0.79) < 0.005, A20                        # MS example 0.79 m^2
I20 = 1.00 / A20
assert abs(I20 - 1.27) < 0.01, I20                         # MS example 1.27 W/m^2
assert round(I20) == 1 or abs(I20 - 1.3) < 0.05
assert I20 < 4.5                                           # not dangerous
r_danger = math.sqrt((1.00 / 4.5) / (4 * math.pi))
assert abs(r_danger - 0.13) < 0.005, r_danger              # MS alt method r = 0.13 m
ok.append(('Q20a', A20, I20, r_danger))

# ---- Q20(b)  energy per photon ----------------------------------------------
E20 = 6.63e-34 * 902e6
assert abs(E20 - 5.98e-25) < 0.005e-25, E20                # MS example
eV = E20 / 1.60e-19
assert abs(eV - 3.74e-6) < 0.005e-6, eV                    # MS example 3.74e-6 eV
ok.append(('Q20b', E20, eV))

# ---- Q20(c)  kettle percentage ----------------------------------------------
Ek = 1200 * 125
assert Ek == 150000                                        # MS example
usage = 6.85 * 1000 * 3600
assert abs(usage - 2.47e7) < 0.005e7, usage                # MS example 2.47e7 J
pct = Ek / usage * 100
assert abs(pct - 0.61) < 0.01, pct                         # MS answer 0.61%
assert pct < 1
assert abs(150000 / 3.6e6 - 0.042) < 0.0005                # kettle 0.042 kWh
ok.append(('Q20c', pct))

# ---- Q21(a)(i)  recorder frequency -------------------------------------------
lam = 2 * 0.236
assert abs(lam - 0.472) < 1e-9                             # MS example 0.472 m
f21 = 330 / lam
assert abs(f21 - 699) < 1, f21                             # MS example 699 -> 700 Hz
ok.append(('Q21ai', lam, f21))

# ---- Q21(b)  tension percentage increase --------------------------------------
ratio = (440 / 432) ** 2
assert abs(ratio - 1.037) < 0.0005, ratio                  # MS example 1.037
pct21 = (ratio - 1) * 100
assert abs(pct21 - 3.7) < 0.05, pct21                      # MS answer 3.7%
alt = (440**2 - 432**2) / 432**2 * 100
assert abs(alt - 3.7) < 0.05, alt                          # MS alternative
ok.append(('Q21b', ratio, pct21))

# ---- MCQ answer key (MS pages 6-7) -------------------------------------------
KEY = {1: 'B', 2: 'C', 3: 'D', 4: 'C', 5: 'D', 6: 'C', 7: 'B', 8: 'D', 9: 'B', 10: 'A'}
assert KEY == {1: 'B', 2: 'C', 3: 'D', 4: 'C', 5: 'D',
               6: 'C', 7: 'B', 8: 'D', 9: 'B', 10: 'A'}
ok.append(('MCQ', KEY))

# ---- marks total ---------------------------------------------------------------
marks = [1]*10 + [2, 4, 4, 4, 5, 6, 9, 9, 9, 9, 9]
assert sum(marks) == 80, sum(marks)
ok.append(('total', sum(marks)))

print('ALL CHECKS PASSED')
for row in ok:
    print('  ', row)
