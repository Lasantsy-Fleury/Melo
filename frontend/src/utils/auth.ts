export interface AuthTokens {
  accessToken: string
  refreshToken: string
  provider: string
  expiresIn?: number
}

export interface AuthUser {
  name?: string
  email?: string
  picture?: string
  provider?: string
}

interface AuthState {
  tokens: AuthTokens
  user?: AuthUser
}

const AUTH_KEY = 'melo:auth'

const readAuthState = (): AuthState | null => {
  try {
    const stored = window.localStorage.getItem(AUTH_KEY)
    if (!stored) return null
    return JSON.parse(stored) as AuthState
  } catch {
    return null
  }
}

export const getAuthState = (): AuthState | null => readAuthState()

export const setAuthTokens = (tokens: AuthTokens) => {
  const current = readAuthState()
  const nextState: AuthState = { tokens, user: current?.user }
  window.localStorage.setItem(AUTH_KEY, JSON.stringify(nextState))
  return nextState
}

export const setAuthUser = (user: AuthUser) => {
  const current = readAuthState()
  if (!current) return null
  const nextState: AuthState = { ...current, user }
  window.localStorage.setItem(AUTH_KEY, JSON.stringify(nextState))
  return nextState
}

export const clearAuthState = () => {
  window.localStorage.removeItem(AUTH_KEY)
}
