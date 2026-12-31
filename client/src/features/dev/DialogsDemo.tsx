import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Button } from '../../shared/components/Button'
import { Card } from '../../shared/components/Card'
import { ConfirmDialog, Dialog } from '../../shared/components/Dialog'
import { FileButton } from '../../shared/components/FileButton'
import { TextField } from '../../shared/components/TextField'
import { showToast } from '../../shared/components/Toast'
import styles from './Dev.module.css'

const empty = { current: '', next: '', again: '' }

export function DialogsDemo() {
  const { t } = useTranslation()
  const [open, setOpen] = useState(false)
  const [confirm, setConfirm] = useState(false)
  const [pw, setPw] = useState(empty)
  const [file, setFile] = useState<string | null>(null)
  const dirty = Object.values(pw).some(Boolean)

  const close = () => {
    setOpen(false)
    setPw(empty)
  }

  return (
    <Card title={t('dev.sections.dialogs')}>
      <div className={styles.row}>
        <Button onPress={() => setOpen(true)}>{t('dev.dialogs.open')}</Button>
        <Button variant="dangerText" onPress={() => setConfirm(true)}>
          {t('dev.dialogs.openConfirm')}
        </Button>
        <Button onPress={() => showToast(t('dev.dialogs.toast'))}>
          {t('dev.dialogs.showToast')}
        </Button>
      </div>
      <div className={styles.row}>
        <FileButton
          label={t('dev.files.upload')}
          accept={['.pdf', '.jpg', '.png']}
          onSelect={(f) => setFile(f.name)}
        />
        {file && <span role="status">{t('dev.files.chosen', { name: file })}</span>}
      </div>

      <Dialog
        title={t('dev.dialogs.open')}
        isOpen={open}
        onClose={close}
        isDirty={dirty}
        maxWidth={480}
        actions={
          <Button
            variant="primary"
            onPress={() => {
              close()
              showToast(t('dev.dialogs.saved'))
            }}
          >
            {t('common.save')}
          </Button>
        }
      >
        <TextField
          label={t('dev.dialogs.current')}
          type="password"
          isRequired
          value={pw.current}
          onChange={(v) => setPw({ ...pw, current: v })}
        />
        <TextField
          label={t('dev.dialogs.newPassword')}
          type="password"
          isRequired
          value={pw.next}
          onChange={(v) => setPw({ ...pw, next: v })}
        />
        <TextField
          label={t('dev.dialogs.again')}
          type="password"
          isRequired
          value={pw.again}
          onChange={(v) => setPw({ ...pw, again: v })}
        />
      </Dialog>

      <ConfirmDialog
        isOpen={confirm}
        title={t('dev.dialogs.confirmTitle')}
        confirmLabel={t('dev.dialogs.confirmYes')}
        onCancel={() => setConfirm(false)}
        onConfirm={() => {
          setConfirm(false)
          showToast(t('dev.dialogs.removed'))
        }}
      >
        {t('dev.dialogs.confirmText')}
      </ConfirmDialog>
    </Card>
  )
}
