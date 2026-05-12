import axios, { AxiosError } from 'axios'
import type { ApiErrorResponse } from '../types/api.types'
import { API_URL } from '../utils/constants'

export const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 20000,
})

export const extractErrorMessage = (error: unknown): string => {
  if (axios.isAxiosError<ApiErrorResponse>(error)) {
    const axiosError = error as AxiosError<ApiErrorResponse>
    return (
      axiosError.response?.data?.detail ||
      axiosError.response?.data?.message ||
      axiosError.message ||
      'Request failed'
    )
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'Unexpected error'
}
