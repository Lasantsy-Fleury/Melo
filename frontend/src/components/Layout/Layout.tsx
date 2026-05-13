import type { PropsWithChildren } from 'react'

const Layout = ({ children }: PropsWithChildren) => {
  return (
    <div className="app-root">
      <div className="app-background" />
      <div className="app-noise" />
      <main className="app-container">{children}</main>
    </div>
  )
}

export default Layout
