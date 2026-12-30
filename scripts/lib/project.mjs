// Small helpers shared by check.mjs and the Claude Code hooks.
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..')
const STATE = path.join(ROOT, '.claude', '.state', 'last-check.json')

export function git(...args) {
  const r = spawnSync('git', ['-c', 'core.quotepath=false', ...args], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 << 20 })
  return { ok: r.status === 0, out: (r.stdout ?? '').trim() }
}

/** Path relative to the project, always with forward slashes. Null when it is outside the project. */
export function relative(file) {
  if (!file) return null
  const abs = path.resolve(ROOT, file)
  const rel = path.relative(ROOT, abs).replaceAll('\\', '/')
  return rel === '' || rel.startsWith('../') || path.isAbsolute(rel) ? null : rel
}

export function codeFiles() {
  return git('ls-files', '-co', '--exclude-standard', '--', 'server', 'client', 'scripts').out
    .split('\n').filter((f) => f && fs.existsSync(path.join(ROOT, f)))
}

/** Changes whenever any file of the code changes. */
export function fingerprint() {
  const h = createHash('sha256')
  for (const f of codeFiles().sort()) h.update(f).update('\0').update(fs.readFileSync(path.join(ROOT, f))).update('\0')
  return h.digest('hex')
}

export function saveCheck() {
  fs.mkdirSync(path.dirname(STATE), { recursive: true })
  fs.writeFileSync(STATE, JSON.stringify({ fingerprint: fingerprint(), at: new Date().toISOString() }))
}

export function checkIsCurrent() {
  try { return JSON.parse(fs.readFileSync(STATE, 'utf8')).fingerprint === fingerprint() } catch { return false }
}

export async function readInput() {
  let s = ''
  process.stdin.setEncoding('utf8')
  for await (const c of process.stdin) s += c
  return JSON.parse(s.replace(/^\uFEFF/, '') || '{}')
}
