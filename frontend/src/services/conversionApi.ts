import { apiClient } from './api'
import type {
  ConversionResponse,
  HealthResponse,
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
