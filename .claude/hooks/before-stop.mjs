// When Claude finishes a reply: code that changed and was not checked gets one reminder.
import { checkIsCurrent, git, readInput } from '../../scripts/lib/project.mjs'

const input = await readInput()
if (!input.stop_hook_active && git('status', '--porcelain', '--', 'server', 'client').out && !checkIsCurrent())
  console.log(JSON.stringify({
    decision: 'block',
    reason: 'יש שינויים בקוד שלא נבדקו. הרץ node scripts/check.mjs ותקן מה שנכשל. אם עצרת באמצע כדי לשאול את נחמה או כי משהו חוסם, כתוב לה בפירוש שהקוד עוד לא נבדק, וסיים.',
  }))
