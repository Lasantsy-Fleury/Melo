import { useEffect, useMemo, useState } from 'react'
import { deleteOutput, listOutputs } from '../../services/outputsApi'
import { useToast } from '../../hooks/useToast'
import { useApi } from '../../hooks/useApi'
import type { OutputFileEntry, OutputType } from '../../types/api.types'
import { formatBytes } from '../../utils/formatters'
import { API_URL } from '../../utils/constants'
import AudioWaveform from '../Audio/AudioWaveform'
import AudioPlayer from '../Audio/AudioPlayer'
import type { AudioTrack } from '../Audio/AudioPlayer'

const OutputFilterOptions: { value: OutputType | 'all'; label: string }[] = [
  { value: 'all', label: 'Tous' },
  { value: 'midi', label: 'MIDI' },
  { value: 'audio', label: 'MP3/WAV' },
  { value: 'musicxml', label: 'MusicXML' },
  { value: 'pdf', label: 'PDF' },
  { value: 'image', label: 'Images' },
]

const OutputsLibrary = () => {
  const { execute, loading } = useApi(listOutputs)
  const { notifyError, notifySuccess } = useToast()
  const [files, setFiles] = useState<OutputFileEntry[]>([])
  const [filter, setFilter] = useState<OutputType | 'all'>('all')
  const [selected, setSelected] = useState<OutputFileEntry | null>(null)

  const refresh = async () => {
    const response = await execute()
    if (response) {
      setFiles(response)
    }
  }

  useEffect(() => {
    void refresh()
  }, [])

  const handleDelete = async (filename: string) => {
    try {
      await deleteOutput(filename)
      notifySuccess('Fichier supprime.')
      setFiles((prev) => prev.filter((item) => item.name !== filename))
      if (selected?.name === filename) {
        setSelected(null)
      }
    } catch {
      notifyError('Suppression impossible.')
    }
  }

  const filteredFiles = useMemo(() => {
    if (filter === 'all') return files
    return files.filter((file) => file.type === filter)
  }, [files, filter])

  const audioTracks: AudioTrack[] = useMemo(() => {
    return files
      .filter((file) => file.type === 'audio')
      .map((file) => ({
        id: file.name,
        label: file.name,
        url: `${API_URL}${file.download_url}`,
        type: 'mp3',
      }))
  }, [files])

  return (
    <div className="space-y-6">
      <div className="glass-card space-y-4 p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <h2 className="text-lg font-semibold">Bibliotheque</h2>
          <button
            type="button"
            onClick={refresh}
            className="rounded-full border border-white/30 px-4 py-2 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
          >
            Rafraichir
          </button>
        </div>

        <div className="flex flex-wrap gap-3 text-sm">
          {OutputFilterOptions.map((option) => (
            <button
              key={option.value}
              type="button"
              onClick={() => setFilter(option.value)}
              className={`rounded-full border px-4 py-2 text-xs font-semibold transition ${
                filter === option.value
                  ? 'border-white/60 bg-white/20 text-white'
                  : 'border-white/20 bg-white/10 text-white/70 hover:border-white/40'
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>

        {loading ? (
          <p className="text-sm text-white/60">Chargement...</p>
        ) : filteredFiles.length === 0 ? (
          <p className="text-sm text-white/60">Aucun fichier disponible.</p>
        ) : (
          <div className="space-y-3">
            {filteredFiles.map((file) => (
              <div
                key={file.name}
                className="rounded-2xl border border-white/15 bg-white/10 px-4 py-3 text-sm"
              >
                <div className="flex items-start justify-between gap-3">
                  <button type="button" onClick={() => setSelected(file)} className="text-left">
                    <p className="font-semibold text-white">{file.name}</p>
                    <p className="text-xs text-white/60">
                      {(file.type ?? 'unknown').toUpperCase()} · {formatBytes(file.size)} ·{' '}
                      {new Date(file.created_at).toLocaleString()}
                    </p>
                  </button>
                  <div className="flex flex-wrap gap-2">
                    <a
                      href={`${API_URL}${file.download_url}`}
                      className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                    >
                      Telecharger
                    </a>
                    <button
                      type="button"
                      onClick={() => handleDelete(file.name)}
                      className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                    >
                      Supprimer
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {selected && selected.type === 'audio' && (
        <AudioWaveform url={`${API_URL}${selected.download_url}`} title={selected.name} />
      )}

      {audioTracks.length > 0 && (
        <AudioPlayer tracks={audioTracks} />
      )}
    </div>
  )
}

export default OutputsLibrary
