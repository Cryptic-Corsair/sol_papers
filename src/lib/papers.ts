import papersLock from '../../papers.lock.json'
import qpLock from '../../qp.lock.json'
import msLock from '../../ms.lock.json'

export type Paper = {
  code: string
  session: string
  href: string
  // Frozen blank question paper (public/qp, checksums in qp.lock.json).
  // Present for every paper whose unsolved counterpart ships; the reader
  // offers the solved/blank toggle only when this is set.
  qp?: string
  // Frozen official mark scheme (public/ms, checksums in ms.lock.json).
  // Present for every paper whose Edexcel-published mark scheme ships; the
  // reader offers the mark scheme view only when this is set.
  ms?: string
  pages: number
  marks: number
}

export type UnitColor = 'coral' | 'green' | 'violet' | 'amber'

// One specification family inside a unit. Every unit gets its own slider
// capsule that switches between its variants.
export type Variant = {
  id: string
  code: string
  spec: string
  title: string
  unitName: string
  color: UnitColor
  papers: Paper[]
}

export type Unit = {
  index: string
  name: string
  variants: Variant[]
}

// Frozen archive. 39 solved papers, checksums pinned in papers.lock.json.
// Page counts and total marks extracted from the papers themselves (cover page).
export const UNITS: Unit[] = [
  {
    index: '01',
    name: 'Mechanics & Materials',
    variants: [
      {
        id: 'new-spec',
        code: 'WPH11',
        spec: 'New spec',
        title: 'International A Level · current specification',
        unitName: 'Mechanics & Materials',
        color: 'coral',
        papers: [
          { code: 'WPH11/01', session: 'October 2023', href: '/papers/wph11-2023-oct-solved.pdf', qp: '/qp/wph11-2023-oct-qp.pdf', ms: '/ms/wph11-2023-oct-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH11/01', session: 'June 2023', href: '/papers/wph11-2023-june-solved.pdf', qp: '/qp/wph11-2023-june-qp.pdf', ms: '/ms/wph11-2023-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'January 2023', href: '/papers/wph11-2023-jan-solved.pdf', qp: '/qp/wph11-2023-jan-qp.pdf', ms: '/ms/wph11-2023-jan-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'October 2022', href: '/papers/wph11-2022-oct-solved.pdf', qp: '/qp/wph11-2022-oct-qp.pdf', ms: '/ms/wph11-2022-oct-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'June 2022', href: '/papers/wph11-2022-june-solved.pdf', qp: '/qp/wph11-2022-june-qp.pdf', ms: '/ms/wph11-2022-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'January 2022', href: '/papers/wph11-2022-jan-solved.pdf', qp: '/qp/wph11-2022-jan-qp.pdf', ms: '/ms/wph11-2022-jan-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'June 2021', href: '/papers/wph11-2021-june-solved.pdf', qp: '/qp/wph11-2021-june-qp.pdf', ms: '/ms/wph11-2021-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'January 2021', href: '/papers/wph11-2021-jan-solved.pdf', qp: '/qp/wph11-2021-jan-qp.pdf', ms: '/ms/wph11-2021-jan-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'June 2020', href: '/papers/wph11-2020-june-solved.pdf', qp: '/qp/wph11-2020-june-qp.pdf', ms: '/ms/wph11-2020-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH11/01', session: 'January 2020', href: '/papers/wph11-2020-jan-solved.pdf', qp: '/qp/wph11-2020-jan-qp.pdf', ms: '/ms/wph11-2020-jan-ms.pdf', pages: 24, marks: 80 },
        ],
      },
      {
        id: 'old-spec',
        code: 'WPH01',
        spec: 'Old spec',
        title: 'International A Level · legacy specification',
        unitName: 'Physics on the Go',
        color: 'green',
        papers: [
          { code: 'WPH01/01', session: 'June 2019', href: '/papers/wph01-2019-june-solved.pdf', qp: '/qp/wph01-2019-june-qp.pdf', ms: '/ms/wph01-2019-june-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'January 2019', href: '/papers/wph01-2019-jan-solved.pdf', qp: '/qp/wph01-2019-jan-qp.pdf', ms: '/ms/wph01-2019-jan-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'October 2018', href: '/papers/wph01-2018-oct-solved.pdf', qp: '/qp/wph01-2018-oct-qp.pdf', ms: '/ms/wph01-2018-oct-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'June 2018', href: '/papers/wph01-2018-june-solved.pdf', qp: '/qp/wph01-2018-june-qp.pdf', ms: '/ms/wph01-2018-june-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'January 2018', href: '/papers/wph01-2018-jan-solved.pdf', qp: '/qp/wph01-2018-jan-qp.pdf', ms: '/ms/wph01-2018-jan-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'October 2017', href: '/papers/wph01-2017-oct-solved.pdf', qp: '/qp/wph01-2017-oct-qp.pdf', ms: '/ms/wph01-2017-oct-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH01/01', session: 'June 2017', href: '/papers/wph01-2017-june-solved.pdf', qp: '/qp/wph01-2017-june-qp.pdf', ms: '/ms/wph01-2017-june-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'January 2017', href: '/papers/wph01-2017-jan-solved.pdf', qp: '/qp/wph01-2017-jan-qp.pdf', ms: '/ms/wph01-2017-jan-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'June 2016', href: '/papers/wph01-2016-june-solved.pdf', qp: '/qp/wph01-2016-june-qp.pdf', ms: '/ms/wph01-2016-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH01/01', session: 'January 2016', href: '/papers/wph01-2016-jan-solved.pdf', qp: '/qp/wph01-2016-jan-qp.pdf', ms: '/ms/wph01-2016-jan-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'June 2015', href: '/papers/wph01-2015-june-solved.pdf', qp: '/qp/wph01-2015-june-qp.pdf', ms: '/ms/wph01-2015-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH01/01', session: 'January 2015', href: '/papers/wph01-2015-jan-solved.pdf', qp: '/qp/wph01-2015-jan-qp.pdf', ms: '/ms/wph01-2015-jan-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH01/01', session: 'June 2014', href: '/papers/wph01-2014-june-solved.pdf', qp: '/qp/wph01-2014-june-qp.pdf', ms: '/ms/wph01-2014-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH01/01', session: 'January 2014', href: '/papers/wph01-2014-jan-solved.pdf', qp: '/qp/wph01-2014-jan-qp.pdf', ms: '/ms/wph01-2014-jan-ms.pdf', pages: 27, marks: 80 },
        ],
      },
      {
        id: 'gce',
        code: '6PH01',
        spec: 'GCE',
        title: 'GCE A Level · legacy specification',
        unitName: 'Physics on the Go',
        color: 'violet',
        papers: [
          { code: '6PH01/01', session: 'June 2016', href: '/papers/6ph01-2016-june-solved.pdf', qp: '/qp/6ph01-2016-june-qp.pdf', ms: '/ms/6ph01-2016-june-ms.pdf', pages: 24, marks: 80 },
          { code: '6PH01/01', session: 'January 2011', href: '/papers/6ph01-2011-jan-solved.pdf', qp: '/qp/6ph01-2011-jan-qp.pdf', ms: '/ms/6ph01-2011-jan-ms.pdf', pages: 24, marks: 80 },
        ],
      },
    ],
  },
  {
    index: '02',
    name: 'Physics at Work',
    variants: [
      {
        id: 'ial',
        code: 'WPH12',
        spec: 'IAL',
        title: 'International A Level · current specification',
        unitName: 'Waves and Electricity',
        color: 'amber',
        papers: [
          { code: 'WPH12/01', session: 'June 2021', href: '/papers/wph12-2021-jun-solved.pdf', qp: '/qp/wph12-2021-jun-qp.pdf', ms: '/ms/wph12-2021-jun-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH12/01', session: 'January 2021', href: '/papers/wph12-2021-jan-solved.pdf', qp: '/qp/wph12-2021-jan-qp.pdf', ms: '/ms/wph12-2021-jan-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH12/01', session: 'June 2020', href: '/papers/wph12-2020-june-solved.pdf', qp: '/qp/wph12-2020-june-qp.pdf', ms: '/ms/wph12-2020-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH12/01', session: 'January 2020', href: '/papers/wph12-2020-jan-solved.pdf', qp: '/qp/wph12-2020-jan-qp.pdf', ms: '/ms/wph12-2020-jan-ms.pdf', pages: 24, marks: 80 },
        ],
      },
      {
        id: 'old-spec',
        code: 'WPH02',
        spec: 'Old spec',
        title: 'International A Level · legacy specification',
        unitName: 'Physics at Work',
        color: 'green',
        papers: [
          { code: 'WPH02/01', session: 'June 2019', href: '/papers/wph02-2019-june-solved.pdf', qp: '/qp/wph02-2019-june-qp.pdf', ms: '/ms/wph02-2019-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH02/01', session: 'June 2018', href: '/papers/wph02-2018-june-solved.pdf', qp: '/qp/wph02-2018-june-qp.pdf', ms: '/ms/wph02-2018-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH02/01', session: 'January 2018', href: '/papers/wph02-2018-jan-solved.pdf', qp: '/qp/wph02-2018-jan-qp.pdf', ms: '/ms/wph02-2018-jan-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH02/01', session: 'June 2017', href: '/papers/wph02-2017-june-solved.pdf', qp: '/qp/wph02-2017-june-qp.pdf', ms: '/ms/wph02-2017-june-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH02/01', session: 'January 2017', href: '/papers/wph02-2017-jan-solved.pdf', qp: '/qp/wph02-2017-jan-qp.pdf', ms: '/ms/wph02-2017-jan-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH02/01', session: 'June 2016', href: '/papers/wph02-2016-june-solved.pdf', qp: '/qp/wph02-2016-june-qp.pdf', ms: '/ms/wph02-2016-june-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH02/01', session: 'January 2016', href: '/papers/wph02-2016-jan-solved.pdf', qp: '/qp/wph02-2016-jan-qp.pdf', ms: '/ms/wph02-2016-jan-ms.pdf', pages: 24, marks: 80 },
          { code: 'WPH02/01', session: 'June 2015', href: '/papers/wph02-2015-june-solved.pdf', qp: '/qp/wph02-2015-june-qp.pdf', ms: '/ms/wph02-2015-june-ms.pdf', pages: 28, marks: 80 },
          { code: 'WPH02/01', session: 'January 2015', href: '/papers/wph02-2015-jan-solved.pdf', qp: '/qp/wph02-2015-jan-qp.pdf', ms: '/ms/wph02-2015-jan-ms.pdf', pages: 24, marks: 80 },
        ],
      },
    ],
  },
]

export const ALL_PAPERS: Array<Paper & { unit: Unit; variant: Variant }> = UNITS.flatMap(
  (unit) =>
    unit.variants.flatMap((variant) =>
      variant.papers.map((p) => ({ ...p, unit, variant })),
    ),
)

export const TOTAL_PAPERS = ALL_PAPERS.length

// Cache busting for the frozen archive. /public PDFs are served with
// `Cache-Control: immutable`, so a rebuilt paper at the same URL would
// keep every browser on its stale cached copy forever. Tag each reader
// URL with the first twelve hex digits of the frozen checksum instead —
// new ink, new URL, no server-side machinery.
const PAPER_VERSIONS = new Map<string, string>()
for (const entry of papersLock.papers) {
  PAPER_VERSIONS.set(`/papers/${entry.file}`, entry.sha256.slice(0, 12))
}
for (const entry of qpLock.papers) {
  PAPER_VERSIONS.set(`/qp/${entry.file}`, entry.sha256.slice(0, 12))
}
for (const entry of msLock.papers) {
  PAPER_VERSIONS.set(`/ms/${entry.file}`, entry.sha256.slice(0, 12))
}

export function versionedPaperUrl(href: string): string {
  const v = PAPER_VERSIONS.get(href)
  return v ? `${href}?v=${v}` : href
}
