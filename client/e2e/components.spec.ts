// Task 1a-03, conditions of done, and spec 10.6 and 7.1:
// axe finds no error on the components page in light, dark and the four colors,
// the whole page can be passed by the keyboard, and a toast stays while the mouse or the focus is on it
import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Page } from '@playwright/test'

const PAGE = '/dev/components'
const PALETTES = ['purple', 'blue', 'green', 'wine']

async function open(page: Page, query = '') {
  await page.goto(PAGE + query)
  // the first load of the development server compiles the page, so it may take a while
  await expect(page.getByRole('heading', { level: 1, name: 'רכיבים' })).toBeVisible({
    timeout: 30_000,
  })
  await page.evaluate(() => document.fonts.ready)
}

for (const theme of ['light', 'dark'])
  for (const palette of PALETTES)
    test(`axe finds no errors, ${theme}, ${palette}`, async ({ page }) => {
      await open(page, `?theme=${theme}&palette=${palette}`)
      await expect(page.locator('html')).toHaveAttribute('data-theme', theme)
      await expect(page.locator('html')).toHaveAttribute('data-palette', palette)
      const result = await new AxeBuilder({ page })
        .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
        .analyze()
      expect(
        result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(', ')}`),
      ).toEqual([])
    })

test('the page follows the device when no mode is chosen', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'dark' })
  await open(page)
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
})

test('every control on the page is reached by Tab, and the focus is always visible', async ({
  page,
}) => {
  await open(page)
  // what can be used on the page: each must get the focus on the way
  const targets = await page.evaluate(() => {
    const all = document.querySelectorAll<HTMLElement>(
      'main a[href], main button, main input, main textarea, main [tabindex="0"], main [role="radio"], main [role="tab"]',
    )
    return [...all]
      .filter(
        (e) =>
          !e.hasAttribute('disabled') && e.getAttribute('aria-hidden') !== 'true' && e.offsetParent,
      )
      .map((e) => {
        e.dataset.k = Math.random().toString(36).slice(2)
        return e.dataset.k
      })
  })
  const reached = new Set<string>()
  const missingRing: string[] = []
  for (let i = 0; i < 400; i++) {
    await page.keyboard.press('Tab')
    const now = await page.evaluate(() => {
      const el = document.activeElement as HTMLElement | null
      if (!el || el === document.body) return null
      // the ring is on the control, or on the box around it (a date, a time, a combo box, a search)
      const hasRing = (e: Element) => {
        const st = getComputedStyle(e)
        return st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) > 0
      }
      let ring = false
      for (let e: Element | null = el, up = 0; e && up < 4 && !ring; e = e.parentElement, up++)
        ring = hasRing(e)
      return {
        k: el.dataset.k ?? el.closest<HTMLElement>('[data-k]')?.dataset.k ?? '',
        ring,
        name: el.outerHTML.slice(0, 80),
      }
    })
    if (!now) break
    if (now.k) reached.add(now.k)
    if (!now.ring) missingRing.push(now.name)
  }
  // a group of radio buttons, tabs or segments of a date takes one stop by Tab, and arrows inside it
  const notReached = await page.evaluate(
    (r) =>
      [...document.querySelectorAll<HTMLElement>('[data-k]')]
        .filter((e) => !r.includes(e.dataset.k ?? ''))
        .filter(
          (e) =>
            !e.closest('[role="radiogroup"], [role="tablist"], [role="group"], [role="toolbar"]'),
        )
        .filter((e) => !(e.getAttribute('aria-hidden') === 'true') && e.tabIndex >= 0)
        .map((e) => e.outerHTML.slice(0, 100)),
    [...reached],
  )
  expect(targets.length).toBeGreaterThan(40)
  expect(notReached).toEqual([])
  expect(missingRing).toEqual([])
})

test('a window opened by the keyboard closes by Esc, and the focus goes back to its button', async ({
  page,
}) => {
  await open(page)
  const opener = page.getByRole('button', { name: 'החלפת סיסמה' })
  await opener.focus()
  await page.keyboard.press('Enter')
  const dialog = page.getByRole('dialog', { name: 'החלפת סיסמה' })
  await expect(dialog).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(dialog).toBeHidden()
  await expect(opener).toBeFocused()
})

test('a window with changes asks before it closes, and keeps the title and buttons while the inside scrolls', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 420 })
  await open(page)
  await page.getByRole('button', { name: 'החלפת סיסמה' }).click()
  await page.getByLabel('הסיסמה הנוכחית').fill('0000')
  const dialog = page.getByRole('dialog', { name: 'החלפת סיסמה' })
  const save = dialog.getByRole('button', { name: 'שמירה' })
  await expect(save).toBeInViewport()
  await expect(dialog.getByRole('heading', { name: 'החלפת סיסמה' })).toBeInViewport()
  await page.keyboard.press('Escape')
  await expect(page.getByRole('alertdialog', { name: 'לסגור בלי לשמור?' })).toBeVisible()
  await page.getByRole('button', { name: 'חזרה לעריכה' }).click()
  await expect(page.getByLabel('הסיסמה הנוכחית')).toHaveValue('0000')
  await dialog.getByRole('button', { name: 'ביטול' }).click()
  await page.getByRole('button', { name: 'סגירה בלי שמירה' }).click()
  await expect(dialog).toBeHidden()
})

test('a toast disappears after 6 seconds, and stays while the mouse is on it', async ({ page }) => {
  await page.clock.install()
  await open(page)
  await page.getByRole('button', { name: 'הצגת הודעה' }).click()
  const toast = page.getByText('השיבוץ נשמר')
  await expect(toast).toBeVisible()
  await toast.hover()
  await page.clock.runFor(10_000)
  await expect(toast).toBeVisible()
  await page.mouse.move(5, 890)
  await page.clock.runFor(6_100)
  await expect(toast).toBeHidden()
})

test('a toast stays while the keyboard focus is on it, and closes by its button', async ({
  page,
}) => {
  await page.clock.install()
  await open(page)
  await page.getByRole('button', { name: 'הצגת הודעה' }).click()
  const close = page.getByRole('region', { name: 'הודעות' }).getByRole('button', { name: 'סגירה' })
  await close.focus()
  await page.clock.runFor(10_000)
  await expect(page.getByText('השיבוץ נשמר')).toBeVisible()
  await page.keyboard.press('Enter')
  await expect(page.getByText('השיבוץ נשמר')).toBeHidden()
})

test('on a phone, 360 wide, the page does not scroll sideways', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 })
  await open(page)
  const sideways = await page.evaluate(
    () => document.documentElement.scrollWidth - window.innerWidth,
  )
  expect(sideways).toBeLessThanOrEqual(0)
})
