import type { AxiosProgressEvent } from 'axios'
import { apiClient } from './api'
import type { UploadResponse } from '../types/api.types'
import { API_URL } from '../utils/constants'

export const uploadFile = async (
  file: File,
  onProgress: (progress: number) => void,
): Promise<UploadResponse> => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await apiClient.post<UploadResponse>('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (event: AxiosProgressEvent) => {
      if (!event.total) return
      const value = Math.round((event.loaded / event.total) * 100)
      onProgress(value)
    },
  })

  return response.data
}

export const buildDownloadUrl = (filename: string): string => {
  return `${API_URL}/download/${filename}`
}
