import type { ReactNode } from 'react'
import { Label, Text } from 'react-aria-components'
import styles from './Field.module.css'

/** What every field in the system takes: one label, a star when required, a hint and an error. */
export interface FieldProps {
  label: string
  description?: string
  /** The message under the field. When set the field is marked invalid. */
  error?: string
  isRequired?: boolean
  isDisabled?: boolean
}

interface FormFieldProps extends Pick<
  FieldProps,
  'label' | 'description' | 'error' | 'isRequired'
> {
  children: ReactNode
  /** When the label is not for an input (a group of buttons), it is a plain text that names the group. */
  labelId?: string
}

/**
 * The inside of every field: label with the star, the control, the hint and the error.
 * Placed inside a React Aria field (TextField, Select...), which links them for screen readers.
 */
export function FormField({
  label,
  description,
  error,
  isRequired,
  children,
  labelId,
}: FormFieldProps) {
  const labelClass = [styles.label, isRequired && styles.required].filter(Boolean).join(' ')
  return (
    <>
      {labelId ? (
        <span id={labelId} className={labelClass}>
          {label}
        </span>
      ) : (
        <Label className={labelClass}>{label}</Label>
      )}
      {children}
      {description && (
        <Text slot="description" className={styles.description}>
          {description}
        </Text>
      )}
      {error && (
        <Text slot="errorMessage" className={styles.error} role="alert">
          {error}
        </Text>
      )}
    </>
  )
}
