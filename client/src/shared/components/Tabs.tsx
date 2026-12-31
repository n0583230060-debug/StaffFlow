import type { ReactNode } from 'react'
import { Tab, TabList, TabPanel, Tabs as AriaTabs, type Key } from 'react-aria-components'
import styles from './Choice.module.css'

interface TabsProps<T extends string> {
  ariaLabel: string
  tabs: { id: T; label: string; content: ReactNode }[]
  /** The open tab. Kept in the address of the page by the screen, so it stays after a refresh. */
  value: T
  onChange: (id: T) => void
}

export function Tabs<T extends string>({ ariaLabel, tabs, value, onChange }: TabsProps<T>) {
  return (
    <AriaTabs
      className={styles.tabs}
      selectedKey={value}
      onSelectionChange={(key: Key) => {
        const chosen = tabs.find((tab) => tab.id === key)
        if (chosen) onChange(chosen.id)
      }}
    >
      <TabList className={styles.tabList} aria-label={ariaLabel}>
        {tabs.map((tab) => (
          <Tab key={tab.id} id={tab.id} className={styles.tab}>
            {tab.label}
          </Tab>
        ))}
      </TabList>
      {tabs.map((tab) => (
        <TabPanel key={tab.id} id={tab.id} className={styles.panel}>
          {tab.content}
        </TabPanel>
      ))}
    </AriaTabs>
  )
}
