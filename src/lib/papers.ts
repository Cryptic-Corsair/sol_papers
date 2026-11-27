export type Paper = {
  code: string
  session: string
  href: string
  pages: number
  marks: number
}

export type UnitColor = 'coral' | 'green' | 'violet' | 'amber'

export type Unit = {
  index: string
  code: string
  name: string
  color: UnitColor
  papers: Paper[]
}

// Frozen archive. 20 solved papers, checksums pinned in papers.lock.json.
// Page counts and total marks extracted from the papers themselves (cover page).
export const UNITS: Unit[] = [
  {
    index: '01',
    code: 'WPH11',
    name: 'Mechanics & Materials',
    color: 'coral',
    papers: [
      { code: 'WPH11/01', session: 'October 2023', href: '/papers/wph11-2023-oct-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH11/01', session: 'June 2023', href: '/papers/wph11-2023-june-solved.pdf', pages: 28, marks: 80 },
      { code: 'WPH11/01', session: 'June 2020', href: '/papers/wph11-2020-june-solved.pdf', pages: 28, marks: 80 },
      { code: 'WPH11/01', session: 'January 2020', href: '/papers/wph11-2020-jan-solved.pdf', pages: 24, marks: 80 },
    ],
  },
  {
    index: '02',
    code: 'WPH12',
    name: 'Physics at Work',
    color: 'amber',
    papers: [
      { code: 'WPH12/01', session: 'January 2020', href: '/papers/wph12-2020-jan-solved.pdf', pages: 24, marks: 80 },
    ],
  },
  {
    index: '03',
    code: 'WPH01',
    name: 'Physics on the Go',
    color: 'green',
    papers: [
      { code: 'WPH01/01', session: 'June 2019', href: '/papers/wph01-2019-june-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'January 2019', href: '/papers/wph01-2019-jan-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'October 2018', href: '/papers/wph01-2018-oct-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'June 2018', href: '/papers/wph01-2018-june-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'January 2018', href: '/papers/wph01-2018-jan-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'October 2017', href: '/papers/wph01-2017-oct-solved.pdf', pages: 28, marks: 80 },
      { code: 'WPH01/01', session: 'June 2017', href: '/papers/wph01-2017-june-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'January 2017', href: '/papers/wph01-2017-jan-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'June 2016', href: '/papers/wph01-2016-june-solved.pdf', pages: 28, marks: 80 },
      { code: 'WPH01/01', session: 'January 2016', href: '/papers/wph01-2016-jan-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'June 2015', href: '/papers/wph01-2015-june-solved.pdf', pages: 28, marks: 80 },
      { code: 'WPH01/01', session: 'January 2015', href: '/papers/wph01-2015-jan-solved.pdf', pages: 24, marks: 80 },
      { code: 'WPH01/01', session: 'January 2014', href: '/papers/wph01-2014-jan-solved.pdf', pages: 32, marks: 80 },
      { code: 'WPH01/01', session: 'June 2014', href: '/papers/wph01-2014-june-solved.pdf', pages: 28, marks: 80 },
    ],
  },
  {
    index: '04',
    code: '6PH01',
    name: 'Physics on the Go · GCE',
    color: 'violet',
    papers: [
      { code: '6PH01/01', session: 'June 2016', href: '/papers/6ph01-2016-june-solved.pdf', pages: 24, marks: 80 },
    ],
  },
]

export const ALL_PAPERS: Array<Paper & { unit: Unit }> = UNITS.flatMap((unit) =>
  unit.papers.map((p) => ({ ...p, unit })),
)

export const TOTAL_PAPERS = ALL_PAPERS.length
