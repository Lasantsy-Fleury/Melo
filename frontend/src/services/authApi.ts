import axios from 'axios'
import { API_URL } from '../utils/constants'

interface LoginResponse {
  access_token: string
  refresh_token: string
  provider: string
  expires_in: number
  user?: {
    name?: string
    email?: string
    picture?: string
    provider?: string
  }
}

export const loginLocal = async (email: string, password: string) => {
  const response = await axios.post<LoginResponse>(`${API_URL}/auth/login`, {
    email,
    password,
  })
  return response.data
}
