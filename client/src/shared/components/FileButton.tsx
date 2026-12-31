import { useId, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { FileTrigger } from 'react-aria-components'
import { Button, type ButtonVariant } from './Button'
import fieldStyles from './Field.module.css'
import styles from './FileButton.module.css'
import type { IconName } from './Icon'

interface FileButtonProps {
  label: string
  /** File endings, such as ['.pdf', '.jpg', '.png']. */
  accept: string[]
  maxMb?: number
  onSelect: (file: File) => void
  variant?: ButtonVariant
  icon?: IconName
  isDisabled?: boolean
  /** On a phone, opens the camera, for a photo of a document. */
  capture?: boolean
}

/** Checks only the format: type and size. The server decides the rest. */
export function fileProblem(file: File, accept: string[], maxMb: number): 'type' | 'size' | null {
  const name = file.name.toLowerCase()
  const okType = accept.some((a) => name.endsWith(a) || (a === '.jpg' && name.endsWith('.jpeg')))
  if (!okType) return 'type'
  if (file.size > maxMb * 1024 * 1024) return 'size'
  return null
}

/** A button that opens the file picker. A wrong file shows the reason under the button. */
export function FileButton({
  label,
  accept,
  maxMb = 10,
  onSelect,
  variant,
  icon,
  isDisabled,
  capture,
}: FileButtonProps) {
  const { t } = useTranslation()
  const [error, setError] = useState<string | null>(null)
  const errorId = useId()

  const choose = (files: FileList | null) => {
    const file = files?.[0]
    if (!file) return
    const problem = fileProblem(file, accept, maxMb)
    if (problem === 'type') {
      const types = accept.map((a) => a.replace('.', '').toUpperCase()).join(', ')
      setError(t('validation.fileType', { types }))
    } else if (problem === 'size') setError(t('validation.fileSize', { mb: maxMb }))
    else {
      setError(null)
      onSelect(file)
    }
  }

  return (
    <span className={styles.file}>
      <FileTrigger
        acceptedFileTypes={accept}
        onSelect={choose}
        defaultCamera={capture ? 'environment' : undefined}
      >
        <Button
          variant={variant}
          icon={icon}
          isDisabled={isDisabled}
          aria-describedby={error ? errorId : undefined}
        >
          {label}
        </Button>
      </FileTrigger>
      {error && (
        <span id={errorId} className={fieldStyles.error} role="alert">
          {error}
        </span>
      )}
    </span>
  )
}
