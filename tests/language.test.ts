import { describe, expect, test } from 'bun:test'
import { stripForeignTail, TailHoldback, TAIL_GUARD_HOLDBACK } from '../src/lib/assistant/language'

/** A realistic English working, ending the way the house method ends. */
const ENGLISH_BODY = `> A kernel is heated until it pops. Steam is ejected downwards, and the popped kernel moves upwards with an initial speed of 1.5 m s⁻¹. Calculate the speed at which the steam is ejected.

Taking downwards as the positive direction, what we know is:

| Quantity | Symbol | Value |
| --- | --- | --- |
| Mass of the popped kernel | $m_k$ | <given>0.0946 g = 0.0000946 kg</given> |
| Mass of the steam | $m_s$ | <given>0.0154 g = 0.0000154 kg</given> |
| Initial speed of the kernel | $u$ | <given>1.5 m s⁻¹, upwards</given> |
| Speed of the steam | $v$ | <want>unknown</want> |

**Derive the equation we need.** Momentum is conserved because no external
force acts during the pop:

$$
m_k u_k + m_s v_s = 0
$$

**Substitute the values.** One operation per line:

$$
\\begin{aligned}
v &= \\frac{0.0000946 \\times 1.5}{0.0000154} \\\\
&= 9.2\\ \\text{m s}^{-1}
\\end{aligned}
$$

**Final answer:** The steam is ejected at approximately **<ans>9.2 m s⁻¹</ans>**
downwards — the momentum it carries equals the kernel's, so both totals
cancel to zero.`

const DRIFT = `\n\nEspero que esto ayude.`
const DRIFT_LONG = `\n\nSi tienes alguna otra duda sobre los pasos, no dudes en preguntar. Espero que esta explicación te sea de ayuda.`

describe('stripForeignTail — clean answers pass through untouched', () => {
  test('a fully English answer is returned unchanged (same string)', () => {
    expect(stripForeignTail(ENGLISH_BODY)).toBe(ENGLISH_BODY)
  })

  test('decimals and units never read as sentence ends to trip on', () => {
    const working = `**Substitute the values.** The mass of water turned to steam is
14% × 0.11 g = 0.0154 g, so the popped kernel has a mass of
0.11 − 0.0154 = 0.0946 g. The steam speed follows from conservation of
momentum: v = (0.0946 × 1.5) ÷ 0.0154 = 9.2 m s⁻¹ downwards.`
    expect(stripForeignTail(working)).toBe(working)
  })

  test('a few accents in English words do not trigger a strip', () => {
    const text = `${ENGLISH_BODY}\n\nThe résumé of the method (naïve but faithful) ends here.`
    expect(stripForeignTail(text)).toBe(text)
  })

  test('short texts are out of scope entirely', () => {
    expect(stripForeignTail('Hola, ¿esto ayuda?')).toBe('Hola, ¿esto ayuda?')
  })
})

describe('stripForeignTail — drifted tails are removed', () => {
  test('the canonical unaccented drift sentence is stripped, body intact', () => {
    const cleaned = stripForeignTail(ENGLISH_BODY + DRIFT)
    expect(cleaned).toBe(ENGLISH_BODY)
  })

  test('a multi-sentence drift run goes in one cut', () => {
    const cleaned = stripForeignTail(ENGLISH_BODY + DRIFT_LONG)
    expect(cleaned).toBe(ENGLISH_BODY)
    expect(cleaned).not.toMatch(/dudes|Espero|explicación/)
  })

  test('inverted marks (¿ ¡) mark the tail as drifted', () => {
    const cleaned = stripForeignTail(ENGLISH_BODY + '\n\n¿Necesitas más ayuda con algún otro paso? ¡Solo dime!')
    expect(cleaned).toBe(ENGLISH_BODY)
  })

  test('drift glued onto the final answer line travels alone', () => {
    const text = ENGLISH_BODY.replace(/\n$/, '') + ' ¡Espero que te sirva!'
    const cleaned = stripForeignTail(text)
    expect(cleaned.endsWith('cancel to zero.')).toBe(true)
    expect(cleaned).not.toMatch(/sirva/)
  })

  test('short Spanish glue after a foreign sentence is absorbed', () => {
    const cleaned = stripForeignTail(ENGLISH_BODY + '\n\n¿Alguna otra duda? Solo dime.')
    expect(cleaned).toBe(ENGLISH_BODY)
  })

  test('the strip works on long answers where the drift rides the last window', () => {
    const filler = 'The working above keeps every intermediate unrounded.\n\n'.repeat(30)
    const cleaned = stripForeignTail(filler + ENGLISH_BODY + DRIFT)
    expect(cleaned.endsWith('cancel to zero.')).toBe(true)
    expect(cleaned).not.toMatch(/ayude/)
  })

  test('a dangling markdown divider left by the cut is dropped', () => {
    const cleaned = stripForeignTail(ENGLISH_BODY + '\n\n---\n\nEspero que esto te ayude.')
    expect(cleaned).toBe(ENGLISH_BODY)
  })
})

