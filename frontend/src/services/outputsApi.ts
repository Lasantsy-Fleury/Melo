import { apiClient } from './api'
import type { OutputFileEntry } from '../types/api.types'

interface OutputsResponse {
  files: OutputFileEntry[]
}

export const listOutputs = async (): Promise<OutputFileEntry[]> => {
  const response = await apiClient.get<OutputsResponse>('/list-outputs')
  return response.data.files
}

export const deleteOutput = async (filename: string) => {
  const response = await apiClient.delete(`/outputs/${filename}`)
  return response.data
}
