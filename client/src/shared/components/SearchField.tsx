import { useTranslation } from 'react-i18next'
import { Button, Group, Input, Label, SearchField as AriaSearchField } from 'react-aria-components'
import fieldStyles from './Field.module.css'
import styles from './Header.module.css'
import { Icon } from './Icon'

interface SearchFieldProps {
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
  /** field: a filter with a visible label, as in the lists. bar: the general search of the top bar. */
  look?: 'field' | 'bar'
}

/** Esc or the X clears it. */
export function SearchField({
  label,
  value,
  onChange,
  placeholder,
  look = 'field',
}: SearchFieldProps) {
  const { t } = useTranslation()
  const box = look === 'bar' ? styles.bar : fieldStyles.input
  return (
    <AriaSearchField
      className={`${fieldStyles.field} ${styles.searchRoot}`}
      value={value}
      onChange={onChange}
      aria-label={look === 'bar' ? label : undefined}
    >
      {look === 'field' && <Label className={fieldStyles.label}>{label}</Label>}
      <Group className={`${box} ${styles.search}`}>
        <Icon name="search" />
        <Input placeholder={placeholder} />
        <Button className={styles.clear} aria-label={t('search.clear')}>
          <Icon name="x" size={18} />
        </Button>
      </Group>
    </AriaSearchField>
  )
}
