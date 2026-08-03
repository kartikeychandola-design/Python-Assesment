import type { ReactNode } from 'react'

interface AppShellProps {
  title: string
  children: ReactNode
}

export function AppShell({ title, children }: AppShellProps) {
  return (
    <div className="app-shell">
      <header className="app-header">
        <p className="brand">Support Desk</p>
        <h1>{title}</h1>
      </header>
      <main className="app-main">{children}</main>
    </div>
  )
}
