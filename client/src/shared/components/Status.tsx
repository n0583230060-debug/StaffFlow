import type { ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import styles from './Card.module.css'
import { Icon, type IconName } from './Icon'

interface AlertBannerProps {
  /** error: something waits for care, it stays until it is fixed. success: all is in order. */
  tone: 'error' | 'success'
  title: string
  children?: ReactNode
  /** One button that fixes it, such as "בחירת מחליפה". */
  action?: ReactNode
}

/** A message that stays on the screen. Not only color: an icon and words. */
export function AlertBanner({ tone, title, children, action }: AlertBannerProps) {
  const isError = tone === 'error'
  return (
    <div
      className={[styles.banner, isError && styles.error].filter(Boolean).join(' ')}
      role={isError ? 'alert' : 'status'}
    >
      <Icon name={isError ? 'warn' : 'check'} />
      <div className={styles.text}>
        <b className={styles.bannerTitle}>{title}</b>
        {children}
      </div>
      {action}
    </div>
  )
}

interface TagProps {
  tone?: 'default' | 'alert' | 'muted'
  icon?: IconName
  children: ReactNode
}

export function Tag({ tone = 'default', icon, children }: TagProps) {
  // an alert tag always has the warning icon, so it is not only color
  const shown = icon ?? (tone === 'alert' ? 'warn' : undefined)
  const toneClass = { default: undefined, alert: styles.tagAlert, muted: styles.tagMuted }[tone]
  return (
    <span className={[styles.tag, toneClass].filter(Boolean).join(' ')}>
      {shown && <Icon name={shown} size={16} />}
      {children}
    </span>
  )
}

interface SkeletonProps {
  /** How many lines of text are coming. */
  lines?: number
  height?: number
}

/** While a list loads. Screen readers hear "טוענים…" once, not the blocks. */
export function Skeleton({ lines = 3, height = 20 }: SkeletonProps) {
  const { t } = useTranslation()
  return (
    <div className={styles.loading} role="status" aria-busy="true">
      <span className={styles.hidden}>{t('common.loading')}</span>
      {Array.from({ length: lines }, (_, i) => (
        <span
          key={i}
          className={styles.skeleton}
          aria-hidden="true"
          style={{ height, width: i === lines - 1 && lines > 1 ? '60%' : '100%' }}
        />
      ))}
    </div>
  )
}
