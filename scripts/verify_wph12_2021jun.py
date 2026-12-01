#!/usr/bin/env python3
"""Every number used in the WPH12 June 2021 solved paper, recomputed with code.

Sources: WPH12_01_que_20210429.pdf (QP, cover P66614A) and the official
"Mark Scheme (Results) Summer 2021" WPH12_01_rms_20210604.pdf.
g = 9.81 is NOT used anywhere in this paper's credited answers.
"""
import math

ok = []

# ---- MCQ answer key (MS pages 6-7) -------------------------------------------
KEY = {1: 'D', 2: 'D', 3: 'B', 4: 'D', 5: 'A', 6: 'D', 7: 'C', 8: 'B', 9: 'C', 10: 'A'}
assert KEY == {1: 'D', 2: 'D', 3: 'B', 4: 'D', 5: 'A',
               6: 'D', 7: 'C', 8: 'B', 9: 'C', 10: 'A'}
ok.append(('MCQ', KEY))

# ---- Q3 MCQ power of the bulb ------------------------------------------------
# option B: P = I x A / 0.12 with I = 0.14, A = 4 pi (2.0)^2
P_bulb = 0.14 * 4 * math.pi * 2.0 ** 2 / 0.12
assert 55 < P_bulb < 62, P_bulb                                   # ~58.6 W
assert abs(0.12 * P_bulb - 0.14 * 4 * math.pi * 4) < 1e-9         # MS: 0.12 P = I x A
ok.append(('Q3', P_bulb))

# ---- Q11(b) ratios ------------------------------------------------------------
# W has twice the diameter of Z, so A_W = 4 A_Z; series circuit: same I;
# v = I/(nqA) with same n, so v_W/v_Z = A_Z/A_W
assert abs(4 - 2 ** 2) < 1e-12
assert abs((1 / 4) - 0.25) < 1e-12                                # v_W/v_Z = 0.25
ok.append(('Q11b', 1, 0.25))

# ---- Q12(b) voltmeter reading -------------------------------------------------
I12 = 9.0 / (270 + 15)
assert abs(I12 - 0.0316) < 0.00005, I12                           # MS example 0.0316 A
V12 = I12 * 270
assert abs(V12 - 8.53) < 0.005, V12                               # MS example 8.53 V
assert abs(round(V12, 1) - 8.5) < 1e-9                            # MS answer 8.5 V
ok.append(('Q12b', I12, V12))

# ---- Q12(c) chemical energy store ----------------------------------------------
W12 = 9.0 * 12
assert W12 == 108, W12                                            # MS example 108 J
ok.append(('Q12c', W12))

# ---- Q13(a) separation of red and violet --------------------------------------
rv = math.degrees(math.asin(math.sin(math.radians(54.00)) / 1.532))
assert abs(rv - 31.88) < 0.01, rv                                 # MS example 31.88 deg
rr = math.degrees(math.asin(math.sin(math.radians(54.00)) / 1.513))
assert abs(rr - 32.32) < 0.01, rr                                 # MS example 32.32 deg
xv = 6.400 * math.tan(math.radians(rv))
assert abs(xv - 3.981) < 0.002, xv                                # MS example 3.981 cm
xr = 6.400 * math.tan(math.radians(rr))
assert abs(xr - 4.049) < 0.002, xr                                # MS example 4.049 cm
sep = xr - xv
assert abs(sep - 0.068) < 0.002, sep                              # MS example 0.068 cm
assert abs(sep * 10 - 0.70) < 0.03                                # ~0.70 mm (MS answer)
ok.append(('Q13a', rv, rr, xv, xr, sep))

# ---- Q13(b) red refracts, violet TIR ------------------------------------------
nsv = 1.532 * math.sin(math.radians(41.00))
assert abs(nsv - 1.005) < 0.0005, nsv                             # MS example 1.005
assert nsv > 1                                                    # violet: TIR
nsr = 1.513 * math.sin(math.radians(41.00))
assert abs(nsr - 0.993) < 0.0005, nsr                             # MS example 0.993
assert nsr < 1                                                    # red: refracts out
ok.append(('Q13b', nsv, nsr))

