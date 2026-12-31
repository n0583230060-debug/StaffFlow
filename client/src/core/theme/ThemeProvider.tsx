import { createContext, useContext, useMemo, useState, type ReactNode } from 'react'
import { useTheme, type Palette, type ThemeMode } from './theme'

interface ThemeChoice {
  mode: ThemeMode
  palette: Palette
  setMode: (mode: ThemeMode) => void
  setPalette: (palette: Palette) => void
}

const ThemeContext = createContext<ThemeChoice | null>(null)

/** The colors of the whole app. The network color and a saved choice come later (1a-08, 1b-01). */
export function ThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setMode] = useState<ThemeMode>('system')
  const [palette, setPalette] = useState<Palette>('purple')
  useTheme(mode, palette)
  const value = useMemo(() => ({ mode, palette, setMode, setPalette }), [mode, palette])
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}

export function useThemeChoice(): ThemeChoice {
  const value = useContext(ThemeContext)
  if (!value) throw new Error('useThemeChoice is used outside ThemeProvider')
  return value
}
