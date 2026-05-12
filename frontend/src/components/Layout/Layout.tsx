import type { PropsWithChildren } from 'react'

const Layout = ({ children }: PropsWithChildren) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-[#667eea] via-[#6c6fe8] to-[#764ba2] text-white">
      <div className="relative isolate overflow-hidden">
        <div className="pointer-events-none absolute -left-32 -top-32 h-72 w-72 rounded-full bg-white/20 blur-3xl" />
        <div className="pointer-events-none absolute bottom-0 right-0 h-96 w-96 rounded-full bg-fuchsia-300/20 blur-3xl" />
        <main className="relative mx-auto flex min-h-screen max-w-6xl flex-col gap-10 px-6 py-12 font-display">
          {children}
        </main>
      </div>
    </div>
  )
}

export default Layout
