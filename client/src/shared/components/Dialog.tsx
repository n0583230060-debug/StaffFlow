import { useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { Dialog as AriaDialog, Heading, Modal, ModalOverlay } from 'react-aria-components'
import { Button, IconButton } from './Button'
import styles from './Dialog.module.css'

interface DialogProps {
  title: string
  isOpen: boolean
  /** Called when the window should close: X, "ביטול", Esc, or after "סגירה בלי שמירה". */
  onClose: () => void
  children: ReactNode
  /** The main buttons, after "ביטול". */
  actions?: ReactNode
  /** false: no "ביטול" button, for a window that only shows something. */
  cancelLabel?: string | false
  /** There are changes that were not saved: closing asks first. */
  isDirty?: boolean
  /** From the design of each window: 480, 520, 560, 620, 640 or 720. */
  maxWidth?: number
  role?: 'dialog' | 'alertdialog'
}

/** The one window of the system. Focus goes back to where it was when it closes. */
export function Dialog({
  title,
  isOpen,
  onClose,
  children,
  actions,
  cancelLabel,
  isDirty,
  maxWidth = 520,
  role,
}: DialogProps) {
  const { t } = useTranslation()
  const [asking, setAsking] = useState(false)
  const requestClose = () => (isDirty ? setAsking(true) : onClose())

  return (
    <>
      <ModalOverlay
        className={styles.overlay}
        isOpen={isOpen}
        onOpenChange={(open) => !open && requestClose()}
        isKeyboardDismissDisabled={asking}
      >
        <Modal className={styles.modal} style={{ maxWidth }}>
          <AriaDialog className={styles.dialog} role={role}>
            <div className={styles.head}>
              <Heading slot="title">{title}</Heading>
              <IconButton icon="x" label={t('common.close')} onPress={requestClose} />
            </div>
            <div className={styles.body}>{children}</div>
            {(cancelLabel !== false || actions) && (
              <div className={styles.foot}>
                {cancelLabel !== false && (
                  <Button variant="text" onPress={requestClose}>
                    {cancelLabel ?? t('common.cancel')}
                  </Button>
                )}
                {actions}
              </div>
            )}
          </AriaDialog>
        </Modal>
      </ModalOverlay>
      {/* a sibling, not inside the window: Esc closes only the question */}
      {isDirty && (
        <ConfirmDialog
          isOpen={asking}
          title={t('dialog.unsavedTitle')}
          cancelLabel={t('dialog.unsavedStay')}
          confirmLabel={t('dialog.unsavedLeave')}
          onCancel={() => setAsking(false)}
          onConfirm={() => {
            setAsking(false)
            onClose()
          }}
        >
          {t('dialog.unsavedText')}
        </ConfirmDialog>
      )}
    </>
  )
}

interface ConfirmDialogProps {
  isOpen: boolean
  title: string
  /** What will happen, in plain words. */
  children: ReactNode
  confirmLabel: string
  cancelLabel?: string
  onConfirm: () => void
  onCancel: () => void
  /** danger: the button is red, for removing or leaving without saving. */
  tone?: 'danger' | 'primary'
  isPending?: boolean
}

/** A question before an action, as in docs/design/shared/confirm-and-password.html. */
export function ConfirmDialog({
  isOpen,
  title,
  children,
  confirmLabel,
  cancelLabel,
  onConfirm,
  onCancel,
  tone = 'danger',
  isPending,
}: ConfirmDialogProps) {
  return (
    <Dialog
      isOpen={isOpen}
      title={title}
      onClose={onCancel}
      cancelLabel={cancelLabel}
      maxWidth={520}
      role="alertdialog"
      actions={
        <Button variant={tone} onPress={onConfirm} isPending={isPending}>
          {confirmLabel}
        </Button>
      }
    >
      <div className={styles.text}>{children}</div>
    </Dialog>
  )
}
