import { useTranslation } from 'react-i18next'
import { useHealth } from '../../core/api/health'

export function HealthPage() {
  const { t } = useTranslation()
  const health = useHealth()
  const status = health.isPending
    ? t('health.checking')
    : health.data?.status === 'ok'
      ? t('health.connected')
      : t('health.disconnected')

  return (
    <main>
      <h1>{t('app.title')}</h1>
      <p role="status">{status}</p>
    </main>
  )
}
