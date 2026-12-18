/*
 * The geometry-aware page-text joiner (src/lib/assistant/pdftext.ts).
 *
 * The fixtures mirror the real PDFs: the handwritten solved paper sets
 * every glyph as its own item with real spaces as separate items and
 * powers on a raised baseline; the older papers build stacked fractions
 * from raised and lowered rows; the question papers bullet lists with a
 * tall "•" box beside 12-unit text; one paper carries a diagonal
 * "DRAFT exemplar" watermark at ten times body height.
 */

import { describe, expect, test } from 'bun:test'

import { joinPageText, piecesFromItems } from '../src/lib/assistant/pdftext'

interface RawItem {
  str: string
  transform: [number, number, number, number, number, number]
  width: number
  height: number
}

/** Build a pdf.js-shaped item; x = transform[4], y = transform[5]. */
function item(str: string, x: number, y: number, w: number, h: number): RawItem {
  return { str, transform: [1, 0, 0, 1, x, y], width: w, height: h }
}

describe('piecesFromItems', () => {
  test('keeps space items, drops empty EOL markers', () => {
    const pieces = piecesFromItems([item('a', 0, 10, 5, 10), item('', 5, 10, 0, 0), item(' ', 5, 10, 2, 0)])
    expect(pieces).toHaveLength(2)
    expect(pieces[1].str).toBe(' ')
  })
})

describe('letter-spaced handwriting (the Jan 2020 solved paper)', () => {
  // "The 83 ms is the time" — every glyph its own item, words separated
  // by real space items (w>0, h=0); letter gaps are zero.
  const word = (target: RawItem[], letters: string, x: number, y: number): number => {
    let cursor = x
    for (const ch of letters) {
      target.push(item(ch, cursor, y, 7, 17.5))
      cursor += 7
    }
    return cursor
  }
  const glyphs: RawItem[] = []
  let end = word(glyphs, 'The', 73.3, 389.2)
  glyphs.push(item(' ', end, 389.2, 6.1, 0))
  end = word(glyphs, '83', end + 6.1, 389.2)
  glyphs.push(item(' ', end, 389.2, 6.1, 0))
  end = word(glyphs, 'ms', end + 6.1, 389.2)
  glyphs.push(item(' ', end, 389.2, 6.1, 0))
  end = word(glyphs, 'is', end + 6.1, 389.2)
  glyphs.push(item(' ', end, 389.2, 6.1, 0))
  end = word(glyphs, 'the', end + 6.1, 389.2)
  glyphs.push(item(' ', end, 389.2, 6.1, 0))
  word(glyphs, 'time', end + 6.1, 389.2)

  test('collapses letter spacing into words, keeps word spacing', () => {
    expect(joinPageText(glyphs)).toBe('The 83 ms is the time')
  })

  test('a raised smaller digit becomes a power ("h = ½ g t^2")', () => {
    const line: RawItem[] = []
    let cursor = word(line, 'h', 73.3, 361)
    line.push(item(' ', cursor, 361, 6.1, 0))
    cursor = word(line, '=', cursor + 6.1, 361)
    line.push(item(' ', cursor, 361, 6.1, 0))
    line.push(item('½', cursor + 6.1, 361, 10.3, 17.5))
    line.push(item(' ', cursor + 16.4, 361, 6.1, 0))
    cursor = word(line, 'g', cursor + 22.5, 361)
    line.push(item(' ', cursor, 361, 6.1, 0))
    cursor = word(line, 't', cursor + 6.1, 361)
    line.push(item('2', cursor, 367.6, 5.1, 11))
    expect(joinPageText(line)).toBe('h = ½ g t^2')
  })

  test('a kerned decimal re-joins its digits ("0.0338")', () => {
    const line = [item('0', 253.4, 361, 7.8, 17.5), item('.', 261.3, 361, 3.7, 17.5), item('0', 265, 361, 7.8, 17.5), item('33', 272.8, 361, 15.7, 17.5), item('8', 288.5, 361, 7.6, 17.5), item(' ', 296.1, 361, 6.1, 0), item('m', 302.2, 361, 11.9, 17.5)]
    expect(joinPageText(line)).toBe('0.0338 m')
  })

  test('a late-emitted raised group lands at its own x position', () => {
    // pdf.js emits "(0.083)" then the whole "= 0.0338 m" run, and the
    // raised "2" only afterwards — it must still sit on "(0.083)".
    const line: RawItem[] = [
      item('(', 179, 361, 5.8, 17.5),
      item('0', 184.8, 361, 7.8, 17.5),
      item('.', 192.6, 361, 3.7, 17.5),
      item('0', 196.4, 361, 7.8, 17.5),
      item('8', 204.2, 361, 7.6, 17.5),
      item('3', 211.8, 361, 7.8, 17.5),
      item(')', 219.6, 361, 6.4, 17.5),
      item('=', 237.3, 361, 10, 17.5),
      item('2', 226, 367.6, 5.1, 11),
    ]
    expect(joinPageText(line)).toBe('(0.083)^2 =')
  })
})

