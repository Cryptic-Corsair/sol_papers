"""WPH11/01 October 2020 - verify every numeric answer against the MS with code."""
from math import sin, cos, radians, sqrt

g = 9.81
print('--- Q11(a) power input ---')
E_in = 32e6 * 65
t = 8 * 3600
P_in = E_in / t
print(f'E_in = {E_in/1e6:.0f} MJ, t = {t} s -> P_in = {P_in/1e3:.1f} kW  (MS: 72.2, show ~70)')

print('--- Q11(b) power output ---')
v_avg = 730e3 / t
W = 2.1e3 * 730e3
P_out = W / t
print(f'v = {v_avg:.2f} m/s, W = {W/1e6:.2f} MJ -> P_out = {P_out/1e3:.1f} kW  (MS: 53.2, show ~50)')

print('--- Q11(c) efficiency ---')
eff = P_out / P_in
print(f'eff = {eff:.3f} -> 0.74  (MS: 0.74 or 74%)')

print('--- Q13(b) flagpole wire ---')
W_pole = 15 * g
M_w = W_pole * 0.6
T = M_w / (0.8 * sin(radians(20)))
M_max = 350 * 0.8 * sin(radians(20))
print(f'W = {W_pole:.2f} N, moment of W = {M_w:.2f} N m')
print(f'T = {T:.1f} N  (< 350 -> will not break; MS: 322.7)')
print(f'max moment from wire at 350 N = {M_max:.2f} N m  (> {M_w:.2f}; MS: 95.77)')

print('--- Q17(a)(ii) launch speed ---')
v_vert = sqrt(2 * g * 42)
u = v_vert / sin(radians(30))
print(f'v_vert = sqrt(2g*42) = {v_vert:.2f} m/s -> u = {u:.1f} m/s  (MS: 57.4, show ~60)')

print('--- Q17(a)(iii) range + visibility ---')
t_f = 2 * v_vert / g
u_h = u * cos(radians(30))
rng = u_h * t_f
print(f't_flight = {t_f:.2f} s, u_h = {u_h:.1f} m/s -> range = {rng:.0f} m  (MS: 291)')
close = 8200 - rng
print(f'closest distance to rescue boat = 8200 - {rng:.0f} = {close:.0f} m = {close/1000:.2f} km < 8.0 km -> visible  (MS: 7.9 km)')

print('--- Q18(a) momentum ---')
p_before = 0.17 * 1.6
p_after_mallet = 0.17 * 0.3
v_disc = (p_before - p_after_mallet) / 0.035
print(f'p_before = {p_before:.3f}, p_mallet_after = {p_after_mallet:.3f} -> v = {v_disc:.2f} m/s  (MS: 6.3)')

print('--- Q18(b) friction ---')
Ek = 0.5 * 0.035 * 5.0**2
h = 0.065 * sin(radians(30))
Egrav = 0.035 * g * h
Ff = (Ek - Egrav) / 0.065
print(f'Ek = {Ek:.3f} J, h = {h*100:.2f} cm, Egrav = {Egrav:.4f} J -> Ff = {Ff:.2f} N  (MS: 6.56 -> 6.6 N)')
a = (5.0**2) / (2 * 0.065)
W_comp = 0.035 * g * sin(radians(30))
F_res = 0.035 * a
Ff2 = F_res - W_comp
print(f'METHOD 2 check: a = {a:.1f} m/s2, F_res = {F_res:.2f} N, W comp = {W_comp:.2f} N -> Ff = {Ff2:.2f} N')

print('--- Q19(b)(i) Young modulus steel (graph reading) ---')
for strain in (0.0015, 0.0017, 0.0020):
    E = 300e6 / strain
    print(f'  if strain at 300 MPa = {strain}: E = {E/1e11:.2f}e11 Pa')

print('--- Q19(b)(ii) stress ---')
F_str = 0.62 * 270
stress = F_str / 2.3e-6
print(f'F = 0.62 x 270 = {F_str:.1f} N -> sigma = {stress/1e6:.1f} MPa  (MS: 72.8, show ~70)')

print('--- Q19(b)(iii) strains ---')
eps_al = 0.95 / 270
eps_st = stress / 1.7e11
de_st = eps_st * 270
print(f'strain Al = {eps_al:.4f}  (from given ext 0.95 m over 270 m)')
print(f'steel at 72.8 MPa: strain ~ 72.8e6/1.7e11 = {eps_st:.5f} -> ext = {de_st:.2f} m  (MS: ~0.14 m via graph)')
print(f'ratio Al:steel = {eps_al/eps_st:.1f}x  -> steel core limits sag')
