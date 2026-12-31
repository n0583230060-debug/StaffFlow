import {
  Input,
  TextArea,
  TextField as AriaTextField,
  type TextFieldProps as AriaTextFieldProps,
} from 'react-aria-components'
import styles from './Field.module.css'
import { FormField, type FieldProps } from './FormField'

interface TextFieldProps
  extends FieldProps, Omit<AriaTextFieldProps, 'className' | 'style' | 'children' | 'isInvalid'> {
  placeholder?: string
  /** A few lines, such as notes. */
  multiline?: boolean
  rows?: number
  dir?: 'rtl' | 'ltr' | 'auto'
}

export function TextField({
  label,
  description,
  error,
  isRequired,
  placeholder,
  multiline,
  rows = 2,
  dir,
  ...props
}: TextFieldProps) {
  return (
    <AriaTextField
      {...props}
      isRequired={isRequired}
      isInvalid={Boolean(error)}
      validationBehavior="aria"
      className={styles.field}
    >
      <FormField label={label} description={description} error={error} isRequired={isRequired}>
        {multiline ? (
          <TextArea className={styles.input} rows={rows} placeholder={placeholder} dir={dir} />
        ) : (
          <Input className={styles.input} placeholder={placeholder} dir={dir} />
        )}
      </FormField>
    </AriaTextField>
  )
}
