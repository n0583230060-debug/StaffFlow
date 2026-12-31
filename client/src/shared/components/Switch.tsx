import { Switch as AriaSwitch } from 'react-aria-components'
import styles from './Choice.module.css'

interface SwitchProps {
  label: string
  isSelected: boolean
  onChange: (isSelected: boolean) => void
  isDisabled?: boolean
}

export function Switch({ label, isSelected, onChange, isDisabled }: SwitchProps) {
  return (
    <AriaSwitch
      className={styles.switch}
      isSelected={isSelected}
      onChange={onChange}
      isDisabled={isDisabled}
    >
      <span className={styles.track} />
      {label}
    </AriaSwitch>
  )
}
