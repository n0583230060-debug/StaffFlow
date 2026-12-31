import { parseDate } from '@internationalized/date'
import { useTranslation } from 'react-i18next'
import {
  Button,
  DateInput,
  DatePicker,
  DateSegment,
  Dialog,
  Group,
  Popover,
} from 'react-aria-components'
import { todayIso } from '../../core/i18n/today'
import { Calendar } from './Calendar'
import styles from './DateField.module.css'
import fieldStyles from './Field.module.css'
import { FormField, type FieldProps } from './FormField'
import { Icon } from './Icon'
import options from './Options.module.css'

interface DateFieldProps extends FieldProps {
  /** 'YYYY-MM-DD', or null when empty. */
  value: string | null
  onChange: (value: string | null) => void
  minValue?: string
  maxValue?: string
}

function toDate(value: string | null | undefined) {
  return value ? parseDate(value) : null
}

/** A date typed by the keyboard, or picked in the calendar. As in the design: "בחירת תאריך", "היום, 13.1.2027". */
export function DateField({
  label,
  description,
  error,
  isRequired,
  isDisabled,
  value,
  onChange,
  minValue,
  maxValue,
}: DateFieldProps) {
  const { t } = useTranslation()
  const isToday = value === todayIso()
  return (
    <DatePicker
      className={fieldStyles.field}
      value={toDate(value)}
      onChange={(d) => onChange(d ? d.toString() : null)}
      minValue={toDate(minValue) ?? undefined}
      maxValue={toDate(maxValue) ?? undefined}
      isRequired={isRequired}
      isDisabled={isDisabled}
      isInvalid={Boolean(error)}
      validationBehavior="aria"
      granularity="day"
    >
      {({ isFocusWithin, isOpen }) => {
        const resting = !isFocusWithin && !isOpen
        return (
          <>
            <FormField
              label={label}
              description={description}
              error={error}
              isRequired={isRequired}
            >
              <Group className={`${fieldStyles.input} ${styles.box}`}>
                <Button className={styles.calButton} aria-label={t('date.openCalendar')}>
                  <Icon name="cal" />
                </Button>
                {isToday && resting && (
                  <span className={styles.prefix}>{t('date.todayPrefix')}</span>
                )}
                <DateInput
                  className={[styles.segments, !value && resting && styles.hidden]
                    .filter(Boolean)
                    .join(' ')}
                >
                  {(segment) => <DateSegment segment={segment} className={styles.segment} />}
                </DateInput>
                {!value && resting && (
                  <span className={styles.overlay} aria-hidden="true">
                    {t('date.choose')}
                  </span>
                )}
              </Group>
            </FormField>
            <Popover className={options.popover} offset={4} placement="bottom end">
              <Dialog className={styles.dialog} aria-label={label}>
                <Calendar />
              </Dialog>
            </Popover>
          </>
        )
      }}
    </DatePicker>
  )
}
