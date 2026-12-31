import { ListBox, ListBoxItem, Popover } from 'react-aria-components'
import styles from './Options.module.css'

export interface Option {
  id: string
  label: string
  isDisabled?: boolean
}

interface OptionsPopoverProps {
  options: Option[]
  /** Shown when nothing matches, in a combo box. */
  emptyText?: string
}

/** The open list of Select and ComboBox. */
export function OptionsPopover({ options, emptyText }: OptionsPopoverProps) {
  return (
    <Popover className={styles.popover} offset={4}>
      <ListBox
        className={styles.list}
        items={options}
        renderEmptyState={
          emptyText ? () => <div className={styles.empty}>{emptyText}</div> : undefined
        }
      >
        {(o) => (
          <ListBoxItem
            id={o.id}
            textValue={o.label}
            isDisabled={o.isDisabled}
            className={styles.option}
          >
            {o.label}
          </ListBoxItem>
        )}
      </ListBox>
    </Popover>
  )
}
