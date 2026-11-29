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
    desc: 'Warm paper & daylight',
    thumb: 'linear-gradient(120deg, #fff4ea 0%, #ffd9c9 100%)',
    swatch: 'linear-gradient(120deg, #fffdf8 49%, #b2553d 51%)',
  },
  {
    id: 'night',
    name: 'Night',
    desc: 'Velvet dusk & lilac',
    thumb: 'linear-gradient(120deg, #17131d 0%, #45355c 100%)',
    swatch: 'linear-gradient(120deg, #30263d 49%, #e0c4eb 51%)',
  },
  {
    id: 'dune',
    name: 'Dune',
    desc: 'Sandstone & amber',
    thumb: 'linear-gradient(120deg, #211c15 0%, #a9822f 100%)',
    swatch: 'linear-gradient(120deg, #2e2820 49%, #ecc79d 51%)',
  },
]
