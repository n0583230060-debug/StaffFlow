// Task 1a-03, and spec 11 and 10.5: no color, no Hebrew text and no left/right inside a component,
// and the icons are the drawings of the approved design
import fs from 'node:fs'
import path from 'node:path'
import { scan } from '../../../../scripts/lib/hygiene.mjs'
import icons from './icons.json'

const CLIENT = path.resolve(__dirname, '../../..')
const DIRS = ['src/shared', 'src/features', 'src/core']

function files(): string[] {
  const out: string[] = []
  const walk = (dir: string) => {
    for (const e of fs.readdirSync(path.join(CLIENT, dir), { withFileTypes: true })) {
      const rel = `${dir}/${e.name}`
      if (e.isDirectory()) walk(rel)
      else if (/\.(tsx?|css)$/.test(e.name) && !/\.test\./.test(e.name)) out.push(rel)
    }
  }
  DIRS.forEach(walk)
  return out
}

const theme = (f: string) => f.startsWith('src/core/theme/')
const read = (f: string) => fs.readFileSync(path.join(CLIENT, f), 'utf8')
const code = (text: string) =>
  text.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`])\/\/.*$/gm, '$1')

test('the project rules find no color, Hebrew or left/right in the client code', () => {
  const problems = files().flatMap((f) =>
    scan(`client/${f}`, read(f)).map((p) => `${f}:${p.line} ${p.message}`),
  )
  expect(problems).toEqual([])
})

test('no color function or color name outside the design variables', () => {
  const color = /\b(rgba?|hsla?|oklch|color-mix)\(|:\s*(white|black|red|gray|grey)\b/
  const bad = files()
    .filter((f) => !theme(f))
    .filter((f) =>
      code(read(f))
        .split('\n')
        .some((l) => color.test(l)),
    )
  expect(bad).toEqual([])
})

test('no physical left or right in the CSS: only start and end', () => {
  const physical =
    /(^|[\s;{])(left|right)\s*:|(margin|padding|border|inset)-(left|right)\b|float:\s*(left|right)/
  const bad = files()
    .filter((f) => f.endsWith('.css'))
    .filter((f) =>
      code(read(f))
        .split('\n')
        .some((l) => physical.test(l)),
    )
  expect(bad).toEqual([])
})

test('the icons are the same as the drawings of the design', () => {
  const design = JSON.parse(fs.readFileSync(path.join(CLIENT, '../docs/design/icons.json'), 'utf8'))
  expect(icons).toEqual(design)
})

test('every icon name in the design screens has a drawing', () => {
  const dir = path.join(CLIENT, '../docs/design')
  const html = ['screens', 'shared'].flatMap((d) =>
    fs.readdirSync(path.join(dir, d)).map((f) => fs.readFileSync(path.join(dir, d, f), 'utf8')),
  )
  const names = new Set(
    html.flatMap((h) => [...h.matchAll(/<icon name="([a-z0-9-]+)"/g)].map((m) => m[1])),
  )
  const missing = [...names].filter((n) => n && !(n in icons.paths))
  expect(missing).toEqual([])
})
