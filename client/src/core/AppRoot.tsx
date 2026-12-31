import { I18nProvider, RouterProvider } from 'react-aria-components'
import { useTranslation } from 'react-i18next'
import { Outlet, useHref, useNavigate } from 'react-router'
import { ToastRegion } from '../shared/components/Toast'
import { ThemeProvider } from './theme/ThemeProvider'

const ARIA_LOCALES: Record<string, string> = { he: 'he-IL' }

/** Around every page: colors, the language of dates and calendars, links inside the app, and toasts. */
export function AppRoot() {
  const navigate = useNavigate()
  const { i18n } = useTranslation()
  return (
    <ThemeProvider>
      <I18nProvider locale={ARIA_LOCALES[i18n.language] ?? i18n.language}>
        <RouterProvider navigate={(to) => void navigate(to)} useHref={useHref}>
          <Outlet />
          <ToastRegion />
        </RouterProvider>
      </I18nProvider>
    </ThemeProvider>
  )
}
