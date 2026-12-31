import { useTranslation } from 'react-i18next'
import {
  Calendar as AriaCalendar,
  CalendarCell,
  CalendarGrid,
  CalendarGridBody,
  CalendarGridHeader,
  CalendarHeaderCell,
  Heading,
} from 'react-aria-components'
import { IconButton } from './Button'
import styles from './Calendar.module.css'

/** The month view inside DateField. Takes its value from the DatePicker around it. */
export function Calendar() {
  const { t } = useTranslation()
  return (
    <AriaCalendar className={styles.calendar}>
      <header className={styles.header}>
        <IconButton slot="previous" icon="right" label={t('date.previousMonth')} />
        <Heading level={3} />
        <IconButton slot="next" icon="left" label={t('date.nextMonth')} />
      </header>
      <CalendarGrid className={styles.grid}>
        <CalendarGridHeader>
          {(day) => <CalendarHeaderCell>{day}</CalendarHeaderCell>}
        </CalendarGridHeader>
        <CalendarGridBody>
          {(date) => <CalendarCell date={date} className={styles.cell} />}
        </CalendarGridBody>
      </CalendarGrid>
    </AriaCalendar>
  )
}
