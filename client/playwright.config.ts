// Browser tests (spec 10.6: Playwright with axe). Run by: npm run e2e, or node scripts/check.mjs --all.
// The tests start a development server of their own, on another port, and close it at the end.
// The one in Docker (5173) is not used, so the result does not depend on what is running.
// When the Playwright browser cannot be downloaded: PW_CHANNEL=msedge or PW_CHANNEL=chrome.
import { defineConfig, devices } from '@playwright/test'

const port = 5183
const url = `http://localhost:${port}`

export default defineConfig({
  testDir: 'e2e',
  fullyParallel: true,
  // one at a time on the computer: when several browsers load pages at once, every local connection
  // there freezes for about 10 seconds, whatever the server is
  workers: process.env.CI ? 2 : 1,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'github' : 'list',
  use: {
    baseURL: url,
    locale: 'he-IL',
    timezoneId: 'Asia/Jerusalem',
    trace: 'retain-on-failure',
  },
  projects: [
    {
      name: 'desktop',
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1440, height: 900 },
        channel: process.env.PW_CHANNEL,
      },
    },
  ],
  webServer: {
    command: `npm run dev -- --port ${port}`,
    url,
    reuseExistingServer: false,
    timeout: 120_000,
  },
})
