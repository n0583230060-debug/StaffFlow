// 11 (FormField) and .claude/rules/client-ux.md: a star for required, a hint, and the error under the field
import { render, screen } from '@testing-library/react'
import { fileProblem } from './FileButton'
import { TextField } from './TextField'

test('a required field has a star and is marked required for screen readers', () => {
  render(<TextField label="שם פרטי" isRequired />)
  const input = screen.getByRole('textbox', { name: /שם פרטי/ })
  expect(input).toBeRequired()
  expect(screen.getByText('שם פרטי').className).toMatch(/required/)
})

test('a field that is not required has no star', () => {
  render(<TextField label="מייל" />)
  expect(screen.getByText('מייל').className).not.toMatch(/required/)
})

test('the error is under the field, marks it invalid and is read with it', () => {
  render(<TextField label="טלפון" error="מספר הטלפון לא תקין. לדוגמה: 050-1234567" />)
  const input = screen.getByRole('textbox', { name: 'טלפון' })
  expect(input).toHaveAttribute('aria-invalid', 'true')
  expect(input).toHaveAccessibleDescription('מספר הטלפון לא תקין. לדוגמה: 050-1234567')
  expect(screen.getByRole('alert')).toHaveTextContent('מספר הטלפון לא תקין')
})

test('the hint is read with the field', () => {
  render(<TextField label="מייל" description="לשליחת הודעות על החלפות" />)
  expect(screen.getByRole('textbox', { name: 'מייל' })).toHaveAccessibleDescription(
    'לשליחת הודעות על החלפות',
  )
})

test('a file is checked by type and by size only', () => {
  const file = (name: string, size: number) => new File([new Uint8Array(size)], name)
  const accept = ['.pdf', '.jpg', '.png']
  expect(fileProblem(file('id.PDF', 10), accept, 10)).toBeNull()
  expect(fileProblem(file('photo.jpeg', 10), accept, 10)).toBeNull()
  expect(fileProblem(file('list.xlsx', 10), accept, 10)).toBe('type')
  expect(fileProblem(file('big.pdf', 10 * 1024 * 1024 + 1), accept, 10)).toBe('size')
})
