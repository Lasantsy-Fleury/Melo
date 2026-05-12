import { motion } from 'framer-motion'
import type { TabItem, TabKey } from '../../types/api.types'

interface HeaderProps {
  activeTab: TabKey
  tabs: TabItem[]
  onTabChange: (tab: TabKey) => void
  healthStatus: 'checking' | 'healthy' | 'down'
}

const Header = ({ activeTab, tabs, onTabChange, healthStatus }: HeaderProps) => {
  return (
    <header className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.25em] text-white/70">
            Studio Musical
          </p>
          <h1 className="mt-3 text-3xl font-semibold leading-tight sm:text-4xl">
            Un studio intelligent pour transformer notes, sequences, et MIDI.
          </h1>
        </div>
        <div className="rounded-full border border-white/30 bg-white/10 px-4 py-2 text-xs font-semibold uppercase tracking-[0.2em] text-white/80">
          {healthStatus === 'checking' && 'Verification backend'}
          {healthStatus === 'healthy' && 'Backend en ligne'}
          {healthStatus === 'down' && 'Backend hors ligne'}
        </div>
      </div>

      <div className="grid gap-4 rounded-3xl border border-white/15 bg-white/10 p-4 md:grid-cols-3">
        {tabs.map((tab) => (
          <motion.button
            key={tab.key}
            type="button"
            onClick={() => onTabChange(tab.key)}
            whileHover={{ scale: 1.01 }}
            whileTap={{ scale: 0.98 }}
            className={`rounded-2xl px-5 py-4 text-left transition ${
              activeTab === tab.key
                ? 'bg-white text-[#5f50c8] shadow-lg shadow-black/10'
                : 'bg-white/10 text-white/80 hover:bg-white/20'
            }`}
          >
            <p className="text-sm font-semibold uppercase tracking-[0.2em]">
              {tab.label}
            </p>
            <p className="mt-2 text-xs text-current/80">{tab.description}</p>
          </motion.button>
        ))}
      </div>
    </header>
  )
}

export default Header
