import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Card } from '../../shared/components/Card'
import { ComboBox } from '../../shared/components/ComboBox'
import { SearchField } from '../../shared/components/SearchField'
import { Select } from '../../shared/components/Select'
import { TextField } from '../../shared/components/TextField'
import styles from './Dev.module.css'

export function FieldsDemo() {
  const { t } = useTranslation()
  const [name, setName] = useState(t('dev.fields.filledName'))
  const [role, setRole] = useState<string | null>('mother')
  const [garden, setGarden] = useState<string | null>(null)
  const [staff, setStaff] = useState<string | null>(null)
  const [q, setQ] = useState('')
  const [top, setTop] = useState('')

  const roles = ['mother', 'assistant', 'opener', 'operator'].map((id) => ({
    id,
    label: t(`dev.roles.${id}`),
  }))
  const gardens = ['roses', 'lily', 'narcissus'].map((id) => ({
    id,
    label: t(`dev.gardens.${id}`),
  }))
  const people = ['rachel', 'hana', 'esther', 'miriam', 'shulamit'].map((id) => ({
    id,
    label: t(`dev.people.${id}`),
  }))

  return (
    <Card
      title={t('dev.sections.fields')}
      aside={<span className={styles.caption}>{t('field.requiredNote')}</span>}
    >
      <div className={styles.fields}>
        <TextField label={t('dev.fields.firstName')} isRequired value={name} onChange={setName} />
        <TextField label={t('dev.fields.lastName')} isRequired error={t('validation.required')} />
        <TextField
          label={t('dev.fields.identityNumber')}
          isRequired
          inputMode="numeric"
          maxLength={9}
        />
      </div>
      <div className={styles.fields}>
        <TextField
          label={t('dev.fields.phone')}
          type="tel"
          error={t('validation.phone')}
          defaultValue="050"
        />
        <TextField
          label={t('dev.fields.email')}
          type="email"
          description={t('dev.fields.emailHint')}
        />
        <TextField
          label={t('dev.fields.address')}
          isDisabled
          defaultValue={t('dev.gardens.roses')}
        />
      </div>
      <div className={styles.fields}>
        <Select
          label={t('dev.fields.role')}
          isRequired
          options={roles}
          value={role}
          onChange={setRole}
        />
        <Select
          label={t('dev.fields.garden')}
          options={gardens}
          value={garden}
          onChange={setGarden}
          placeholder={t('dev.fields.chooseGarden')}
        />
        <Select
          label={t('dev.fields.garden')}
          isRequired
          options={gardens}
          value={null}
          onChange={() => undefined}
          error={t('validation.choose')}
        />
      </div>
      <div className={styles.fields}>
        <ComboBox
          label={t('dev.fields.staff')}
          options={people}
          value={staff}
          onChange={setStaff}
        />
        <SearchField
          label={t('dev.content.search')}
          placeholder={t('dev.content.searchPlaceholder')}
          value={q}
          onChange={setQ}
        />
        <SearchField
          look="bar"
          label={t('dev.content.topSearch')}
          placeholder={t('dev.content.topSearch')}
          value={top}
          onChange={setTop}
        />
      </div>
      <TextField label={t('dev.fields.notes')} multiline />
    </Card>
  )
}
