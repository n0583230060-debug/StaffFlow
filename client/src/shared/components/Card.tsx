import type { ReactNode } from 'react'
import styles from './Card.module.css'

interface CardProps {
  title?: string
  description?: string
  /** On the other side of the title, such as "* שדה חובה" or a switch. */
  aside?: ReactNode
  children?: ReactNode
  /** Used by the screen for its own layout inside the card. */
  className?: string
}

/** A white block on the page, with an optional h2 title. */
export function Card({ title, description, aside, children, className }: CardProps) {
  const head = title && (
    <div className={styles.head}>
      <div>
        <h2>{title}</h2>
        {description && <span className={styles.description}>{description}</span>}
      </div>
      {aside}
    </div>
  )
  return (
    <section className={[styles.card, className].filter(Boolean).join(' ')}>
      {head}
      {children}
    </section>
  )
}

interface EmptyStateProps {
  /** What is missing, in one line: "אין עובדת שמתאימה לסינון". */
  title: string
  /** What to do now, as one button: "ניקוי הסינון". */
  action?: ReactNode
}

export function EmptyState({ title, action }: EmptyStateProps) {
  return (
    <section className={`${styles.card} ${styles.empty}`} role="status">
      <b className={styles.emptyTitle}>{title}</b>
      {action}
    </section>
  )
}
