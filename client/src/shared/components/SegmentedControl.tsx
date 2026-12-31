import { useId } from 'react'
import { ToggleButton, ToggleButtonGroup, type Key } from 'react-aria-components'
import styles from './Choice.module.css'

interface SegmentedControlProps<T extends string> {
  /** Shown next to the buttons, as "סוג העסקה" in the design. Without it, ariaLabel names the group. */
  label?: string
  ariaLabel?: string
  options: { id: T; label: string }[]
  value: T
  onChange: (id: T) => void
  isDisabled?: boolean
}

/** One choice out of a few, always one chosen. */
export function SegmentedControl<T extends string>({
  label,
  ariaLabel,
  options,
  value,
  onChange,
  isDisabled,
}: SegmentedControlProps<T>) {
  const labelId = useId()
  const group = (
    <ToggleButtonGroup
      className={styles.seg}
      selectionMode="single"
      disallowEmptySelection
      selectedKeys={[value]}
      onSelectionChange={(keys: Set<Key>) => {
        const [first] = keys
        const chosen = options.find((o) => o.id === first)
        if (chosen) onChange(chosen.id)
      }}
      isDisabled={isDisabled}
      aria-labelledby={label ? labelId : undefined}
      aria-label={label ? undefined : ariaLabel}
    >
      {options.map((o) => (
        <ToggleButton key={o.id} id={o.id} className={styles.segButton}>
          {o.label}
        </ToggleButton>
      ))}
    </ToggleButtonGroup>
  )
  if (!label) return group
  return (
    <div className={styles.segRow}>
      <span id={labelId} className={styles.segLabel}>
        {label}
      </span>
      {group}
    </div>
  )
}
