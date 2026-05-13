import { useEffect, useState } from 'react'
import { solfaToMidi } from '../../services/conversionApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import { API_URL, DEFAULT_TEMPO, MAX_TEMPO, MIN_TEMPO } from '../../utils/constants'
import type { MidiFileEntry } from '../../types/api.types'
import { addConversionHistory } from '../../utils/history'

interface SolfaToMidiProps {
  disabled?: boolean
  onGenerated: (entry: MidiFileEntry) => void
  prefill?: {
    sequence: string
    tempo: number
  }
}

const SolfaToMidi = ({ disabled = false, onGenerated, prefill }: SolfaToMidiProps) => {
  const [sequence, setSequence] = useState('')
  const [tempo, setTempo] = useState(DEFAULT_TEMPO)
  const [lastFilename, setLastFilename] = useState<string | null>(null)
  const { execute, loading, error } = useApi(solfaToMidi)
  const { notifyError } = useToast()

  useEffect(() => {
    if (!prefill) return
    setSequence(prefill.sequence)
    setTempo(prefill.tempo)
  }, [prefill])

  const handleGenerate = async () => {
    if (!sequence.trim()) {
      notifyError('Veuillez saisir une sequence solfa.')
      return
    }

    const response = await execute(sequence.trim(), tempo)
    if (!response) {
      notifyError(error ?? 'Generation MIDI impossible.')
      return
    }

    if (response.success) {
      setLastFilename(response.filename)
      const downloadUrl = response.download_url.startsWith('http')
        ? response.download_url
        : `${API_URL}${response.download_url}`
      onGenerated({
        filename: response.filename,
        downloadUrl,
        createdAt: new Date().toISOString(),
      })
      addConversionHistory({
        id: crypto.randomUUID(),
        type: 'solfa-to-midi',
        input: sequence.trim(),
        output: response.filename,
        createdAt: new Date().toISOString(),
      })
    }
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">Solfa {'->'} MIDI</h2>
        <p className="text-sm text-white/70">
          Generez un fichier MIDI a partir d'une sequence solfa.
        </p>
      </div>

      <textarea
        value={sequence}
        onChange={(event) => setSequence(event.target.value)}
        placeholder="Ex: do re mi fa sol"
        className="min-h-[110px] w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white placeholder:text-white/50"
        disabled={disabled || loading}
      />

      <div className="space-y-2">
        <label className="text-sm text-white/80">Tempo: {tempo} BPM</label>
        <input
          type="range"
          min={MIN_TEMPO}
          max={MAX_TEMPO}
          value={tempo}
          onChange={(event) => setTempo(Number(event.target.value))}
          className="w-full"
          disabled={disabled || loading}
        />
      </div>

      <button
        type="button"
        onClick={handleGenerate}
        disabled={disabled || loading}
        className="w-full rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
      >
        {loading ? 'Generation...' : 'Generer MIDI'}
      </button>

      {lastFilename && (
        <div className="rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
          Fichier genere: <span className="font-semibold text-white">{lastFilename}</span>
        </div>
      )}
    </div>
  )
}

export default SolfaToMidi
