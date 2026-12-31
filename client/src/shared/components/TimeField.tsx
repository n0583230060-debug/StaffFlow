import { parseTime } from '@internationalized/date'
import { DateInput, DateSegment, TimeField as AriaTimeField } from 'react-aria-components'
import styles from './DateField.module.css'
import fieldStyles from './Field.module.css'
import { FormField, type FieldProps } from './FormField'

interface TimeFieldProps extends FieldProps {
  /** 'HH:MM', or null when empty. */
  value: string | null
  onChange: (value: string | null) => void
}

/** Hours and minutes, 24 hours, typed by the keyboard. */
export function TimeField({
  label,
  description,
  error,
  isRequired,
  isDisabled,
  value,
  onChange,
}: TimeFieldProps) {
  return (
    <AriaTimeField
      className={fieldStyles.field}
      value={value ? parseTime(value) : null}
      onChange={(v) => onChange(v ? v.toString().slice(0, 5) : null)}
      hourCycle={24}
      granularity="minute"
      isRequired={isRequired}
      isDisabled={isDisabled}
      isInvalid={Boolean(error)}
      validationBehavior="aria"
    >
      <FormField label={label} description={description} error={error} isRequired={isRequired}>
        <DateInput className={`${fieldStyles.input} ${styles.box} ${styles.time}`}>
          {(segment) => <DateSegment segment={segment} className={styles.segment} />}
        </DateInput>
      </FormField>
    </AriaTimeField>
  )
}
