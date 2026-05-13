import { Chrome, Github, LogOut, Monitor, PanelLeftClose, PanelLeftOpen, User } from 'lucide-react'
import { OAUTH_GITHUB_URL, OAUTH_GOOGLE_URL, OAUTH_MICROSOFT_URL } from '../../utils/constants'
import type { AuthUser } from '../../utils/auth'

interface HeaderProps {
  healthStatus: 'checking' | 'healthy' | 'down'
  isSidebarCollapsed: boolean
  onToggleSidebar: () => void
  authUser: AuthUser | null
  authReady: boolean
  onLogout: () => void
}

const Header = ({
  healthStatus,
  isSidebarCollapsed,
  onToggleSidebar,
  authUser,
  authReady,
  onLogout,
}: HeaderProps) => {
  return (
    <header className="app-topbar">
      <div className="app-topbar-left">
        <button
          type="button"
          className="app-icon-button"
          onClick={onToggleSidebar}
          aria-label={isSidebarCollapsed ? 'Etendre le menu' : 'Replier le menu'}
        >
          {isSidebarCollapsed ? <PanelLeftOpen size={18} /> : <PanelLeftClose size={18} />}
        </button>
        <div>
          <p className="app-topbar-brand">Studio Musical Pro</p>
          <p className="app-topbar-tagline">Un studio intelligent pour creer, convertir et partager.</p>
        </div>
      </div>

      <div className="app-topbar-center">
        <input
          type="search"
          placeholder="Rechercher un projet, un fichier, une conversion..."
          className="app-search"
        />
      </div>

      <div className="app-topbar-right">
        <div className="app-status-pill">
          {healthStatus === 'checking' && 'Verification backend'}
          {healthStatus === 'healthy' && 'Backend en ligne'}
          {healthStatus === 'down' && 'Backend hors ligne'}
        </div>
        {!authReady && <div className="app-status-pill">Connexion...</div>}
        {authReady && authUser ? (
          <div className="app-auth">
            <div className="app-auth-user">
              {authUser.picture ? (
                <img src={authUser.picture} alt="Profil" className="app-avatar" />
              ) : (
                <span className="app-avatar app-avatar-fallback">
                  <User size={14} />
                </span>
              )}
              <div>
                <p className="app-auth-name">{authUser.name ?? 'Utilisateur'}</p>
                <p className="app-auth-email">{authUser.email ?? 'Connecte'}</p>
              </div>
            </div>
            <button type="button" className="app-button" onClick={onLogout}>
              <LogOut size={14} />
              Deconnexion
            </button>
          </div>
        ) : (
          <div className="app-auth-actions">
            <a className="app-button" href={OAUTH_GOOGLE_URL}>
              <Chrome size={16} />
              Google
            </a>
            <a className="app-button" href={OAUTH_GITHUB_URL}>
              <Github size={16} />
              GitHub
            </a>
            <a className="app-button" href={OAUTH_MICROSOFT_URL}>
              <Monitor size={16} />
              Microsoft
            </a>
          </div>
        )}
      </div>
    </header>
  )
}

export default Header
