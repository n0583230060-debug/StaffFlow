import { useTranslation } from 'react-i18next'
import { Button, ComboBox as AriaComboBox, Group, Input, type Key } from 'react-aria-components'
import fieldStyles from './Field.module.css'
import { FormField, type FieldProps } from './FormField'
import { Icon } from './Icon'
import styles from './Options.module.css'
import { OptionsPopover, type Option } from './Options'

interface ComboBoxProps extends FieldProps {
  options: Option[]
  value: string | null
  onChange: (id: string | null) => void
  placeholder?: string
}

/** A list with typing to filter it. */
export function ComboBox({
  label,
  description,
  error,
  isRequired,
  isDisabled,
  options,
  value,
  onChange,
  placeholder,
}: ComboBoxProps) {
  const { t } = useTranslation()
  return (
    <AriaComboBox
      className={fieldStyles.field}
      defaultItems={options}
      selectedKey={value}
      onSelectionChange={(key: Key | null) => onChange(key === null ? null : String(key))}
      isRequired={isRequired}
      isDisabled={isDisabled}
      isInvalid={Boolean(error)}
      validationBehavior="aria"
      menuTrigger="focus"
    >
      <FormField label={label} description={description} error={error} isRequired={isRequired}>
        <Group className={`${fieldStyles.input} ${styles.combo}`}>
          <Input placeholder={placeholder} />
          <Button className={styles.arrow} aria-label={t('field.showOptions')}>
            <Icon name="down" size={16} />
          </Button>
        </Group>
      </FormField>
      <OptionsPopover options={options} emptyText={t('field.noOptions')} />
    </AriaComboBox>
  )
}
