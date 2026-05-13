import { apiClient } from './api'
import type { OMRExtractResponse } from '../types/api.types'

export const extractOmr = async (
  file: File,
  method: 'ocr' | 'contour' = 'ocr',
): Promise<OMRExtractResponse> => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('method', method)

  const response = await apiClient.post<OMRExtractResponse>('/omr/extract', formData)
  return response.data
}
