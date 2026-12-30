// Before a file is written: protects secrets, generated code, old migrations, and the approved spec and design.
import { git, readInput, relative } from '../../scripts/lib/project.mjs'

const input = await readInput()
const file = relative(input.tool_input?.file_path)
const answer = (permissionDecision, permissionDecisionReason) => {
  console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision, permissionDecisionReason } }))
  process.exit(0)
}

if (file) {
  const name = file.split('/').pop()
  if (/^\.env(\.|$)/.test(name) && name !== '.env.example')
    answer('deny', 'קובץ .env מכיל סיסמאות, ונחמה ממלאת אותו בעצמה. עדכן את .env.example, וכתוב לה מה להוסיף.')
  if (file.startsWith('client/src/core/api/generated/'))
    answer('deny', 'הקוד הזה נוצר אוטומטית מ-OpenAPI. שנה את השרת והפעל את פקודת היצירה.')
  if (/^server\/migrations\/versions\/.+\.py$/.test(file) && git('cat-file', '-e', `main:${file}`).ok)
    answer('deny', 'המיגרציה הזו כבר ב-main. כתוב מיגרציה חדשה.')
  if (/^docs\/(spec|design)\//.test(file) && file !== 'docs/design/README.md')
    answer('ask', 'זה האפיון או העיצוב שנחמה אישרה. משנים אותם רק כשהיא ביקשה.')
}
