import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider, type RouteObject } from 'react-router'
import { AppRoot } from './core/AppRoot'
import i18n from './core/i18n/i18n'
import './core/theme/base.css'
import { HealthPage } from './features/health/HealthPage'

document.title = i18n.t('app.title')

// the components page exists only in development, and is not in the built app
const devRoutes: RouteObject[] = import.meta.env.DEV
  ? [
      {
        path: 'dev/components',
        HydrateFallback: () => null,
        lazy: async () => ({
          Component: (await import('./features/dev/ComponentsPage')).ComponentsPage,
        }),
      },
    ]
  : []

const router = createBrowserRouter([
  {
    Component: AppRoot,
    children: [{ index: true, Component: HealthPage }, ...devRoutes],
  },
])

const root = document.getElementById('root')
if (!root) throw new Error('root element is missing')

createRoot(root).render(
  <StrictMode>
    <QueryClientProvider client={new QueryClient()}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </StrictMode>,
)
