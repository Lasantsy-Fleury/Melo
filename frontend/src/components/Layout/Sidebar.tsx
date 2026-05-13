import {
  BookOpen,
  LibraryBig,
  Mic2,
  Music2,
  SlidersHorizontal,
} from 'lucide-react'
import type { TabItem, TabKey } from '../../types/api.types'

interface SidebarProps {
  collapsed: boolean
  activeTab: TabKey
  tabs: TabItem[]
  onTabChange: (tab: TabKey) => void
  onToggle: () => void
}

const tabIcon = (key: TabKey) => {
  switch (key) {
    case 'notes':
      return <BookOpen size={18} />
    case 'partition':
      return <Music2 size={18} />
    case 'transcription':
      return <Mic2 size={18} />
    case 'midi':
      return <SlidersHorizontal size={18} />
    case 'library':
      return <LibraryBig size={18} />
    default:
      return <Music2 size={18} />
  }
}

const Sidebar = ({ collapsed, activeTab, tabs, onTabChange, onToggle }: SidebarProps) => {
  return (
    <aside className={`app-sidebar ${collapsed ? 'is-collapsed' : ''}`}>
      <div className="sidebar-header">
        <div className="sidebar-brand">
          <span className="sidebar-mark">SM</span>
          {!collapsed && (
            <div>
              <p className="sidebar-title">Studio Musical</p>
              <p className="sidebar-subtitle">Creative Suite</p>
            </div>
          )}
        </div>
        <button
          type="button"
          className="sidebar-toggle"
          onClick={onToggle}
          aria-label={collapsed ? 'Etendre le menu' : 'Replier le menu'}
        >
          {collapsed ? '>>' : '<<'}
        </button>
      </div>

      <nav className="sidebar-nav">
        {tabs.map((tab) => {
          const isActive = tab.key === activeTab
          return (
            <button
              key={tab.key}
              type="button"
              onClick={() => onTabChange(tab.key)}
              className={`sidebar-item ${isActive ? 'is-active' : ''}`}
              data-tooltip={tab.label}
            >
              <span className="sidebar-icon">{tabIcon(tab.key)}</span>
              {!collapsed && (
                <span className="sidebar-label">
                  <span className="sidebar-label-title">{tab.label}</span>
                  <span className="sidebar-label-subtitle">{tab.description}</span>
                </span>
              )}
            </button>
          )
        })}
      </nav>

      <div className="sidebar-footer">
        <div className="sidebar-hint">
          <span className="sidebar-hint-title">Astuce</span>
          {!collapsed && (
            <span className="sidebar-hint-text">Appuyez sur / pour rechercher</span>
          )}
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
