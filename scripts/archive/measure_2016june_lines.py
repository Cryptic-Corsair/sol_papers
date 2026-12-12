"""Pre-measure candidate ink lines for the WPH02 June 2016 rewrite.
Replicates the generator W() logic and reports width vs the 506 pt budget.
"""
import fitz

F = fitz.Font(fontfile='/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf')
BUDGET = 551.0 - 45.0

LINES = [
    # Q11(a) p6
    'v = f\u03bb, so \u03bb = v \u00f7 f = 0.24 m s\u207b\u00b9 \u00f7 20 Hz = 0.012 m, which is 1.2 cm.',
    'The wavelength is indeed about 1 cm.',
    # Q11(b) p7
    'Diffraction occurs as the waves pass through the gap, so the wave spreads.',
    'At 7 cm the gap is much wider than the wavelength, so there is little diffraction.',
    'As the gap narrows the diffraction becomes more significant, a maximum when gap = \u03bb.',
    'When the wavelength is greater than the gap size, diffraction still occurs at a lower intensity.',
    # Q12 p8
    'Photon model.  An electron is excited to a higher energy level.',
    'When it falls back down, light is emitted and the stones glow.',
    'Violet has the lowest wavelength of the three lasers, so it has the highest frequency.',
    'Violet light photons have the highest energy, E = hf.',
    'Absorption can only be a single photon for a single electron.',
    'There is a minimum amount of energy that must be absorbed for the effect.',
    'Only the violet photons have sufficient energy, so the glow is seen at once with violet.',
    'Wave model.  With waves the energy would build up over time.',
    'So it should work with any frequency, wavelength or colour.',
    'The red and green lasers have no effect, which the wave model cannot explain.',
    # Q13 p9
    'The motion of the source produces the Doppler effect, which changes the frequency heard.',
    'Before X the car is moving towards the observer, so the frequency is increased.',
    'After X the car is moving away from the observer, so the frequency is decreased.',
    'The wavefronts get closer before X and further apart after X.',
    'Since v = f\u03bb, the decrease in wavelength before X causes the increase in frequency.',
    'At X the frequency observed is the frequency of the sound emitted (the peak).',
    # Q14(a) p10
    'One complete cycle of the trace spans 2.5 divisions, so T = 2.5 \u00d7 10 \u00b5s = 25 \u00b5s.',
    'f = 1 \u00f7 T = 1 \u00f7 (25 \u00d7 10\u207b\u2076 s) = 40 000 Hz.',
    # Q14(b) p11
    'The emitters are connected to the same signal generator.',
    'So the signals from the emitters are in phase (the emitters are coherent sources).',
    'There is a path difference between the waves arriving from each source.',
    'The two waves superpose, so interference takes place at the detector.',
    'If the path difference is n\u03bb the waves are in phase, and for (n + \u00bd)\u03bb in antiphase.',
    'So constructive interference occurs when in phase, and destructive when in antiphase.',
    'Constructive interference creates the maximum amplitude of trace 2.',
    'Destructive interference creates the almost zero amplitude of trace 3.',
    'As the detector is moved, the path difference keeps changing between these values.',
    'So the trace keeps changing from trace 2 to trace 3 and back again.',
    # Q15(a) p12
    'From the graph, at V = 3.5 V the current is I = 610 mA = 0.61 A.',
    'R = V \u00f7 I = 3.5 V \u00f7 0.61 A = 5.7 \u03a9.',
    # Q15(b) p13
    'Initially there is zero current, so the resistance of the LED is infinite (very high).',
    'Once a threshold p.d. is reached and current flows, the resistance decreases rapidly.',
    # Q15(c) p13
    'From the graph the threshold p.d. is V = 2.3 V, so the energy of each electron is W = QV.',
    'W = QV = 1.6 \u00d7 10\u207b\u00b9\u2079 C \u00d7 2.3 V = 3.68 \u00d7 10\u207b\u00b9\u2079 J.',
    'That is the energy equal to the gap between the conduction band and the valence band.',
    'Use E = hf with f = 5.7 \u00d7 10\u00b9\u2074 Hz, so h = E \u00f7 f.',
    'h = 3.68 \u00d7 10\u207b\u00b9\u2079 J \u00f7 5.7 \u00d7 10\u00b9\u2074 Hz = 6.46 \u00d7 10\u207b\u00b3\u2074 J s.',
    'The data list value of h is 6.63 \u00d7 10\u207b\u00b3\u2074 J s, so the result is about 3% lower.',
    'So the technique gives a value of h close to the accepted value.',
    # Q16(a)(i) p14
    'The graph only shows that the resistance decreases with increasing temperature.',
    'A graph of 1/resistance against temperature would be required.',
    'Inverse proportionality would give a straight line through the origin on that graph.',
    # Q16(a)(ii) p15
    'As the temperature increases the atoms (ions) of the thermistor vibrate more.',
    'So, as the temperature increases, more electrons (charge carriers) become free.',
    'Since I = nAqv this allows a greater current for the same p.d.',
    'Since I increases and R = V/I, R decreases.',
    # Q16(b) p15
    'The same current flows through T and R, so the resistances are in the same ratio as the p.d.s.',
    '5.2 k\u03a9 \u00f7 R(total) = 8.5 V \u00f7 12 V, so R(total) = 7.34 k\u03a9.',
    'R(T) = 7.34 k\u03a9 \u2212 5.2 k\u03a9 = 2.1 k\u03a9.',
    'The graph gives a temperature of 41 \u00b0C for a resistance of 2.1 k\u03a9.',
    # Q16(c) p16
    'The ohmmeter uses a very small current, so it will not have a heating effect.',
    'A larger current from a separate ammeter and voltmeter circuit could heat the thermistor.',
    'Its temperature would then be higher than the recorded temperature of the water.',
    # Q17(a) p17
    'With a very high resistance voltmeter, the current it draws is zero (negligible).',
    'So the lost volts (Ir) are very low (zero) and the terminal p.d. equals the e.m.f.',
    'From \u03b5 = V + Ir with Ir = 0, \u03b5 = V.',
    # Q17(b)(i) p18
    'The e.m.f. equals the sum of the p.d.s round the circuit, so \u03b5 = V + Ir.',
    '2.04 V = 1.60 V + (12.4 \u00d7 10\u207b\u00b3 A) \u00d7 r',
    'r = (2.04 \u2212 1.60) V \u00f7 (12.4 \u00d7 10\u207b\u00b3 A) = 35.5 \u03a9.',
    # Q17(b)(ii) p18
    'Power arriving = intensity \u00d7 area = 270 W m\u207b\u00b2 \u00d7 1.6 \u00d7 10\u207b\u00b3 m\u00b2 = 0.432 W.',
    'Power in the load resistor = I \u00d7 V = 12.4 \u00d7 10\u207b\u00b3 A \u00d7 1.60 V = 1.98 \u00d7 10\u207b\u00b2 W.',
    'Efficiency = useful output \u00f7 input = 1.98 \u00d7 10\u207b\u00b2 W \u00f7 0.432 W = 0.046.',
    # Q17(c) p19
    'Q = I \u00d7 t = 0.3 A \u00d7 (60 \u00d7 60 s) = 1080 C, which is nearly 1100 C as the student says.',
    'So the calculation is correct, but the statement is not.',
    'The battery does not store charge.',
    'The 1080 C is the charge that flows round the circuit, not charge that is stored.',
    'What the battery stores is energy, W = QV = 1080 C \u00d7 1.2 V = 1296 J (about 1300 J).',
    # Q18(a) p20
    'Polarised light has all of its oscillations in a single plane only.',
    'That plane is the plane of polarisation.',
    'The plane of polarisation includes the direction of propagation of the light.',
    # Q18(b)(i) p20
    'In step 2 the analyser is at 90\u00b0 to the polariser.',
    'So the light is absorbed by the analyser, and no light from the source is seen.',
    # Q18(b)(ii) p21
    'Rotating the plane of polarisation by an extra 180\u00b0 leaves the plane the same again.',
    'The analyser is then again at 90\u00b0 to the plane, so the light is again absorbed.',
    'Another possible angle of rotation is 235\u00b0 (55\u00b0 + 180\u00b0).',
    # Q18(b)(iii) p21
    'The difference in intensity between nearly maximum and maximum intensity is small.',
    'It is easier to judge when no light is seen than to judge the maximum intensity.',
    'So there is a greater (percentage) uncertainty when the maximum position is used.',
    # Q18(c) p22
    'The electrons in a sodium atom are found in discrete (specific) energy levels.',
    'The electrons are excited and move to higher energy levels.',
    'The electrons then fall (rapidly) to lower levels.',
    'They emit the energy as photons with energy equal to the difference in levels.',
    'The photon energy is hf (or hc \u00f7 \u03bb).',
    'Only specific energy changes are possible, so only specific wavelengths are emitted.',
]

bad = []
for t in LINES:
    w = F.text_length(t, 11.5)
    flag = 'OVER' if w + 45 > 551.0 else 'ok'
    if flag == 'OVER':
        bad.append(t)
    print('%7.1f %s  %s' % (w, flag, t[:70]))
print()
print('over budget:', len(bad))
for t in bad:
    print('  ', round(F.text_length(t, 11.5), 1), t)
