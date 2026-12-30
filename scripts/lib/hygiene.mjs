// One place for the project's text rules. Used by the hook after every edit, and by check.mjs.
import path from 'node:path'

const HEB = /[\u05D0-\u05EA]/
const blank = (s) => s.replace(/[^\n]/g, ' ')

function stripComments(file, text) {
  if (file.endsWith('.py')) {
    return text
      .replace(/("""|''')[\s\S]*?\1/g, blank)
      .replace(/(^|\s)#.*$/gm, blank)
  }
  return text
    .replace(/\/\*[\s\S]*?\*\//g, blank)
    .replace(/(^|[^:"'`])\/\/.*$/gm, (m, a) => a + blank(m.slice(a.length)))
}

export function validId(d) {
  let sum = 0
  for (let i = 0; i < 9; i++) {
    const n = Number(d[i]) * (i % 2 ? 2 : 1)
    sum += n > 9 ? n - 9 : n
  }
  return sum % 10 === 0
}

const SECRET = /-----BEGIN [A-Z ]*PRIVATE KEY-----|\bghp_[A-Za-z0-9]{30,}|\bgithub_pat_\w{30,}|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9_-]{30,}/

/** Returns [{line, message}] for one file. `file` is relative to the project, with forward slashes. */
export function scan(file, text) {
  if (!/^(server|client|docker|scripts)\//.test(file)) return []
  if (/node_modules|\.venv|\/generated\/|lock(\.json|\.yaml)?$|\.(png|jpg|woff2|xlsx|pdf)$/.test(file)) return []
  const out = []
  const code = stripComments(file, text)
  const each = (src, re, message, skip) =>
    src.split('\n').forEach((l, i) => {
      if (re.test(l) && !(skip && skip(l))) out.push({ line: i + 1, message })
    })
  const test = /(^|\/)(tests?|e2e)\/|\.test\.|\.spec\./.test(file)

  each(text, SECRET, 'נראה כמו מפתח או סיסמה. סודות נמצאים רק ב-.env')
  text.split('\n').forEach((l, i) => {
    for (const m of l.matchAll(/(?<!\d)\d{9}(?!\d)/g))
      if (validId(m[0]) && !m[0].startsWith('0000'))
        out.push({ line: i + 1, message: `${m[0]} היא ת.ז תקינה. משתמשים רק במספרים מומצאים שמתחילים ב-0000` })
  })

  if (/^client\/src\/.*\.(ts|tsx)$/.test(file) && !test && !file.includes('/locales/')) {
    each(code, HEB, 'טקסט בעברית בתוך הקוד. מעבירים ל-he.json')
    if (!file.includes('/core/api/')) each(code, /\bfetch\(|\baxios\b/, 'קריאה ישירה לשרת. משתמשים בקוד שנוצר מ-OpenAPI')
  }
  if (/^client\/src\/.*\.(ts|tsx|css)$/.test(file) && !test) {
    each(code, /\b(margin|padding|border)-(left|right)\b|\b(margin|padding|border)(Left|Right)\b|text-align:\s*(left|right)\b|textAlign:\s*['"](left|right)/, 'CSS עם ימין או שמאל. משתמשים במאפיינים לוגיים, למשל margin-inline-start')
    if (!file.includes('/core/theme/')) each(code, /(:|['"\s])#([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b(?=['";\s,)])/, 'צבע כתוב ישירות. משתמשים במשתני העיצוב')
  }
  if (/^server\/app\/.*\.py$/.test(file) && !file.includes('/locales/')) {
    each(code, HEB, 'טקסט בעברית בתוך קוד השרת. מחזירים קוד, או מעבירים ל-server/app/locales/he.json')
    if (!/clock/i.test(path.posix.basename(file))) each(code, /\b(date\.today|datetime\.(now|utcnow|today))\(/, 'תאריך או שעה ישירות. משתמשים ב-Clock')
  }
  return out
}
