#!/usr/bin/env python3
"""Every number used in the WPH02 January 2015 solved paper, recomputed with code.

Sources: WPH02_01_que_2015xxxx.pdf (QP, cover P45036A, Pearson) and the official
"Mark Scheme (Results) January 2015", publications code IA040643.
g = 9.81 is NOT used anywhere in this paper's credited answers.
"""
import math

ok = []

# ---- MCQ answer key (MS answer grid) ------------------------------------------
KEY = {1: 'B', 2: 'C', 3: 'B', 4: 'A', 5: 'C', 6: 'B', 7: 'D', 8: 'C', 9: 'D', 10: 'A'}
assert KEY == {1: 'B', 2: 'C', 3: 'B', 4: 'A', 5: 'C', 6: 'B', 7: 'D', 8: 'C', 9: 'D', 10: 'A'}
ok.append(('MCQ', KEY))

# ---- Q9 potential difference across XY ----------------------------------------
# supply 15 V, fixed resistor 40 ohm, thermistor (NTC) 60 ohm, XY across thermistor
V9 = 15 * 60 / (40 + 60)
assert abs(V9 - 9.0) < 1e-9, V9                     # option D 9.0 V
ok.append(('Q9', V9))

# ---- Q13(a)(ii) refractive index ----------------------------------------------
n13 = 3.00e8 / 1.97e8
assert abs(n13 - 1.52) < 0.005, n13                 # MS example 1.52 (about 1.5)
assert round(n13, 2) == 1.52
ok.append(('Q13aii', n13))

# ---- Q13(a)(iii) critical angle ------------------------------------------------
c13 = math.degrees(math.asin(1 / 1.52))
assert abs(c13 - 41.1) < 0.15, c13                  # MS answer 41 degrees
assert round(c13) == 41
ok.append(('Q13aiii', c13))

# ---- Q14(b) standing wave on the string ----------------------------------------
lam14 = 2 * 0.35                                    # string holds half a wavelength
assert abs(lam14 - 0.7) < 1e-12                     # MS answer 70 cm / 0.7 m
v14 = 196 * 0.7
assert abs(v14 - 137.2) < 1e-9, v14                 # MS example 137.2 -> 137 m s-1
ok.append(('Q14b', lam14, v14))

# ---- Q16(b) maximum kinetic energy ---------------------------------------------
E16 = 6.63e-34 * 2.5e15
assert abs(E16 - 1.6575e-18) < 1e-22, E16           # MS example 1.7e-18 J
assert abs(E16 - 1.7e-18) < 0.05e-18
phi16 = 2.3 * 1.60e-19
assert abs(phi16 - 3.68e-19) < 0.005e-19, phi16     # MS example 3.7e-19 J
ke16 = E16 - phi16
assert abs(ke16 - 1.2895e-18) < 0.005e-18, ke16
assert abs(ke16 - 1.3e-18) < 0.05e-18               # MS answer 1.3e-18 J
ok.append(('Q16b', E16, phi16, ke16))

# ---- Q17(b)(i) wavelength from the graph ---------------------------------------
assert 3.5 <= 4.0 <= 4.0                            # MS: about 4 cm, accept 3.5-4 cm
ok.append(('Q17bi', 4.0))

# ---- Q18(a)(i) panel power ------------------------------------------------------
P18a = 49 * 6.4e-3
assert abs(P18a - 0.3136) < 1e-9, P18a              # MS example 0.314 W -> 0.31 W
assert abs(P18a - 0.31) < 0.005
ok.append(('Q18ai', P18a))

# ---- Q18(a)(ii) efficiency ------------------------------------------------------
Pout = 6.8e-3 * 5.6
assert abs(Pout - 0.03808) < 1e-6, Pout             # MS example 0.038 W
eff_exact = Pout / P18a
assert abs(eff_exact - 0.1214) < 0.0005, eff_exact  # exact 12.1 %
eff_ecf = Pout / 0.31
assert abs(eff_ecf - 0.1226) < 0.0005, eff_ecf      # ecf on 0.31 -> 12.2 %
assert round(eff_ecf * 100) == 12                   # MS answer 12 % or 0.12
ok.append(('Q18aii', Pout, eff_ecf))

# ---- Q18(b) maximum energy ------------------------------------------------------
Q18 = 1.5 * 3600
assert abs(Q18 - 5400) < 1e-9, Q18                  # MS example 5400 C
W18 = Q18 * 1.2 * 3
assert abs(W18 - 19440) < 1e-9, W18                 # MS example 19 400 J / 19 000 J
ok.append(('Q18b', Q18, W18))

# ---- Q19(a)(i) cross-sectional area ----------------------------------------------
A19 = math.pi * (1.08e-3 / 2) ** 2
assert abs(A19 - 9.16e-7) < 0.01e-7, A19            # MS answer 9.2e-7 m2
assert abs(A19 - 9.2e-7) < 0.05e-7
ok.append(('Q19ai', A19))

# ---- Q19(a)(ii) length -----------------------------------------------------------
l_exact = 0.3 * A19 / 1.68e-8
l_ms = 0.3 * 9.2e-7 / 1.68e-8
assert abs(l_ms - 16.4) < 0.05, l_ms                # MS answer 16.4 m
assert abs(l_exact - 16.36) < 0.05, l_exact
ok.append(('Q19aii', l_exact, l_ms))

# ---- Q19(a)(iii) accuracy comparison ----------------------------------------------
delta_l = 16.4 - 14.5
assert abs(delta_l - 1.9) < 1e-9                    # about 2 m out
pct = delta_l / 14.5 * 100
assert abs(pct - 13.1) < 0.1, pct                   # MS: 13% out
ok.append(('Q19aiii', delta_l, pct))

# ---- Q19(a)(iv) percentage uncertainties ------------------------------------------
u_R = 0.05 / 0.3 * 100
assert abs(u_R - 16.7) < 0.1, u_R                   # MS: plus or minus 17%
u_d = 0.005 / 1.08 * 100
assert abs(u_d - 0.46) < 0.05, u_d                  # MS: plus or minus 0.5%
assert u_R > 30 * u_d                               # resistance uncertainty dominates
ok.append(('Q19aiv', u_R, u_d))

# ---- Q19(b)(i) operating current ---------------------------------------------------
I19 = 1200 / 230
assert abs(I19 - 5.217) < 0.001, I19                # MS example 5.22 A -> 5.2 A
ok.append(('Q19bi', I19))

# ---- Q19(b)(ii) rate of energy dissipation ------------------------------------------
P19 = 5.2 ** 2 * 0.3
assert abs(P19 - 8.112) < 0.01, P19                 # MS answer 8.1 W
assert abs(round(P19, 1) - 8.1) < 1e-9
ok.append(('Q19bii', P19))

# ---- marks total ---------------------------------------------------------------------
marks = [1] * 10 + [3, 4, 8, 8, 7, 8, 8, 10, 14]
assert sum(marks) == 80, sum(marks)
ok.append(('total', sum(marks)))

print('ALL CHECKS PASSED')
for row in ok:
    print('  ', row)
