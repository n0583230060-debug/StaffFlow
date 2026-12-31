// npm run shot -- <path> <name>
// Saves three screenshots of a page in client/.shots: computer light, computer dark, and phone.
// The sizes are those of docs/design/png: 1440 wide on a computer, 390 on a phone.
// The app must be running (docker compose up, or npm run dev). Another address: SHOT_URL=http://...
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from '@playwright/test'

const [rawRoute, name] = process.argv.slice(2)
// Git Bash turns "/dev/x" into "C:/Program Files/Git/dev/x". The page path is taken back from it
const route = rawRoute?.replace(/^[A-Za-z]:[\\/].*?[\\/]Git(?=[\\/])/, '').replace(/\\/g, '/')
if (!route || !name) {
  console.error(
    'usage: npm run shot -- <path> <name>   for example: npm run shot -- /dev/components components',
  )
  process.exit(1)
}

const base = process.env.SHOT_URL ?? 'http://localhost:5173'
const outDir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '.shots')
fs.mkdirSync(outDir, { recursive: true })

const shots = [
  { file: `${name}-desktop.png`, viewport: { width: 1440, height: 900 }, colorScheme: 'light' },
  { file: `${name}-dark.png`, viewport: { width: 1440, height: 900 }, colorScheme: 'dark' },
  {
    file: `${name}-phone.png`,
    viewport: { width: 390, height: 844 },
    colorScheme: 'light',
    isMobile: true,
    hasTouch: true,
  },
]

// the browser Playwright downloads first; when the download is blocked, Edge or Chrome of the computer
async function launch() {
  for (const channel of [undefined, 'msedge', 'chrome']) {
    try {
      return await chromium.launch(channel ? { channel } : {})
    } catch (e) {
      if (channel === 'chrome') throw e
    }
  }
}

const browser = await launch()
try {
  for (const s of shots) {
    const context = await browser.newContext({
      viewport: s.viewport,
      colorScheme: s.colorScheme,
      isMobile: s.isMobile ?? false,
      hasTouch: s.hasTouch ?? false,
      deviceScaleFactor: 1,
      reducedMotion: 'reduce',
      locale: 'he-IL',
      timezoneId: 'Asia/Jerusalem',
    })
    const page = await context.newPage()
    try {
      await page.goto(new URL(route, base).toString(), { waitUntil: 'networkidle' })
    } catch {
      console.error(
        `could not open ${base}. Start the app first: docker compose up, or npm run dev in client`,
      )
      process.exit(1)
    }
    await page.evaluate(() => document.fonts.ready)
    const file = path.join(outDir, s.file)
    await page.screenshot({ path: file, fullPage: true })
    console.log(file)
    await context.close()
  }
} finally {
  await browser.close()
}
