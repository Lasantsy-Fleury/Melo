import { apiClient } from './api'
import type { TranscriptionResponse } from '../types/api.types'

export const transcribeAudio = async (file: File): Promise<TranscriptionResponse> => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await apiClient.post<TranscriptionResponse>(
    '/transcribe/audio',
    formData,
  )
  return response.data
}
