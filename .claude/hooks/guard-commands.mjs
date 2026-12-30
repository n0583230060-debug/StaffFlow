// Before a Bash or PowerShell command: blocks what must never happen, asks before what cannot be undone.
import { checkIsCurrent, git, readInput } from '../../scripts/lib/project.mjs'

const input = await readInput()
// the text of a commit message is not a command
const command = String(input.tool_input?.command ?? '')
  .replace(/@(['"])\r?\n[\s\S]*?\r?\n\1@/g, '""')
  .replace(/<<-?\s*['"]?(\w+)['"]?[\s\S]*?\n\s*\1\b/g, '""')
  .replace(/(\s(?:-\w*m|--message|--title|--body)[ =]\s*)("(?:[^"\\]|\\.|"")*"|'[^']*')/g, '$1""')
const parts = command.split(/&&|\|\||[;|\n]/).map((s) => s.trim()).filter(Boolean)

const answer = (permissionDecision, permissionDecisionReason) => {
  console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision, permissionDecisionReason } }))
  process.exit(0)
}

const GIT = String.raw`^(\w+=\S+\s+)*git\b`
const g = (rest) => new RegExp(GIT + rest)
const deny = [
  [g(String.raw`.*\bpush\b.*(\s--force\S*|\s-\w*f\b)`), 'אין push בכוח. אם הענף לא מסונכרן, מושכים וממזגים.'],
  [g(String.raw`.*\s--no-verify\b`), 'לא מדלגים על בדיקות.'],
  [g(String.raw`.*\badd\b.*(\s--force|\s-\w*f\b)`), 'הקובץ נמצא ב-.gitignore בכוונה.'],
  [/NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['"]?0|strict-ssl\s*=?\s*false|--trusted-host|--allow-insecure-host|http\.sslVerify\s*=?\s*false|\bcurl\b.*(\s-k\b|\s--insecure\b)/i, 'לא מכבים בדיקת SSL. באינטרנט מסונן מוסיפים את התעודה ל-docker/certs, לפי README.md.'],
  [/^(cat|type|more|less|head|tail|gc|Get-Content|bat)\b.*(^|[\s/\\'"])\.env(?!\.example)(['"\s.]|$)/i, 'לא קוראים את .env. שמות המשתנים נמצאים ב-.env.example.'],
]
const ask = [
  [g(String.raw`(.*\breset\b.*--hard|.*\bclean\b.*\s-\w*f|.*\bbranch\b.*\s-D\b|.*\b(checkout|restore)\b\s+(--\s+)?\.(\s|$))`), 'הפקודה מוחקת עבודה שלא נשמרה.'],
  [/\bdocker\b.*\bdown\b.*(\s-v\b|--volumes)|\bdocker\b.*\bvolume\b.*\b(rm|prune)\b|\bdocker\b.*\bprune\b/, 'הפקודה מוחקת את בסיס הנתונים המקומי.'],
  [/\bdrop\s+(database|schema)\b|\balembic\b.*\bdowngrade\b.*\bbase\b/i, 'הפקודה מוחקת נתונים.'],
]

for (const p of parts) for (const [re, why] of deny) if (re.test(p)) answer('deny', why)

const branch = git('branch', '--show-current').out
for (const p of parts) {
  if (g(String.raw`.*\bpush\b`).test(p) && (branch === 'main' || /\smain(\s|$)|:main\b/.test(p)))
    answer('deny', 'לא מעלים ישר ל-main. מעלים את הענף של המשימה ופותחים Pull Request.')
  if (g(String.raw`(\s+-\S+(\s+\S+)?)*\s+commit\b`).test(p)) {
    const opensBranch = parts.some((q) => /\bgit\b.*\b(switch\s+-c|checkout\s+-b)\b/.test(q))
    if (branch === 'main' && !opensBranch && git('rev-parse', 'HEAD').ok)
      answer('deny', 'לא שומרים ישר ל-main. פותחים קודם את הענף שרשום במשימה.')
    if (git('status', '--porcelain', '--', 'server', 'client').out && !checkIsCurrent())
      answer('deny', 'הקוד השתנה מאז הבדיקה האחרונה שעברה. מריצים node scripts/check.mjs, מתקנים, ואז commit בפקודה נפרדת.')
  }
}
for (const p of parts) for (const [re, why] of ask) if (re.test(p)) answer('ask', why)
