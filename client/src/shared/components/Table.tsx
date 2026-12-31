import type { ReactNode } from 'react'
import styles from './Table.module.css'

export interface Column<Row> {
  id: string
  label: string
  cell: (row: Row) => ReactNode
}

interface TableProps<Row> {
  /** Names the table for screen readers. */
  label: string
  columns: Column<Row>[]
  rows: Row[]
  rowKey: (row: Row) => string
  /** A row that opens a card gets the hover color of the design. */
  rowsOpen?: boolean
}

/**
 * A plain HTML table: the rows hold links and buttons, so moving inside it is by Tab.
 * The frame scrolls sideways on a narrow screen, and can be scrolled by the keyboard.
 */
export function Table<Row>({ label, columns, rows, rowKey, rowsOpen }: TableProps<Row>) {
  return (
    <div className={styles.wrap} role="region" aria-label={label} tabIndex={0}>
      <table className={styles.table}>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c.id} scope="col">
                {c.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={rowKey(row)} data-go={rowsOpen || undefined}>
              {columns.map((c) => (
                <td key={c.id}>{c.cell(row)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
