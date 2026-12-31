import type { ReactNode } from 'react'
import {
  Button as AriaButton,
  Link as AriaLink,
  type ButtonProps as AriaButtonProps,
  type LinkProps as AriaLinkProps,
} from 'react-aria-components'
import styles from './Button.module.css'
import { Icon, type IconName } from './Icon'

export type ButtonVariant = 'secondary' | 'primary' | 'text' | 'danger' | 'dangerText'

const variantClass: Record<ButtonVariant, string | undefined> = {
  secondary: undefined,
  primary: styles.primary,
  text: styles.text,
  danger: styles.danger,
  dangerText: styles.dangerText,
}

export function buttonClass(variant: ButtonVariant = 'secondary', extra?: string): string {
  return [styles.button, variantClass[variant], extra].filter(Boolean).join(' ')
}

interface ButtonProps extends Omit<AriaButtonProps, 'className' | 'style' | 'children'> {
  variant?: ButtonVariant
  icon?: IconName
  children: ReactNode
}

/** isPending keeps the button in place but blocks a second press, for saving. */
export function Button({ variant, icon, children, ...props }: ButtonProps) {
  return (
    <AriaButton {...props} className={buttonClass(variant)}>
      {icon && <Icon name={icon} />}
      {children}
    </AriaButton>
  )
}

interface LinkButtonProps extends Omit<AriaLinkProps, 'className' | 'style' | 'children'> {
  variant?: ButtonVariant
  icon?: IconName
  children: ReactNode
}

/** A link that looks like a button, for actions that move to another page. */
export function LinkButton({ variant, icon, children, ...props }: LinkButtonProps) {
  return (
    <AriaLink {...props} className={buttonClass(variant)}>
      {icon && <Icon name={icon} />}
      {children}
    </AriaLink>
  )
}

interface IconButtonProps extends Omit<AriaButtonProps, 'className' | 'style' | 'children'> {
  icon: IconName
  /** Read by screen readers and shown when the mouse is on it. */
  label: string
  shape?: 'plain' | 'round'
  onFill?: boolean
}

export function IconButton({ icon, label, shape = 'plain', onFill, ...props }: IconButtonProps) {
  const extra = [styles.icon, styles[shape], onFill && styles.onFill].filter(Boolean).join(' ')
  return (
    <AriaButton {...props} aria-label={label} className={buttonClass('secondary', extra)}>
      <span title={label} style={{ display: 'contents' }}>
        <Icon name={icon} />
      </span>
    </AriaButton>
  )
}
