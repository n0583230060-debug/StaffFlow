import { useEffect } from 'react'

export const PALETTES = ['purple', 'blue', 'green', 'wine'] as const
export type Palette = (typeof PALETTES)[number]

export const MODES = ['light', 'dark', 'system'] as const
export type ThemeMode = (typeof MODES)[number]

const darkQuery = '(prefers-color-scheme: dark)'

function systemIsDark(): boolean {
  return typeof window.matchMedia === 'function' && window.matchMedia(darkQuery).matches
}

/** Sets the colors of the whole page. "system" follows the device. */
export function applyTheme(mode: ThemeMode, palette: Palette): void {
  const dark = mode === 'dark' || (mode === 'system' && systemIsDark())
  const root = document.documentElement
  root.dataset.theme = dark ? 'dark' : 'light'
  root.dataset.palette = palette
}

/** Keeps the page colors in step with the choice, and with the device when the choice is "system". */
export function useTheme(mode: ThemeMode, palette: Palette): void {
  useEffect(() => {
    applyTheme(mode, palette)
    if (mode !== 'system' || typeof window.matchMedia !== 'function') return
    const query = window.matchMedia(darkQuery)
    const follow = () => applyTheme(mode, palette)
    query.addEventListener('change', follow)
    return () => query.removeEventListener('change', follow)
  }, [mode, palette])
}

export function isPalette(value: string | null): value is Palette {
  return PALETTES.some((p) => p === value)
}

export function isThemeMode(value: string | null): value is ThemeMode {
  return MODES.some((m) => m === value)
}
