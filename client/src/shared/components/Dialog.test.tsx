// 7.1 and .claude/rules/client-ux.md: a window closes by X, "ביטול" and Esc, gives the focus back,
// and asks before closing when there are changes that were not saved
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { Dialog } from './Dialog'

function Opener({ isDirty = false }: { isDirty?: boolean }) {
  const [open, setOpen] = useState(false)
  return (
    <>
      <button onClick={() => setOpen(true)}>open</button>
      <Dialog title="window" isOpen={open} onClose={() => setOpen(false)} isDirty={isDirty}>
        <input aria-label="field" />
      </Dialog>
    </>
  )
}

async function openIt(isDirty?: boolean) {
  const user = userEvent.setup()
  render(<Opener isDirty={isDirty} />)
  await user.click(screen.getByRole('button', { name: 'open' }))
  expect(await screen.findByRole('dialog', { name: 'window' })).toBeInTheDocument()
  return user
}

test('the window closes by the X button', async () => {
  const user = await openIt()
  await user.click(screen.getByRole('button', { name: 'סגירה' }))
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
})

test('the window closes by the cancel button', async () => {
  const user = await openIt()
  await user.click(screen.getByRole('button', { name: 'ביטול' }))
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
})

test('the window closes by Esc, and the focus goes back to the button that opened it', async () => {
  const user = await openIt()
  await user.keyboard('{Escape}')
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  await waitFor(() => expect(screen.getByRole('button', { name: 'open' })).toHaveFocus())
})

test('with unsaved changes, closing asks first, and "חזרה לעריכה" keeps the window', async () => {
  const user = await openIt(true)
  await user.keyboard('{Escape}')
  const ask = await screen.findByRole('alertdialog', { name: 'לסגור בלי לשמור?' })
  expect(ask).toHaveTextContent('יש שינויים שעוד לא נשמרו.')
  await user.click(screen.getByRole('button', { name: 'חזרה לעריכה' }))
  await waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument())
  expect(screen.getByRole('dialog', { name: 'window' })).toBeInTheDocument()
})

test('with unsaved changes, "סגירה בלי שמירה" closes the window', async () => {
  const user = await openIt(true)
  await user.click(screen.getByRole('button', { name: 'ביטול' }))
  await user.click(await screen.findByRole('button', { name: 'סגירה בלי שמירה' }))
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
})

test('Esc while the question is open closes only the question, and the window stays', async () => {
  const user = await openIt(true)
  await user.keyboard('{Escape}')
  await screen.findByRole('alertdialog', { name: 'לסגור בלי לשמור?' })
  await user.keyboard('{Escape}')
  await waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument())
  expect(screen.getByRole('dialog', { name: 'window' })).toBeInTheDocument()
})
