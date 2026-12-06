"""Pre-check rendered widths of the new June 2016 ink lines (limit 551, x start 45)."""
import fitz

MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
F = fitz.Font(fontfile=MED)

LINES = [
    # Q11(b)
    "Diffraction occurs as the waves pass through the gap.",
    "At 7 cm the gap is much wider than the wavelength, so the wave passes through with little diffraction.",
    "As the gap narrows the diffraction becomes more significant.",
    "The diffraction is a maximum when the gap size equals the wavelength.",
    "When the wavelength is greater than the gap size, diffraction occurs but at a lower intensity.",
    # Q12
    "Photon model",
    "A photon description would score a maximum of 4 marks.",
    "An electron is excited to a higher energy level.",
    "When it falls back down, light is emitted and the stones glow.",
    "Violet has the lowest wavelength of the three lasers, so it has the highest frequency.",
    "Violet light photons have the highest energy (E = hf).",
    "Absorption can only be a single photon for a single electron.",
    "There is a minimum amount of energy that must be absorbed for the effect.",
    "Only the violet photons have sufficient energy for the effect.",
    "Wave model",
    "A wave description would score a maximum of 2 marks.",
    "With waves the energy would build up over time.",
    "So it should work with any frequency, wavelength or colour.",
    # Q13
    "The motion of the source produces the Doppler effect.",
    "This causes a change in the frequency heard.",
    # Q14(b)
    "If the path difference is n\u03bb, the waves are in phase.",
    "If the path difference is (n + \u00bd)\u03bb, the waves are in antiphase.",
    "Constructive interference occurs when the waves are in phase.",
    "Destructive interference occurs when the waves are in antiphase.",
    # Q15(b)/(c)
    "Once current flows the resistance decreases rapidly.",
    "The data list value of h is 6.63 \u00d7 10\u221234 J s, so the result is about 2.6% lower.",
    # Q16(c)
    "A separate ammeter and voltmeter would pass a larger current through the thermistor.",
    "Its temperature could then be higher than the recorded temperature of the water.",
    # Q17(c)
    "Q = I \u00d7 t = 0.3 A \u00d7 (60 \u00d7 60 s) = 1080 C.",
    # Q18
    "Polarised light has all of its oscillations in a single plane.",
    "Rotating the plane of polarisation by an additional 180\u00b0 leaves the plane the same again.",
]

bad = 0
for s in LINES:
    w = F.text_length(s, 11.5) + 45
    flag = 'OK ' if w <= 551 else 'OVERFLOW'
    if w > 551:
        bad += 1
    print('%s %6.1f  %s' % (flag, w, s[:88]))
print('overflow count', bad)
