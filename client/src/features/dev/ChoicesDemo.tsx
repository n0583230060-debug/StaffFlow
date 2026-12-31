import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Card } from '../../shared/components/Card'
import { SegmentedControl } from '../../shared/components/SegmentedControl'
import { Switch } from '../../shared/components/Switch'
import { Tabs } from '../../shared/components/Tabs'
import styles from './Dev.module.css'

type Tab = 'day' | 'week' | 'details'

export function ChoicesDemo() {
  const { t } = useTranslation()
  const [active, setActive] = useState(true)
  const [mail, setMail] = useState(false)
  const [kind, setKind] = useState<'permanent' | 'temporary'>('permanent')
  const [place, setPlace] = useState<'fixed' | 'mixed'>('fixed')
  const [tab, setTab] = useState<Tab>('day')

  return (
    <Card title={t('dev.sections.choices')}>
      <div className={styles.row}>
        <Switch label={t('dev.choices.active')} isSelected={active} onChange={setActive} />
        <Switch label={t('dev.choices.sendMail')} isSelected={mail} onChange={setMail} />
        <Switch
          label={t('dev.states.disabled')}
          isSelected={false}
          onChange={() => undefined}
          isDisabled
        />
      </div>
      <div className={styles.row}>
        <SegmentedControl
          label={t('dev.choices.employment')}
          options={[
            { id: 'permanent', label: t('dev.choices.permanent') },
            { id: 'temporary', label: t('dev.choices.temporary') },
          ]}
          value={kind}
          onChange={setKind}
        />
        <SegmentedControl
          ariaLabel={t('dev.choices.view')}
          options={[
            { id: 'fixed', label: t('dev.choices.fixed') },
            { id: 'mixed', label: t('dev.choices.mixed') },
          ]}
          value={place}
          onChange={setPlace}
        />
      </div>
      <Tabs<Tab>
        ariaLabel={t('dev.choices.tabs')}
        value={tab}
        onChange={setTab}
        tabs={[
          { id: 'day', label: t('dev.choices.day'), content: t('dev.choices.dayText') },
          { id: 'week', label: t('dev.choices.week'), content: t('dev.choices.weekText') },
          { id: 'details', label: t('dev.choices.details'), content: t('dev.choices.detailsText') },
        ]}
      />
    </Card>
  )
}
