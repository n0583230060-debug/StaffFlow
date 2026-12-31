import { useTranslation } from 'react-i18next'
import { Button } from '../../shared/components/Button'
import { Card, EmptyState } from '../../shared/components/Card'
import { AlertBanner, Skeleton, Tag } from '../../shared/components/Status'
import { Table, type Column } from '../../shared/components/Table'
import styles from './Dev.module.css'

interface Row {
  person: string
  identityNumber: string
  role: string
  kind: string
  status: 'active' | 'leave' | 'inactive'
}

// invented people; identity numbers start with 0000
const rows: Row[] = [
  {
    person: 'rachel',
    identityNumber: '000000018',
    role: 'mother',
    kind: 'permanent',
    status: 'active',
  },
  {
    person: 'hana',
    identityNumber: '000000026',
    role: 'assistant',
    kind: 'permanent',
    status: 'leave',
  },
  {
    person: 'esther',
    identityNumber: '000000034',
    role: 'opener',
    kind: 'temporary',
    status: 'inactive',
  },
]

export function ContentDemo() {
  const { t } = useTranslation()
  const columns: Column<Row>[] = [
    {
      id: 'name',
      label: t('dev.table.name'),
      cell: (r) => <a href="/">{t(`dev.people.${r.person}`)}</a>,
    },
    { id: 'id', label: t('dev.table.identityNumber'), cell: (r) => r.identityNumber },
    { id: 'role', label: t('dev.table.role'), cell: (r) => t(`dev.roles.${r.role}`) },
    { id: 'kind', label: t('dev.table.employment'), cell: (r) => t(`dev.choices.${r.kind}`) },
    {
      id: 'status',
      label: t('dev.table.status'),
      cell: (r) => (
        <Tag tone={r.status === 'inactive' ? 'muted' : 'default'}>
          {t(`dev.status.${r.status}`)}
        </Tag>
      ),
    },
  ]

  return (
    <>
      <Card title={t('dev.sections.table')}>
        <Table
          label={t('dev.table.label')}
          columns={columns}
          rows={rows}
          rowKey={(r) => r.person}
          rowsOpen
        />
      </Card>
      <Card
        title={t('dev.content.cardTitle')}
        description={t('dev.content.cardDescription')}
        aside={<span className={styles.caption}>{t('field.requiredNote')}</span>}
      >
        <div className={styles.row}>
          <Tag>{t('dev.status.active')}</Tag>
          <Tag tone="alert">{t('dev.status.noReplacement')}</Tag>
          <Tag tone="muted">{t('dev.status.inactive')}</Tag>
        </div>
        <AlertBanner tone="success" title={t('dev.content.allStaffed')} />
        <AlertBanner
          tone="error"
          title={t('dev.content.missing')}
          action={<Button variant="primary">{t('dev.content.chooseReplacement')}</Button>}
        >
          {t('dev.content.missingWhere')}
        </AlertBanner>
        <Skeleton lines={3} />
      </Card>
      <EmptyState
        title={t('dev.content.emptyTitle')}
        action={<Button>{t('dev.content.clearFilter')}</Button>}
      />
    </>
  )
}
