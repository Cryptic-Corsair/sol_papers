export type ThemeId = 'light' | 'night' | 'dune'

export const THEMES: Array<{
  id: ThemeId
  name: string
  desc: string
  thumb: string
  swatch: string
}> = [
  {
    id: 'light',
    name: 'Light',
    desc: 'Soft ivory & terracotta',
    thumb: 'linear-gradient(120deg, #f5f2ed 0%, #c96d5b 100%)',
    swatch: 'linear-gradient(120deg, #fffdfa 49%, #a85e45 51%)',
  },
  {
    id: 'night',
    name: 'Night',
    desc: 'Graphite & soft lilac',
    thumb: 'linear-gradient(120deg, #15171b 0%, #5d4c70 100%)',
    swatch: 'linear-gradient(120deg, #202329 49%, #c5a8e8 51%)',
  },
  {
    id: 'dune',
    name: 'Dune',
    desc: 'Deep earth & sandstone',
    thumb: 'linear-gradient(120deg, #201e19 0%, #9a7950 100%)',
    swatch: 'linear-gradient(120deg, #2b2922 49%, #d6b17a 51%)',
  },
]
