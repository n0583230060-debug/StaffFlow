import { I18nProvider, RouterProvider } from 'react-aria-components'
import { useTranslation } from 'react-i18next'
import { Outlet, useHref, useNavigate } from 'react-router'
import { ToastRegion } from '../shared/components/Toast'
import { appLocale } from './i18n/i18n'
import { ThemeProvider } from './theme/ThemeProvider'

/** Around every page: colors, the language of dates and calendars, links inside the app, and toasts. */
export function AppRoot() {
  const navigate = useNavigate()
  // re-renders when the language changes
  useTranslation()
  return (
    <ThemeProvider>
      <I18nProvider locale={appLocale()}>
        <RouterProvider navigate={(to) => void navigate(to)} useHref={useHref}>
          <Outlet />
          <ToastRegion />
        </RouterProvider>
      </I18nProvider>
    </ThemeProvider>
  )
}