describe('stripForeignTail — answers legitimately in another language stay whole', () => {
  test('an answer written throughout in Spanish is never touched', () => {
    const spanish = `${'La velocidad del vapor se calcula por conservación de la cantidad de movimiento. '
      .repeat(12)}
El momento lineal antes del estallido es cero, así que el momento total después
del estallido también tiene que ser cero. Despejando la velocidad del vapor:

$$v = \\frac{0.0000946 \\times 1.5}{0.0000154} = 9.2\\ \\text{m s}^{-1}$$

Espero que esto ayude. Si tienes alguna otra duda, no dudes en preguntar.`
    expect(stripForeignTail(spanish)).toBe(spanish)
  })
})

describe('stripForeignTail — stub protection', () => {
  test('a mostly-drifted answer is not gutted into a stub', () => {
    const drift = `${'Palabras en español sin nada de física. '.repeat(20)}Espero que esto ayude.`
    expect(stripForeignTail(drift)).toBe(drift)
  })
})

describe('TailHoldback — the streaming half of the guard', () => {
  test('emits everything except the holdback immediately, and nothing is lost', () => {
    const emitted: string[] = []
    const guard = new TailHoldback((chunk) => emitted.push(chunk), 100)
    guard.push('A'.repeat(150))
    guard.push('B'.repeat(120))
    const tail = guard.end()
    const total = emitted.join('') + tail
    expect(total).toBe('A'.repeat(150) + 'B'.repeat(120))
    // The final 100 characters waited for the end() cleanup.
    expect(emitted.join('').length).toBe(270 - 100)
    expect(tail.length).toBe(100)
    expect(guard.size).toBe(0)
  })

  test('end() strips a drifted tail the stream already carried', () => {
    const emitted: string[] = []
    const guard = new TailHoldback((chunk) => emitted.push(chunk), 200)
    guard.push(ENGLISH_BODY + DRIFT)
    const tail = guard.end()
    expect((emitted.join('') + tail).endsWith('cancel to zero.')).toBe(true)
    expect(emitted.join('') + tail).not.toMatch(/ayude/)
  })

  test('the production holdback is larger than the inspection window', () => {
    // The route hands end() at most TAIL_GUARD_HOLDBACK characters; the
    // cleaner inspects 600 — the holdback must cover the window.
    expect(TAIL_GUARD_HOLDBACK).toBeGreaterThanOrEqual(600)
  })

  test('a tiny answer rides entirely in the holdback and lands cleaned', () => {
    const emitted: string[] = []
    const guard = new TailHoldback((chunk) => emitted.push(chunk), 900)
    const body = '> A kernel is heated until it pops. Steam is ejected downwards, and the popped kernel moves upwards with an initial speed of 1.5 m s⁻¹. Calculate the speed at which the steam is ejected.'
    guard.push(body + '\n\nEspero que esto ayude.')
    const tail = guard.end()
    expect(emitted).toEqual([])
    expect(tail).toBe(body)
  })
})
