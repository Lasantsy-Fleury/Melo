import { apiClient } from './api'
import type { PartitionOutputFormat, PartitionProcessResponse } from '../types/api.types'

export const processPartition = async (
  file: File,
  output_format: PartitionOutputFormat,
): Promise<PartitionProcessResponse> => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('output_format', output_format)

  const response = await apiClient.post<PartitionProcessResponse>(
    '/partition/process',
    formData,
  )
  return response.data
}
