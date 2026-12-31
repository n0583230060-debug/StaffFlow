import { useTranslation } from 'react-i18next'
import {
  Text,
  UNSTABLE_Toast as AriaToast,
  UNSTABLE_ToastContent as ToastContent,
  UNSTABLE_ToastQueue as ToastQueue,
  UNSTABLE_ToastRegion as AriaToastRegion,
} from 'react-aria-components'
import { IconButton } from './Button'
import { Icon } from './Icon'
import styles from './Toast.module.css'

/** Spec 7.1: a confirmation disappears by itself after 6 seconds. */
export const TOAST_TIMEOUT_MS = 6000

interface ToastContentValue {
  message: string
}

const queue = new ToastQueue<ToastContentValue>({ maxVisibleToasts: 3 })

/**
 * A short confirmation at the top of the screen, such as "השיבוץ נשמר".
 * It stays while the mouse or the keyboard focus is on it. Errors are not toasts: they stay on the screen.
 */
export function showToast(message: string): void {
  queue.add({ message }, { timeout: TOAST_TIMEOUT_MS })
}

/** For tests: removes every toast. */
export function clearToasts(): void {
  queue.clear()
}

/** Placed once, at the root of the app. */
export function ToastRegion() {
  const { t } = useTranslation()
  return (
    <AriaToastRegion queue={queue} className={styles.region} aria-label={t('toast.region')}>
      {({ toast }) => (
        <AriaToast toast={toast} className={styles.toast}>
          <Icon name="check" />
          <ToastContent className={styles.content}>
            <Text slot="title" className={styles.message}>
              {toast.content.message}
            </Text>
          </ToastContent>
          <IconButton slot="close" icon="x" label={t('common.close')} onFill />
        </AriaToast>
      )}
    </AriaToastRegion>
  )
}
