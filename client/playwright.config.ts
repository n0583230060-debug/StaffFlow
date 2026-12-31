// Browser tests (spec 10.6: Playwright with axe). Run by: npm run e2e, or node scripts/check.mjs --all.
// The development server starts by itself, or the one already running on 5173 is used.
// When the Playwright browser cannot be downloaded: PW_CHANNEL=msedge or PW_CHANNEL=chrome.
import { defineConfig, devices } from '@playwright/test'

const url = process.env.E2E_URL ?? 'http://localhost:5173'

export default defineConfig({
  testDir: 'e2e',
  fullyParallel: true,
  // the development server of Vite gets stuck when many pages load it at once
  workers: process.env.CI ? 2 : 4,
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
    command: 'npm run dev',
    url,
    reuseExistingServer: true,
    timeout: 120_000,
  },
})
