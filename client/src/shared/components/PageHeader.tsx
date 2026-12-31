import type { ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-aria-components'
import styles from './Header.module.css'

interface PageHeaderProps {
  title: string
  /** One line under the title. */
  description?: ReactNode
  /** The pages above this one, such as "כל העובדות". The page itself is the title. */
  breadcrumbs?: { label: string; href: string }[]
  /** The main buttons of the page, on the other side. */
  actions?: ReactNode
}

export function PageHeader({ title, description, breadcrumbs, actions }: PageHeaderProps) {
  const { t } = useTranslation()
  return (
    <header className={styles.header}>
      <div className={styles.titles}>
        {breadcrumbs && breadcrumbs.length > 0 && (
          <nav aria-label={t('common.breadcrumbs')}>
            <ol className={styles.crumbs}>
              {breadcrumbs.map((b) => (
                <li key={b.href} className={styles.crumb}>
                  <Link href={b.href}>{b.label}</Link>
                </li>
              ))}
            </ol>
          </nav>
        )}
        <h1>{title}</h1>
        {description && <div className={styles.description}>{description}</div>}
      </div>
      {actions && <div className={styles.actions}>{actions}</div>}
    </header>
  )
}
