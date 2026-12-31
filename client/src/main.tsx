import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import i18n from './core/i18n/i18n'
import { HealthPage } from './features/health/HealthPage'

document.title = i18n.t('app.title')

const root = document.getElementById('root')
if (!root) throw new Error('root element is missing')

createRoot(root).render(
  <StrictMode>
    <QueryClientProvider client={new QueryClient()}>
      <HealthPage />
    </QueryClientProvider>
  </StrictMode>,
)
