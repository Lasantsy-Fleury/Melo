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

export interface AdvancedMidiResponse {
  success: boolean
  message?: string
  filename: string
  download_url: string
  tempo?: number
}

export interface MidiToMp3Response {
  success: boolean
  message?: string
  output_file?: string
  format?: string
  download_url?: string
}

export interface MidiToSolfaResponse {
  success: boolean
  solfa_sequence: string
}

export interface OMRExtractResponse {
  success: boolean
  solfa_sequence: string
  confidence: number
  message?: string
  image_file?: string
}

export interface TranscriptionResponse {
  success: boolean
  solfa_sequence?: string
  confidence?: number
  message?: string
  audio_file?: string
}

export interface PartitionProcessResponse {
  success: boolean
  solfa_sequence?: string
  structure?: {
    total_notes?: number
    total_measures?: number
  }
  midi_url?: string
  mp3_url?: string
  original_file?: string
}

export interface ExportPdfResponse {
  success: boolean
  message?: string
  download_url?: string
  file?: string
  format?: string
  musicxml_file?: string
  instruction?: string
}

export interface ExportAsciiResponse {
  success: boolean
  ascii_representation?: string
  legend?: string
  full_sequence?: string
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

export type ConversionType =
  | 'note'
  | 'sequence'
  | 'solfa-to-midi'
  | 'midi-to-solfa'

export interface ConversionHistoryEntry {
  id: string
  type: ConversionType
  input: string
  output?: string
  direction?: Direction
  createdAt: string
}

export type TabKey = 'notes' | 'partition' | 'transcription' | 'midi' | 'library'

export type OutputType =
  | 'midi'
  | 'audio'
  | 'musicxml'
  | 'pdf'
  | 'image'
  | 'other'

export interface OutputFileEntry {
  name: string
  size: number
  type: OutputType
  directory: string
  created_at: string
  download_url: string
}

export interface TabItem {
  key: TabKey
  label: string
  description: string
}

export type PartitionOutputFormat = 'solfa' | 'midi' | 'mp3' | 'all'
