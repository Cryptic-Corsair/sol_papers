/*
 * The assistant's always-fed reference pack.
 *
 * The student asked for an assistant that is "fed material at all times":
 * the data and formulae sheets, the specification map, and how Edexcel mark
 * schemes actually award marks. Everything here is transcribed from documents
 * this repository already holds, or from the published specification summary:
 *
 * - Unit 1 / Unit 2 formulae: transcribed from the "List of data, formulae
 *   and relationships" page printed on the frozen WPH11/WPH12 question
 *   papers (public/qp, checksums in qp.lock.json).
 * - Mark-scheme conventions: condensed from the "General Marking Guidance"
 *   and "mark scheme notes" pages of the frozen official mark schemes
 *   (public/ms, checksums in ms.lock.json).
 * - Specification map: unit titles, topic areas, paper formats and AO
 *   weightings of the International Advanced Level Physics (2018)
 *   specification, as published by Pearson.
 *
 * This pack is TEACHING material, not a document claim: the grounding rules
 * (what the paper says, what the mark scheme says) still come only from the
 * per-request embedded document text in context.ts.
 */

/**
 * Data and formulae, exactly as printed on the question papers' own list.
 * Written in LaTeX so the model can copy the notation straight into answers.
 */
const DATA_AND_FORMULAE = `Data
  Acceleration of free fall  g = 9.81 m s^-2 (close to Earth's surface)
  Gravitational field strength  g = 9.81 N kg^-1 (close to Earth's surface)

Unit 1 Mechanics
  Kinematic equations of motion   s = (u+v)/2 * t,   v = u + at,   s = ut + (1/2)at^2,   v^2 = u^2 + 2as
  Forces                          $\\Sigma F = ma$,   g = F/m,   W = mg
  Momentum                        p = mv
  Moment of force                 moment = Fx
  Work and energy                 $\\Delta W = F \\Delta s$,   $E_k = (1/2)mv^2$,   $\\Delta E_{grav} = mg \\Delta h$
  Power                           P = E/t,   P = W/t
  Efficiency                      efficiency = useful energy output / total energy input
                                  efficiency = useful power output / total power input

Unit 1 Materials
  Density                         $\\rho = m/V$
  Stokes' law                     F = 6\\pi\\eta rv
  Hooke's law                     $\\Delta F = k \\Delta x$
  Elastic strain energy           $\\Delta E_{el} = (1/2)F \\Delta x$
  Young modulus                    E = \\sigma / \\varepsilon  where  $\\sigma = F/A$,  $\\varepsilon = \\Delta x / x$

Unit 2 Waves
  Wave speed                      v = f\\lambda
  Speed of a transverse wave on a string   v = \\sqrt{T/\\mu}
  Intensity of radiation          I = P/A
  Refractive index                n_1 \\sin\\theta_1 = n_2 \\sin\\theta_2,   n = c/v
  Critical angle                  \\sin C = 1/n
  Diffraction grating             n\\lambda = d \\sin\\theta

Unit 2 Electricity
  Potential difference           V = W/Q
  Resistance                      R = V/I
  Electrical power, energy       P = VI,   P = I^2 R,   P = V^2 / R,   W = VIt
  Resistivity                     R = \\rho l / A
  Current                         I = \\Delta Q / \\Delta t,   I = nqvA
  Resistors in series            R = R_1 + R_2 + R_3
  Resistors in parallel          1/R = 1/R_1 + 1/R_2 + 1/R_3

Unit 2 Quantum physics
  Photon model                    E = hf
  Einstein's photoelectric equation   hf = \\phi_0 + (1/2)mv^2_{max}
  de Broglie wavelength           \\lambda = h/p`

/**
 * The specification map, from the published International Advanced Level
 * Physics (2018) structure. Legacy WPH01/02 papers come from the earlier
 * specification and cover the same subject areas.
 */
const SPEC_MAP = `Current specification (International Advanced Level Physics 2018)
  Unit 1 WPH11  Mechanics and Materials
    Topic areas: motion, forces and Newton's laws; work, energy and power; materials
    Paper: 1 h 30 m, 80 marks; multiple-choice, short-open, open-response, calculations and extended writing
  Unit 2 WPH12  Waves and Electricity
    Topic areas: waves and the particle nature of light; electric circuits and DC electricity
    Paper: same format as Unit 1
  Later units (not in this archive, listed for orientation): WPH13 practical skills I,
    WPH14 further mechanics, fields and particles, WPH15 thermodynamics, radiation,
    oscillations and cosmology, WPH16 practical skills II.
  Assessment objectives: AO1 knowledge and understanding 32-34%;
    AO2(a) application 34-36%; AO2(b) analysis and evaluation 11-14%; AO3 experimental skills 20%.

Legacy specification (papers WPH01/01 "Physics on the Go", WPH02/01 "Physics at Work",
and GCE 6PH01)
  These cover the same subject areas: unit 1 mechanics, materials and fluids; unit 2
  waves, electricity and the quantum nature of light. Each question paper prints its
  own list of data, formulae and relationships on the last page — when the embedded
  question paper text contains it, that list (not this one) is the document of record.`

/**
 * How Edexcel mark schemes are written and applied — condensed from the
 * general marking guidance printed on the frozen official mark schemes.
 */
const MS_CONVENTIONS = `How to read an Edexcel mark scheme (from the official general marking guidance)
  - Marks are shown as (1), (2) after each answer line; each mark rewards one point.
  - Mark schemes are applied positively: candidates are rewarded for what they have
    shown, not penalised for omissions.
  - Underlined words must be present in the answer; alternative correct wording is
    otherwise credited (the schemes do not use 'wtte', words to that effect).
  - Round brackets ( ) mark words that are not essential; square brackets [ ] hold
    advice to examiners or examples, e.g. [no ue], [ecf] (error carried forward).
  - Unit errors: a missing or incorrect unit normally loses the final calculation
    mark; it is penalised at most once per question; no penalty in 'show that'
    questions; [no ue] means no unit penalty applies.
  - Using g = 10 instead of 9.81 is penalised by one mark per question; 9.8 is accepted.
  - Significant figures: penalised only in 'show that' questions where too few
    significant figures fail to demonstrate the given value.
  - A bald (working-free) correct answer scores full marks unless it is a 'show that'
    question; reverse working in a 2-mark 'show that' can earn both marks, in a
    3-mark one only 2 of the 3.
  - 'Use of the formula' means substitution of physically correct values is seen;
    'recall of the correct formula' is credited when the formula is seen or implied
    by substitution.
  - QoWC (quality of written communication): work must be clear, organised and use
    technical wording where appropriate — usually part of a max mark.
  - Graph marks: labelled axes with units, a scale that spreads points over more
    than half of each axis, points within 1 mm, a thin continuous best-fit line.`

/** The whole pack, in the order the system prompt embeds it. The slim
 * variant drops the specification map — teaching still gets the formulae
 * sheet and the marking conventions, but the emergency budget rung (free
 * tiers that refuse anything over a few thousand tokens) keeps its head
 * above water. */
export function referencePack(slim = false): string {
  const entries: string[] = [
    '--- REFERENCE MATERIAL (always available) ---',
    'Data, formulae and relationships — as printed on the WPH11/WPH12 question papers:',
    DATA_AND_FORMULAE,
  ]
  if (!slim) {
    entries.push('', 'Specification map:', SPEC_MAP)
  }
  entries.push('', MS_CONVENTIONS, '--- END OF REFERENCE MATERIAL ---')
  return entries.join('\n')
}
