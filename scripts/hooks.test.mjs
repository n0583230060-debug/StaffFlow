// Tests of the project rules and the Claude Code hooks: node --test scripts/hooks.test.mjs
import assert from 'node:assert/strict'
import { execFileSync, spawnSync } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { after, before, test } from 'node:test'
import { fileURLToPath } from 'node:url'
import { scan, validId } from './lib/hygiene.mjs'

const SRC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
let dir
const git = (...a) => execFileSync('git', a, { cwd: dir, encoding: 'utf8' })
const put = (f, s) => { fs.mkdirSync(path.dirname(path.join(dir, f)), { recursive: true }); fs.writeFileSync(path.join(dir, f), s) }
const hook = (name, input) => {
  const r = spawnSync(process.execPath, [path.join(dir, '.claude/hooks', `${name}.mjs`)], { cwd: dir, input: JSON.stringify(input), encoding: 'utf8' })
  assert.equal(r.status, 0, r.stderr)
  try { return JSON.parse(r.stdout) } catch { return r.stdout }
}
const cmd = (command) => hook('guard-commands', { tool_input: { command } }).hookSpecificOutput?.permissionDecision
const file = (f) => hook('guard-files', { tool_input: { file_path: path.join(dir, f) } }).hookSpecificOutput?.permissionDecision

before(() => {
  // a folder name with a space, because Windows user folders often have one
  dir = fs.mkdtempSync(path.join(os.tmpdir(), 'gan kit '))
  for (const p of ['scripts', '.claude', 'docs/tasks', '.gitignore']) fs.cpSync(path.join(SRC, p), path.join(dir, p), { recursive: true })
  fs.rmSync(path.join(dir, '.claude/.state'), { recursive: true, force: true })
  // the copy starts with no task done, so the session-start test does not depend on the real progress
  const tasks = path.join(dir, 'docs/tasks/README.md')
  fs.writeFileSync(tasks, fs.readFileSync(tasks, 'utf8').replace(/^\| [☑◐] \|/gm, '| ☐ |'))
  git('init', '-qb', 'main'); git('config', 'user.email', 'a@b.c'); git('config', 'user.name', 'a')
  put('server/migrations/versions/001_a.py', 'x = 1\n')
  git('add', '.'); git('commit', '-qm', 'start')
})
after(() => fs.rmSync(dir, { recursive: true, force: true }))

test('files', () => {
  assert.equal(file('.env'), 'deny')
  assert.equal(file('server/.env.local'), 'deny')
  assert.equal(file('.env.example'), undefined)
  assert.equal(file('server/migrations/versions/001_a.py'), 'deny')
  assert.equal(file('server/migrations/versions/002_b.py'), undefined)
  assert.equal(file('client/src/core/api/generated/x.ts'), 'deny')
  assert.equal(file('docs/spec/04-schedule-engine.md'), 'ask')
  assert.equal(file('docs/design/README.md'), undefined)
  assert.equal(file('server/app/main.py'), undefined)
})

test('commands', () => {
  for (const c of ['git push --force origin x', 'git push -f', 'git push', 'git push origin main', 'git push origin HEAD:main', 'git add -f .env', 'git commit --no-verify -m "x"', 'npm config set strict-ssl false', 'cat .env', 'Get-Content .\\.env', 'cd server && cat ../.env', '$env:NODE_TLS_REJECT_UNAUTHORIZED=0; npm ci', 'git commit -m "on main"'])
    assert.equal(cmd(c), 'deny', c)
  for (const c of ['git reset --hard', 'git clean -fd', 'docker compose down -v', 'docker volume rm x', 'git checkout -- .', 'git branch -D x'])
    assert.equal(cmd(c), 'ask', c)
  for (const c of ['git status', 'cat .env.example', 'docker compose up -d db', 'docker compose down', 'git switch -c task/1a-01-x', 'node scripts/check.mjs', 'git checkout -b a && git commit -m "x"', 'git fetch origin main', 'rg "git push --force" docs', 'npm run format'])
    assert.equal(cmd(c), undefined, c)
})

test('commit and stop need a current check', () => {
  git('switch', '-qc', 'task/x')
  assert.equal(cmd('git commit -m "docs"'), undefined)
  put('server/app/a.py', 'x = 1\n')
  assert.equal(cmd('git commit -m "x"'), 'deny')
  assert.equal(hook('before-stop', {}).decision, 'block')
  assert.equal(hook('before-stop', { stop_hook_active: true }), '')
  const r = spawnSync(process.execPath, ['scripts/check.mjs'], { cwd: dir, encoding: 'utf8' })
  assert.equal(r.status, 0, r.stdout)
  assert.equal(cmd('git commit -m "text with git push --force inside"'), undefined)
  assert.equal(cmd("git commit -m @'\nno git push --force; cat .env\n'@"), undefined)
  assert.equal(hook('before-stop', {}), '')
  put('server/app/a.py', 'x = 2\n')
  assert.equal(cmd('git commit -m "x"'), 'deny')
  assert.equal(cmd('git push -u origin task/x'), undefined)
})

test('project rules', () => {
  const n = (f, s) => scan(f, s).length
  assert.equal(n('client/src/a.tsx', '<b>שלום</b>'), 1)
  assert.equal(n('client/src/a.tsx', '// שלום\n/* שלום */\nconst u = "https://x.y"'), 0)
  assert.equal(n('client/src/locales/he.json', '"שלום"'), 0)
  assert.equal(n('client/src/a.css', 'a{margin-left:1px;color:#fff;}'), 2)
  assert.equal(n('client/src/core/theme/colors.css', '--bg: #fff;'), 0)
  assert.equal(n('client/src/a.css', 'a{margin-inline-start:1px;color:var(--ink)}'), 0)
  assert.equal(n('server/app/a.py', '"""שלום"""\n# שלום\nx = 1'), 0)
  assert.equal(n('server/app/a.py', 'x = "שלום"\ny = date.today()'), 2)
  assert.equal(n('server/app/infrastructure/clock.py', 'datetime.now(tz)'), 0)
  assert.equal(n('docs/spec/a.md', 'שלום'), 0)
  assert.ok(validId('000000018'))
  assert.equal(n('server/tests/a.py', '"000000018"'), 0)
  assert.equal(n('server/tests/a.py', `"${'1234' + '56782'}"`), 1)
})

test('after edit reports, session start tells the state', () => {
  put('client/src/x.tsx', 'export const a = "שלום"\n')
  assert.match(hook('after-edit', { tool_input: { file_path: path.join(dir, 'client/src/x.tsx') } }).reason, /he\.json/)
  assert.match(hook('session-start', {}), /0 מתוך 41[\s\S]*1a-01[\s\S]*task\/x/)
})
