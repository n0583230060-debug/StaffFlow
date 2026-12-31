// 7.1: a confirmation disappears by itself after 6 seconds, and has a close button.
// Staying while the mouse or the focus is on it is checked in the browser, e2e/components.spec.ts
import { act, render, screen } from '@testing-library/react'
import { clearToasts, showToast, TOAST_TIMEOUT_MS, ToastRegion } from './Toast'

afterEach(() => {
  act(() => clearToasts())
  vi.useRealTimers()
})

test('the timeout is 6 seconds', () => {
  expect(TOAST_TIMEOUT_MS).toBe(6000)
})

test('a toast disappears by itself after 6 seconds, not before', () => {
  vi.useFakeTimers()
  render(<ToastRegion />)
  act(() => showToast('השיבוץ נשמר'))
  expect(screen.getByText('השיבוץ נשמר')).toBeInTheDocument()
  act(() => vi.advanceTimersByTime(5900))
  expect(screen.getByText('השיבוץ נשמר')).toBeInTheDocument()
  act(() => vi.advanceTimersByTime(200))
  expect(screen.queryByText('השיבוץ נשמר')).not.toBeInTheDocument()
})

test('a toast closes by its close button', () => {
  render(<ToastRegion />)
  act(() => showToast('השיבוץ נשמר'))
  act(() => screen.getByRole('button', { name: 'סגירה' }).click())
  expect(screen.queryByText('השיבוץ נשמר')).not.toBeInTheDocument()
})
