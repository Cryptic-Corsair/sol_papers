export type Paper = {
  code: string
  session: string
  unit: string
  href: string
  isNew?: boolean
}

export type Group = { label: string; papers: Paper[] }

// Frozen archive — 17 solved papers, checksums pinned in papers.lock.json.
export const CURRENT_SPEC: Paper[] = [
  { code: 'WPH11/01', session: 'October 2023', unit: 'Mechanics and Materials', href: '/papers/wph11-2023-oct-solved.pdf' },
  { code: 'WPH11/01', session: 'June 2023', unit: 'Mechanics and Materials', href: '/papers/wph11-2023-june-solved.pdf' },
  { code: 'WPH11/01', session: 'June 2020', unit: 'Mechanics and Materials', href: '/papers/wph11-2020-june-solved.pdf', isNew: true },
  { code: 'WPH11/01', session: 'January 2020', unit: 'Mechanics and Materials', href: '/papers/wph11-2020-jan-solved.pdf', isNew: true },
]

export const OLD_SPEC: Paper[] = [
  { code: 'WPH01/01', session: 'June 2019', unit: 'Physics on the Go', href: '/papers/wph01-2019-june-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'January 2019', unit: 'Physics on the Go', href: '/papers/wph01-2019-jan-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'October 2018', unit: 'Physics on the Go', href: '/papers/wph01-2018-oct-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2018', unit: 'Physics on the Go', href: '/papers/wph01-2018-june-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'January 2018', unit: 'Physics on the Go', href: '/papers/wph01-2018-jan-solved.pdf' },
  { code: 'WPH01/01', session: 'October 2017', unit: 'Physics on the Go', href: '/papers/wph01-2017-oct-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2017', unit: 'Physics on the Go', href: '/papers/wph01-2017-june-solved.pdf' },
  { code: 'WPH01/01', session: 'January 2017', unit: 'Physics on the Go', href: '/papers/wph01-2017-jan-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2016', unit: 'Physics on the Go', href: '/papers/wph01-2016-june-solved.pdf' },
  { code: 'WPH01/01', session: 'January 2016', unit: 'Physics on the Go', href: '/papers/wph01-2016-jan-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2015', unit: 'Physics on the Go', href: '/papers/wph01-2015-june-solved.pdf' },
  { code: 'WPH01/01', session: 'January 2015', unit: 'Physics on the Go', href: '/papers/wph01-2015-jan-solved.pdf' },
]

export const GCE_PAPERS: Paper[] = [
  { code: '6PH01/01', session: 'June 2016', unit: 'Physics on the Go', href: '/papers/6ph01-2016-june-solved.pdf' },
]

export const ALL_PAPERS: Paper[] = [...CURRENT_SPEC, ...OLD_SPEC, ...GCE_PAPERS]
