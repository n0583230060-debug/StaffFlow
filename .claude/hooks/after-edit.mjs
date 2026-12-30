// After a file is written: formats it, and reports a broken project rule while it is still easy to fix.
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { scan } from '../../scripts/lib/hygiene.mjs'
import { ROOT, readInput, relative } from '../../scripts/lib/project.mjs'

const input = await readInput()
const file = relative(input.tool_input?.file_path)
const abs = file && path.join(ROOT, file)

if (file && fs.existsSync(abs)) {
  const first = (...p) => p.map((x) => path.join(ROOT, x)).find((x) => fs.existsSync(x))
  if (/^server\/.*\.py$/.test(file)) {
    const ruff = first('server/.venv/Scripts/ruff.exe', 'server/.venv/bin/ruff')
    if (ruff) spawnSync(ruff, ['format', '--quiet', abs], { cwd: path.join(ROOT, 'server') })
  } else if (/^client\/.*\.(ts|tsx|css|json)$/.test(file) && !file.includes('/generated/')) {
    const prettier = first('client/node_modules/prettier/bin/prettier.cjs')
    if (prettier) spawnSync(process.execPath, [prettier, '--write', '--log-level', 'silent', abs], { cwd: path.join(ROOT, 'client') })
  }
  const found = scan(file, fs.readFileSync(abs, 'utf8'))
  if (found.length)
    console.log(JSON.stringify({
      decision: 'block',
      reason: `הקובץ נשמר, אבל יש בו הפרה של כללי הפרויקט. תקן:\n${found.slice(0, 12).map((p) => `${file}:${p.line}  ${p.message}`).join('\n')}`,
    }))
}
