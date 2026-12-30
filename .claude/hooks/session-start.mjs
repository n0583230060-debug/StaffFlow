// At the start of a session: tells Claude where the project stands.
import fs from 'node:fs'
import path from 'node:path'
import { ROOT, git } from '../../scripts/lib/project.mjs'

const tasks = fs.readFileSync(path.join(ROOT, 'docs/tasks/README.md'), 'utf8')
const rows = [...tasks.matchAll(/^\| ([☐◐☑]) \| \[([^\]]+)\][^|]*\| ([^|]+) \|/gm)]
const done = rows.filter((r) => r[1] === '☑').length
const next = rows.find((r) => r[1] === '◐') ?? rows.find((r) => r[1] === '☐')
const branch = git('branch', '--show-current').out
const dirty = git('status', '--porcelain').out.split('\n').filter(Boolean).length
console.log([
  `מצב הפרויקט: ${done} מתוך ${rows.length} משימות הסתיימו.`,
  next ? `${next[1] === '◐' ? 'משימה פתוחה' : 'המשימה הבאה'}: ${next[2]}, ${next[3].trim()}.` : 'כל המשימות הסתיימו.',
  branch && `ענף: ${branch}${dirty ? `, ${dirty} קבצים שונו ולא נשמרו ב-Git` : ''}.`,
].filter(Boolean).join('\n'))
