// Development only: every shared component in every state, to compare with docs/design/demo.html.
import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useSearchParams } from 'react-router'
import { isPalette, PALETTES, type Palette } from '../../core/theme/theme'
import { useThemeChoice } from '../../core/theme/ThemeProvider'
import { PageHeader } from '../../shared/components/PageHeader'
import { SegmentedControl } from '../../shared/components/SegmentedControl'
import { ButtonsDemo } from './ButtonsDemo'
import { ChoicesDemo } from './ChoicesDemo'
import { ContentDemo } from './ContentDemo'
import { DatesDemo } from './DatesDemo'
import styles from './Dev.module.css'
import { DialogsDemo } from './DialogsDemo'
import { FieldsDemo } from './FieldsDemo'

type Look = 'system' | 'light' | 'dark'

export function ComponentsPage() {
  const { t } = useTranslation()
  const [params, setParams] = useSearchParams()
  const { setMode, setPalette } = useThemeChoice()
  // the choice is in the address, so a screenshot of each color is one link
  const themeParam = params.get('theme')
  const look: Look = themeParam === 'light' || themeParam === 'dark' ? themeParam : 'system'
  const paletteParam = params.get('palette')
  const palette: Palette = isPalette(paletteParam) ? paletteParam : 'purple'

  useEffect(() => {
    setMode(look)
    setPalette(palette)
  }, [look, palette, setMode, setPalette])

  const choose = (key: 'theme' | 'palette', value: string) =>
    setParams((p) => {
      p.set(key, value)
      return p
    })

  return (
    <main className={styles.page}>
      <PageHeader
        title={t('dev.title')}
        description={t('dev.description')}
        breadcrumbs={[{ label: t('dev.home'), href: '/' }]}
        actions={
          <>
            <SegmentedControl
              ariaLabel={t('dev.mode')}
              options={[
                { id: 'light', label: t('dev.light') },
                { id: 'dark', label: t('dev.dark') },
              ]}
              value={look === 'dark' ? 'dark' : 'light'}
              onChange={(v) => choose('theme', v)}
            />
            <SegmentedControl
              ariaLabel={t('dev.palette')}
              options={PALETTES.map((p) => ({ id: p, label: t(`dev.palettes.${p}`) }))}
              value={palette}
              onChange={(v) => choose('palette', v)}
            />
          </>
        }
      />
      <ButtonsDemo />
      <FieldsDemo />
      <DatesDemo />
      <ChoicesDemo />
      <ContentDemo />
      <DialogsDemo />
    </main>
  )
}
