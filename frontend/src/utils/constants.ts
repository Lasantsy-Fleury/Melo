import type { TabItem } from '../types/api.types'

export const API_URL =
  import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

export const OAUTH_GOOGLE_URL = `${API_URL}/auth/google`
export const OAUTH_GITHUB_URL = `${API_URL}/auth/github`
export const OAUTH_MICROSOFT_URL = `${API_URL}/auth/microsoft`

export const TAB_ITEMS: TabItem[] = [
  {
    key: 'notes',
    label: 'Conversion Notes',
    description: 'Convertir des notes ou sequences en solfa/solfege.',
  },
  {
    key: 'partition',
    label: 'Partition -> Musique',
    description: 'Analyser une partition image vers solfa ou MIDI.',
  },
  {
    key: 'transcription',
    label: 'Transcription Audio',
    description: 'Transcrire un MP3 en sequence solfa.',
  },
  {
    key: 'midi',
    label: 'MIDI Studio',
    description: 'Edition solfa avancee, MIDI et MP3.',
  },
  {
    key: 'library',
    label: 'Bibliotheque',
    description: 'Lister et ecouter les fichiers generes.',
  },
]

export const ACCEPTED_UPLOAD_TYPES = [
  'application/pdf',
  'image/jpeg',
  'image/png',
  'audio/mpeg',
]

export const DEFAULT_TEMPO = 120
export const MIN_TEMPO = 60
export const MAX_TEMPO = 180
