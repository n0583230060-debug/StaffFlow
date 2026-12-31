import { useTranslation } from 'react-i18next'
import { Button, IconButton, LinkButton } from '../../shared/components/Button'
import { Card } from '../../shared/components/Card'
import styles from './Dev.module.css'

export function ButtonsDemo() {
  const { t } = useTranslation()
  return (
    <Card title={t('dev.sections.buttons')}>
      <span className={styles.caption}>{t('dev.states.normal')}</span>
      <div className={styles.row}>
        <Button variant="primary">{t('dev.buttons.primary')}</Button>
        <Button>{t('dev.buttons.secondary')}</Button>
        <LinkButton href="/">{t('dev.buttons.report')}</LinkButton>
        <Button variant="text">{t('dev.buttons.text')}</Button>
        <Button variant="text">{t('dev.buttons.addShift')}</Button>
        <Button variant="danger">{t('dev.buttons.danger')}</Button>
        <Button variant="dangerText">{t('dev.buttons.dangerText')}</Button>
      </div>
      <span className={styles.caption}>{t('dev.states.disabled')}</span>
      <div className={styles.row}>
        <Button variant="primary" isDisabled>
          {t('common.save')}
        </Button>
        <Button isDisabled>{t('dev.buttons.secondary')}</Button>
        <Button variant="primary" isPending>
          {t('dev.states.pending')}
        </Button>
      </div>
      <span className={styles.caption}>{t('dev.icons.add')}</span>
      <div className={styles.row}>
        <IconButton icon="plus" label={t('dev.icons.add')} shape="round" />
        <IconButton icon="minus" label={t('dev.icons.remove')} shape="round" />
        <IconButton icon="right" label={t('dev.icons.previous')} />
        <IconButton icon="left" label={t('dev.icons.next')} />
        <IconButton icon="print" label={t('dev.icons.print')} />
        <IconButton icon="x" label={t('common.close')} />
      </div>
    </Card>
  )
}