describe('stacked fractions (the older solved papers)', () => {
  // "t^2 = (2 × 0.910)/(9.81)" — numerator row raised, denominator row
  // lowered, both x-overlapping around the main-line text.
  const line: RawItem[] = [
    item('t', 67.3, 451.1, 3.6, 10),
    item('2', 70.9, 454.7, 4, 7),
    item('=', 78.1, 451.1, 7.7, 10),
    item('2', 89.9, 455, 4, 7),
    item('×', 93.8, 455, 6.2, 7),
    item('0', 100.1, 455, 4, 7),
    item('.', 104, 455, 2.4, 7),
    item('910', 106.4, 455, 11.9, 7),
    item('9', 96.9, 447.6, 4, 7),
    item('.', 100.9, 447.6, 2.4, 7),
    item('81', 103.3, 447.6, 7.9, 7),
    item('= 0', 122.3, 451.1, 15.5, 10),
    item('.', 137.8, 451.1, 2.8, 10),
    item('1855', 140.5, 451.1, 19.9, 10),
  ]

  test('pairs the rows into one readable fraction', () => {
    const text = joinPageText(line)
    expect(text).toContain('t^2')
    expect(text).toContain('(2×0.910)/(9.81)')
    expect(text).toContain('0.1855')
  })

  test('a raised row with no lowered partner is a power hugging its base', () => {
    const text = joinPageText([
      item('v', 100, 300, 5, 10),
      item('2', 105, 303, 4, 7),
    ])
    expect(text).toBe('v^2')
  })
})

describe('ruled answer lines (the dotted leaders)', () => {
  test('a run of dots collapses to one ellipsis', () => {
    const text = joinPageText([
      item('Maximum height =', 100, 330, 93, 12),
      item('.'.repeat(250), 400, 330, 250, 6),
    ])
    expect(text).toBe('Maximum height = …')
  })
})

describe('bullets and small print (the question papers)', () => {
  const page: RawItem[] = [
    item('•', 130.3, 465.6, 8.8, 28),
    item('Use', 145.3, 468.6, 18.1, 12),
    item('black', 166.1, 468.6, 28.5, 12),
    item('ink or', 197.2, 468.6, 27.8, 12),
    item('black', 227.7, 468.6, 28.5, 12),
    item('ball-point pen.', 258.8, 468.6, 72.1, 12),
    item('•', 130.3, 450.6, 8.8, 28),
    item('Fill in the boxes', 145.3, 453.6, 82.6, 12),
    item('at the top of this page with your name,', 230.6, 453.6, 190.9, 12),
    item('centre number and candidate number.', 145.3, 438.6, 189.4, 12),
  ]

  test('the tall bullet box neither shrinks words nor glues the next row', () => {
    const text = joinPageText(page)
    expect(text).toContain('• Use black ink or black ball-point pen.')
    expect(text).toContain('Fill in the boxes at the top of this page with your name,')
    // The second small-print row stays its own line — never a fake
    // fraction of the two rows.
    expect(text).toContain('centre number and candidate number.')
    expect(text).not.toContain('(')
  })
})

describe('reverse-ordered rows (mark-scheme generators)', () => {
  test('items emitted right-to-left still read left-to-right', () => {
    const text = joinPageText([
      item('range)', 334.1, 317.7, 27.5, 11),
      item('the', 318.2, 317.7, 13.3, 11),
      item('half', 297.5, 317.7, 16.5, 11),
      item('(using', 267.5, 317.7, 27.4, 11),
      item('t', 253.6, 317.7, 3.1, 11),
    ])
    expect(text).toBe('t (using half the range)')
  })
})

describe('watermarks and stamps', () => {
  test('diagonal lettering at many times body height is dropped', () => {
    // A realistic page: hundreds of body items, a few watermark ones — the
    // median glyph height is the body's, so the stamp clears the ratio.
    const page: RawItem[] = [item('DRAFT', 43.1, 164.5, 393.4, 120), item('e', 68.6, 163.6, 53.3, 120), item('xemplar', 106, 201.6, 393.2, 120)]
    let cursor = 70.9
    for (const w of ['Question', '1', 'asks', 'about', 'a', 'popped', 'kernel']) {
      page.push(item(w, cursor, 700, w.length * 6, 12))
      cursor += w.length * 6 + 4
    }
    const text = joinPageText(page)
    expect(text).toContain('Question 1 asks about a popped kernel')
    expect(text).not.toContain('exemplar')
    expect(text).not.toContain('DRAFT')
  })
})
