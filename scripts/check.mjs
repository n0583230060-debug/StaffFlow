// Runs every automatic check that exists so far. `--all` adds the browser tests.
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { scan } from './lib/hygiene.mjs'
import { ROOT, codeFiles, saveCheck } from './lib/project.mjs'

const all = process.argv.includes('--all')
const has = (p) => fs.existsSync(path.join(ROOT, p))
const failed = []

function run(name, command, cwd) {
  process.stdout.write(`\n== ${name}\n`)
  // the commands are fixed text, so a shell is safe here. Windows needs it for npm
  const r = spawnSync(command, { cwd: path.join(ROOT, cwd), stdio: 'inherit', shell: true })
  if (r.status !== 0) failed.push(name)
}

process.stdout.write('== project rules\n')
let problems = 0
for (const f of codeFiles())
  for (const p of scan(f, fs.readFileSync(path.join(ROOT, f), 'utf8'))) {
    problems++
    console.log(`${f}:${p.line}  ${p.message}`)
  }
if (problems) failed.push('project rules')

if (all) run('hooks', 'node --test scripts/hooks.test.mjs', '.')
if (has('server/pyproject.toml')) {
  run('server: ruff', 'uv run ruff check .', 'server')
  run('server: format', 'uv run ruff format --check .', 'server')
  run('server: types', 'uv run mypy app', 'server')
  run('server: tests', 'uv run pytest -q', 'server')
}
if (has('client/package.json')) {
  const scripts = JSON.parse(fs.readFileSync(path.join(ROOT, 'client/package.json'), 'utf8')).scripts ?? {}
  for (const s of ['lint', 'typecheck', 'format:check', 'test', ...(all ? ['e2e'] : [])])
    if (scripts[s]) run(`client: ${s}`, `npm run ${s}`, 'client')
    else if (s !== 'e2e') failed.push(`client: script "${s}" is missing in package.json`)
}

if (failed.length) {
  console.log(`\nFAILED: ${failed.join(', ')}`)
  process.exit(1)
}
saveCheck()
console.log('\nAll checks passed')
