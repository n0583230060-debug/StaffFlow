// 13.1: the empty page shows whether the server answers
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { afterEach, vi } from 'vitest'
import { HealthPage } from './HealthPage'

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <HealthPage />
    </QueryClientProvider>,
  )
}

afterEach(() => vi.unstubAllGlobals())

test('shows that the server is connected when health answers ok', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({ status: 'ok' })))
  renderPage()
  expect(await screen.findByText('השרת מחובר')).toBeInTheDocument()
})

test('shows that there is no connection when the server does not answer', async () => {
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network')))
  renderPage()
  expect(await screen.findByText('אין חיבור לשרת')).toBeInTheDocument()
})

test('shows that there is no connection when the server stops answering after it answered', async () => {
  const fetch = vi.fn().mockResolvedValueOnce(Response.json({ status: 'ok' }))
  fetch.mockRejectedValue(new TypeError('network'))
  vi.stubGlobal('fetch', fetch)
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <HealthPage />
    </QueryClientProvider>,
  )
  expect(await screen.findByText('השרת מחובר')).toBeInTheDocument()
  await client.refetchQueries({ queryKey: ['health'] })
  expect(await screen.findByText('אין חיבור לשרת')).toBeInTheDocument()
})
