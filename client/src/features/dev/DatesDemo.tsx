import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { formatDate, formatTimeRange, formatWeekdayDate } from '../../core/i18n/format'
import { todayIso } from '../../core/i18n/today'
import { Card } from '../../shared/components/Card'
import { DateField } from '../../shared/components/DateField'
import { TimeField } from '../../shared/components/TimeField'
import styles from './Dev.module.css'

export function DatesDemo() {
  const { t } = useTranslation()
  const [birth, setBirth] = useState<string | null>(null)
  const [start, setStart] = useState<string | null>(todayIso())
  const [from, setFrom] = useState<string | null>('2027-02-01')
  const [time, setTime] = useState<string | null>('07:30')
  const [end, setEnd] = useState<string | null>(null)

  return (
    <Card title={t('dev.sections.dates')}>
      <div className={styles.fields}>
        <DateField
          label={t('dev.dates.birth')}
          isRequired
          value={birth}
          onChange={setBirth}
          error={t('validation.choose')}
        />
        <DateField label={t('dev.dates.start')} isRequired value={start} onChange={setStart} />
        <DateField label={t('dev.dates.from')} value={from} onChange={setFrom} />
      </div>
      <div className={styles.fields}>
        <TimeField label={t('dev.dates.startTime')} value={time} onChange={setTime} />
        <TimeField
          label={t('dev.dates.endTime')}
          value={end}
          onChange={setEnd}
          error={t('validation.timeAfter')}
        />
        <TimeField
          label={t('dev.dates.endTime')}
          value="12:30"
          onChange={() => undefined}
          isDisabled
        />
      </div>
      <div className={styles.row}>
        <span>{formatWeekdayDate('2027-01-13')}</span>
        <span className={styles.caption}>{formatDate('2027-01-13')}</span>
        <span>{formatTimeRange('07:30', '12:30')}</span>
      </div>
    </Card>
  )
}