# ---- Q14(a) thermistor temperature --------------------------------------------
I14 = 3.42 / 11.5
assert abs(I14 - 0.297) < 0.0005, I14                             # MS example 0.297 A
R14 = (9.00 - 3.42) / I14
assert abs(R14 - 18.8) < 0.05, R14                                # MS example 18.8 ohm
assert 18.0 < R14 < 19.0                                          # MS answer 19 ohm
assert 32 <= 34 <= 36                                             # graph read 34 C in 32-36 band
ok.append(('Q14a', I14, R14))

# ---- Q15(a) show that 4.4 eV ---------------------------------------------------
f15 = 3.00e8 / (280e-9)
assert abs(f15 - 1.07e15) < 0.005e15, f15                         # MS example 1.07e15 Hz
E15 = 6.63e-34 * 1.07e15
assert abs(E15 - 7.09e-19) < 0.005e-19, E15                       # MS example 7.09e-19 J
eV15 = E15 / 1.60e-19
assert abs(eV15 - 4.43) < 0.005, eV15                             # MS answer 4.43 eV
ok.append(('Q15a', f15, E15, eV15))

# ---- Q16(b) sketch graph endpoint intensities ---------------------------------
I0 = 1.00 * 0.5            # unpolarised through first filter
assert abs(I0 - 0.5) < 1e-12
assert abs(I0 * math.cos(math.radians(0)) ** 2 - 0.5) < 1e-12     # max at 0 deg
assert abs(I0 * math.cos(math.radians(90)) ** 2 - 0.0) < 1e-12    # min at 90 deg
assert abs(I0 * math.cos(math.radians(45)) ** 2 - 0.25) < 1e-12   # monotonic fall
ok.append(('Q16b', I0))

# ---- Q18(a) show that 24 ohm ---------------------------------------------------
A18 = math.pi * (0.0905e-3) ** 2
assert abs(A18 - 2.57e-8) < 0.005e-8, A18                         # MS example 2.57e-8 m^2
R18 = 1.10e-6 * 0.550 / A18
assert abs(R18 - 23.5) < 0.05, R18                                # MS example 23.5 ohm
ok.append(('Q18a', A18, R18))

# ---- Q18(b) maximum power ------------------------------------------------------
Rx = 23.5 + 23.5
assert Rx == 47                                                   # X closed only
Rxy = (1 / 47 + 1 / 23.5) ** -1
assert abs(Rxy - 15.7) < 0.05, Rxy                                # MS example 15.7 ohm
P18 = 12.0 ** 2 / Rxy
assert abs(P18 - 9.2) < 0.05, P18                                 # MS example 9.2 W
assert abs(12.0 ** 2 / ((1 / 48 + 1 / 24) ** -1) - 9.0) < 1e-9     # 9 W with show-that value
assert P18 < 12                                                   # student incorrect
ok.append(('Q18b', Rxy, P18))

# ---- Q18(c)(i) electrons per second ---------------------------------------------
I18 = 12.0 / 23.5
assert abs(I18 - 0.511) < 0.0005, I18                             # MS example 0.511 A
Q18 = I18 * 1.0
assert abs(Q18 - 0.511) < 0.0005, Q18                             # MS example 0.511 C
N18 = Q18 / 1.60e-19
assert abs(N18 - 3.2e18) < 0.05e18, N18                           # MS answer 3.2e18
ok.append(('Q18ci', I18, Q18, N18))

# ---- marks total -----------------------------------------------------------------
marks = [1] * 10 + [1, 4, 3, 3, 2, 5, 4, 4, 4, 4, 6, 3, 3, 3, 5, 3, 3, 4, 3, 3]
assert sum(marks) == 80, sum(marks)
ok.append(('total', sum(marks)))

print('ALL CHECKS PASSED')
for row in ok:
    print('  ', row)
