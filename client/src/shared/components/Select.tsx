import { useTranslation } from 'react-i18next'
import { Button, Select as AriaSelect, SelectValue, type Key } from 'react-aria-components'
import styles from './Field.module.css'
import { FormField, type FieldProps } from './FormField'
import { Icon } from './Icon'
import { OptionsPopover, type Option } from './Options'

interface SelectProps extends FieldProps {
  options: Option[]
  value: string | null
  onChange: (id: string) => void
  placeholder?: string
  name?: string
}

export function Select({
  label,
  description,
  error,
  isRequired,
  isDisabled,
  options,
  value,
  onChange,
  placeholder,
  name,
}: SelectProps) {
  const { t } = useTranslation()
  return (
    <AriaSelect
      className={styles.field}
      selectedKey={value}
      onSelectionChange={(key: Key | null) => key !== null && onChange(String(key))}
      isRequired={isRequired}
      isDisabled={isDisabled}
      isInvalid={Boolean(error)}
      validationBehavior="aria"
      placeholder={placeholder ?? t('field.choose')}
      name={name}
    >
      <FormField label={label} description={description} error={error} isRequired={isRequired}>
        <Button className={`${styles.input} ${styles.trigger}`}>
          <SelectValue className={styles.value}>
            {({ isPlaceholder, defaultChildren }) =>
              isPlaceholder ? (
                <span className={styles.placeholder}>{defaultChildren}</span>
              ) : (
                defaultChildren
              )
            }
          </SelectValue>
          <Icon name="down" size={16} />
        </Button>
      </FormField>
      <OptionsPopover options={options} />
    </AriaSelect>
  )
}
