#!/usr/bin/env python3
"""Every number used in the WPH11 June 2020 solved paper, recomputed with code.
Sources: WPH11_01_que_20201008.pdf (QP, cover Tuesday 12 May 2020) and
WPH11_01_msc_20210113.pdf (official MS, October 2020 branding).
g = 9.81 m s-2 everywhere, as the formulae list instructs."""
import math

g = 9.81
ok = []

# ---- Q11(a)  show P input about 70 kW -------------------------------------
E_in = 32e6 * 65                    # J, 65 litres at 32 MJ per litre
t = 8 * 3600                        # s
P_in = E_in / t
assert abs(E_in - 2.08e9) < 1
assert abs(P_in - 72222.2) < 0.5    # 72.2 kW
ok.append(('11a', round(P_in/1000, 1)))

# ---- Q11(b)  show P output about 50 kW ------------------------------------
W_out = 2.1e3 * 730e3               # J, F * s
assert abs(W_out - 1.533e9) < 1e3   # 1.53 x 10^9 J  (MS example line has a 10^6 typo)
P_out = W_out / t
assert abs(P_out - 53229.2) < 0.5   # 53.2 kW
ok.append(('11b', round(P_out/1000, 1)))

# ---- Q11(c)  efficiency ----------------------------------------------------
eff = P_out / P_in
assert abs(eff - 0.73696) < 1e-4    # 0.74
ok.append(('11c', round(eff, 3)))

# ---- Q13(b)  moments about O ----------------------------------------------
Mw = 15 * g * 0.6                   # moment of weight about O
assert abs(Mw - 88.29) < 1e-9       # 88.3 N m
T = Mw / (0.8 * math.sin(math.radians(20)))
assert abs(T - 322.68) < 0.05       # 323 N, less than 350 N so it will not break
Mmax = 350 * 0.8 * math.sin(math.radians(20))
assert abs(Mmax - 95.77) < 0.05     # greatest moment the wire could give
assert Mmax > Mw
ok.append(('13b', round(T, 1), round(Mw, 2), round(Mmax, 2)))

# ---- Q17(a)(ii)  launch speed from max height 42 m -------------------------
uv = math.sqrt(2 * g * 42)          # vertical component at launch
assert abs(uv - 28.706) < 0.01      # u sin 30
u = uv / math.sin(math.radians(30))
assert abs(u - 57.41) < 0.02        # 57.4 m/s, about 60
ok.append(('17aii', round(uv, 2), round(u, 2)))

# ---- Q17(a)(iii)  horizontal range vs 8.2 km -------------------------------
tflight = 2 * uv / g
assert abs(tflight - 5.8522) < 0.01
uh = u * math.cos(math.radians(30))
assert abs(uh - 49.72) < 0.02
rng = uh * tflight
assert abs(rng - 290.9) < 0.5       # 291 m, far less than 8.2 km
ok.append(('17aiii', round(tflight, 2), round(rng, 0)))

# ---- Q18(a)  momentum conservation ----------------------------------------
p_before = 0.17 * 1.6
p_mallet_after = 0.17 * 0.3
v_disc = (p_before - p_mallet_after) / 0.035
assert abs(p_before - 0.272) < 1e-12
assert abs(p_mallet_after - 0.051) < 1e-12
assert abs(v_disc - 6.3143) < 0.001  # 6.3 m/s
ok.append(('18a', round(v_disc, 2)))

# ---- Q18(b)  frictional force on the disc ---------------------------------
Ek = 0.5 * 0.035 * 5.0**2
assert abs(Ek - 0.4375) < 1e-12      # 0.44 J
h = 0.065 * math.sin(math.radians(30))
Egrav = 0.035 * g * h
assert abs(Egrav - 0.011159) < 1e-6  # 1.12 x 10^-2 J
Ffric = (Ek - Egrav) / 0.065
assert abs(Ffric - 6.5591) < 0.01    # 6.6 N
ok.append(('18b', round(Ek, 4), round(Egrav, 5), round(Ffric, 2)))

# ---- Q19(b)(i)  Young modulus of steel from the graph ----------------------
E_steel = 200e6 / 0.0013             # MS read-off, 200 MPa at strain 0.0013
assert abs(E_steel - 1.538e11) < 0.01e11   # in the accepted 1.5 to 1.8 x 10^11 band
ok.append(('19bi', E_steel/1e11))

# ---- Q19(b)(ii)  stress in a steel strand ----------------------------------
F = 0.62 * 270                       # N, tension per m times span
assert abs(F - 167.4) < 1e-9
sigma = F / 2.3e-6
assert abs(sigma - 72.78e6) < 0.01e6  # 72.8 MPa, about 70
ok.append(('19bii', round(F, 1), round(sigma/1e6, 1)))

# ---- Q19(b)(iii)  steel extension vs aluminium extension -------------------
strain_al = 0.95 / 270
assert abs(strain_al - 3.5185e-3) < 1e-6   # 3.5 x 10^-3
de_steel = 0.0005 * 270
assert abs(de_steel - 0.135) < 1e-9        # about 0.14 m (MS)
ratio = 0.95 / de_steel
assert abs(ratio - 7.04) < 0.05            # aluminium extends about 7 times more
ok.append(('19biii', round(strain_al, 6), round(de_steel, 3), round(ratio, 2)))

# ---- MCQ 3  roller coaster v = sqrt(2 g delta h) ---------------------------
v3 = math.sqrt(2 * g * 45)           # drop from P to Q is 75 - 30 = 45 m
assert abs(v3 - math.sqrt(90 * g)) < 1e-9          # option D
assert abs(math.sqrt(45 * g) * math.sqrt(2) - v3) < 1e-9   # C is out by sqrt 2
ok.append(('mcq3', round(v3, 2)))

# ---- MCQ 6  lamp energy ----------------------------------------------------
assert abs(120 / 0.68 - 176.47) < 0.01              # D
assert abs(0.68 * 120 * 100 - 8160) < 1e-9          # A nonsense
assert abs(0.68 * 120 - 81.6) < 1e-9                # B gives output > input? no, lower
ok.append(('mcq6', round(120/0.68, 1)))

# ---- MCQ 4  change of velocity --------------------------------------------
assert (+20) - (+50) == -30                          # B
ok.append(('mcq4', -30))

for row in ok:
    print('OK', row)
print('all numeric checks passed')
