import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Layout from '../components/Layout/Layout'
import { OAUTH_GITHUB_URL, OAUTH_GOOGLE_URL, OAUTH_MICROSOFT_URL } from '../utils/constants'
import { getAuthState, setAuthTokens, setAuthUser } from '../utils/auth'
import { loginLocal } from '../services/authApi'
import { API_URL } from '../utils/constants'

const LoginPage = () => {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const accessToken = params.get('access_token')
    const refreshToken = params.get('refresh_token')
    const provider = params.get('provider')
    const expiresIn = params.get('expires_in')

    if (accessToken && refreshToken && provider) {
      setAuthTokens({
        accessToken,
        refreshToken,
        provider,
        expiresIn: expiresIn ? Number(expiresIn) : undefined,
      })
      window.history.replaceState({}, '', window.location.pathname)
      navigate('/dashboard', { replace: true })
      return
    }

    const stored = getAuthState()
    if (stored?.tokens?.accessToken) {
      navigate('/dashboard', { replace: true })
    }
  }, [navigate])

  const handleLocalLogin = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setLoading(true)
    try {
      const response = await loginLocal(email, password)
      setAuthTokens({
        accessToken: response.access_token,
        refreshToken: response.refresh_token,
        provider: response.provider,
        expiresIn: response.expires_in,
      })
      if (response.user) {
        setAuthUser(response.user)
      } else {
        const profile = await fetch(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${response.access_token}`,
          },
        })
        if (profile.ok) {
          const data = await profile.json()
          setAuthUser(data)
        }
      }
      navigate('/dashboard', { replace: true })
    } catch {
      setError('Identifiants invalides. Veuillez reessayer.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="auth-shell">
        <div className="auth-card">
          <div className="auth-header">
            <p className="auth-overline">Connexion</p>
            <h1 className="auth-title">Accedez a votre studio</h1>
            <p className="auth-subtitle">Connectez-vous via OAuth ou votre compte local.</p>
          </div>

          <div className="auth-actions">
            <a className="app-button" href={OAUTH_GOOGLE_URL}>
              Google
            </a>
            <a className="app-button" href={OAUTH_GITHUB_URL}>
              GitHub
            </a>
            <a className="app-button" href={OAUTH_MICROSOFT_URL}>
              Microsoft
            </a>
          </div>

          <div className="auth-divider">
            <span>Ou connexion locale</span>
          </div>

          <form className="auth-form" onSubmit={handleLocalLogin}>
            <label className="auth-label">
              Email
              <input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="auth-input"
                placeholder="vous@exemple.com"
                required
              />
            </label>
            <label className="auth-label">
              Mot de passe
              <input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                className="auth-input"
                placeholder="********"
                required
              />
            </label>
            {error && <p className="auth-error">{error}</p>}
            <button type="submit" className="app-button app-button-primary" disabled={loading}>
              {loading ? 'Connexion...' : 'Se connecter'}
            </button>
          </form>
        </div>
        <p className="auth-footer">
          Retourner a la <Link to="/">landing page</Link>.
        </p>
      </div>
    </Layout>
  )
}

export default LoginPage
