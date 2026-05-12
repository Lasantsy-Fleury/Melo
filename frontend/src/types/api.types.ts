export type Direction = 'to_solfege' | 'to_solfa'

export interface ConversionResponse {
  original: string
  converted: string
  direction: Direction
}

export interface SolfaToMidiResponse {
  success: boolean
  filename: string
  download_url: string
}

export interface MidiToSolfaResponse {
  success: boolean
  solfa_sequence: string
}

export interface UploadResponse {
  message: string
  filename: string
  original_name?: string
  size: number
  type?: string
  path?: string
}

export interface HealthResponse {
  status: string
}

export interface ApiErrorResponse {
  detail?: string
  message?: string
}

export interface MidiFileEntry {
  filename: string
  downloadUrl: string
  createdAt: string
}

export interface UploadedFileEntry {
  filename: string
  originalName: string
  size: number
  type: string
  uploadedAt: string
}

export type TabKey = 'notes' | 'midi' | 'files'

export interface TabItem {
  key: TabKey
  label: string
  description: string
}
