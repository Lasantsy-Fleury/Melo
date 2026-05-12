import type { TabItem } from '../types/api.types'

export const API_URL =
  import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

export const TAB_ITEMS: TabItem[] = [
  {
    key: 'notes',
    label: 'Conversion Notes',
    description: 'Convertir des notes ou sequences en solfa/solfege.',
  },
  {
    key: 'midi',
    label: 'MIDI Studio',
    description: 'Generer, lire, et convertir des fichiers MIDI.',
  },
  {
    key: 'files',
    label: 'Gestion Fichiers',
    description: 'Uploader des PDF, images, et MP3.',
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
