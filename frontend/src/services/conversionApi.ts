import { apiClient } from './api'
import type {
  AdvancedMidiResponse,
  ConversionResponse,
  ExportAsciiResponse,
  ExportPdfResponse,
  HealthResponse,
  MidiToMp3Response,
  MidiToSolfaResponse,
  SolfaToMidiResponse,
} from '../types/api.types'

export const checkHealth = async (): Promise<HealthResponse> => {
  const response = await apiClient.get<HealthResponse>('/health')
  return response.data
}

export const convertNote = async (
  note: string,
  direction: string,
): Promise<ConversionResponse> => {
  const response = await apiClient.post<ConversionResponse>('/convert/note', {
    note,
    direction,
  })
  return response.data
}

export const convertSequence = async (
  sequence: string,
  direction: string,
): Promise<ConversionResponse> => {
  const response = await apiClient.post<ConversionResponse>('/convert/sequence', {
    sequence,
    direction,
  })
  return response.data
}

export const solfaToMidi = async (
  solfa_sequence: string,
  tempo: number,
): Promise<SolfaToMidiResponse> => {
  const response = await apiClient.post<SolfaToMidiResponse>(
    '/convert/solfa-to-midi',
    {
      solfa_sequence,
      tempo,
    },
  )
  return response.data
}

export const midiToSolfa = async (
  midi_filename: string,
): Promise<MidiToSolfaResponse> => {
  const response = await apiClient.post<MidiToSolfaResponse>(
    '/convert/midi-to-solfa',
    {
      midi_filename,
    },
  )
  return response.data
}

export const convertAdvancedMidi = async (
  sequence: string,
  tempo: number,
): Promise<AdvancedMidiResponse> => {
  const response = await apiClient.post<AdvancedMidiResponse>(
    '/convert/advanced-midi',
    {
      sequence,
      tempo,
    },
  )
  return response.data
}

export const midiToMp3 = async (
  midi_filename: string,
): Promise<MidiToMp3Response> => {
  const response = await apiClient.post<MidiToMp3Response>('/convert/midi-to-mp3', {
    midi_filename,
  })
  return response.data
}

export const exportPdf = async (
  solfa_sequence: string,
  title: string,
  composer: string,
  format: 'pdf' | 'musicxml',
): Promise<ExportPdfResponse> => {
  const response = await apiClient.post<ExportPdfResponse>('/export/pdf', {
    solfa_sequence,
    title,
    composer,
    format,
  })
  return response.data
}

export const exportAscii = async (
  solfa_sequence: string,
): Promise<ExportAsciiResponse> => {
  const response = await apiClient.post<ExportAsciiResponse>('/export/ascii', {
    solfa_sequence,
  })
  return response.data
}
