import { useForm } from 'react-hook-form'
import { useEffect, useState } from 'react'
import { convertAdvancedMidi, midiToMp3 } from '../../services/conversionApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import type { MidiFileEntry } from '../../types/api.types'
import { API_URL, MAX_TEMPO, MIN_TEMPO } from '../../utils/constants'
import { addConversionHistory } from '../../utils/history'

interface AdvancedMidiFormValues {
  sequence: string
  tempo: number
  output: 'midi' | 'mp3'
}

interface AdvancedMidiStudioProps {
  disabled?: boolean
  onMidiGenerated: (entry: MidiFileEntry) => void
  onMp3Generated: (filename: string, url: string) => void
  prefill?: {
    sequence: string
    tempo: number
  }
}

const AdvancedMidiStudio = ({
  disabled = false,
  onMidiGenerated,
  onMp3Generated,
  prefill,
}: AdvancedMidiStudioProps) => {
  const { register, handleSubmit, watch, reset } = useForm<AdvancedMidiFormValues>({
    defaultValues: {
      tempo: 120,
      output: 'midi',
    },
  })
  const { execute, loading, error } = useApi(convertAdvancedMidi)
  const { notifyError, notifySuccess } = useToast()
  const [lastFilename, setLastFilename] = useState<string | null>(null)

  const tempo = watch('tempo')

  useEffect(() => {
    if (!prefill) return
    reset({
      sequence: prefill.sequence,
      tempo: prefill.tempo,
      output: 'midi',
    })
  }, [prefill, reset])

  const onSubmit = async (values: AdvancedMidiFormValues) => {
    if (!values.sequence?.trim()) {
      notifyError('Veuillez saisir une sequence solfa.')
      return
    }

    const response = await execute(values.sequence.trim(), Number(values.tempo))
    if (!response) {
      notifyError(error ?? 'Generation MIDI impossible.')
      return
    }

    setLastFilename(response.filename)
    const midiUrl = response.download_url.startsWith('http')
      ? response.download_url
      : `${API_URL}${response.download_url}`

    onMidiGenerated({
      filename: response.filename,
      downloadUrl: midiUrl,
      createdAt: new Date().toISOString(),
    })

    addConversionHistory({
      id: crypto.randomUUID(),
      type: 'solfa-to-midi',
      input: values.sequence.trim(),
      output: response.filename,
      createdAt: new Date().toISOString(),
    })

    if (values.output === 'mp3') {
      const mp3Response = await midiToMp3(response.filename)
      const downloadUrl = mp3Response.download_url
        ? mp3Response.download_url.startsWith('http')
          ? mp3Response.download_url
          : `${API_URL}${mp3Response.download_url}`
        : ''
      if (downloadUrl) {
        onMp3Generated(mp3Response.output_file ?? response.filename, downloadUrl)
      }
    }

    notifySuccess('MIDI genere avec succes.')
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">MIDI Studio avance</h2>
        <p className="text-sm text-white/70">
          Supporte durées (do/0.5), silences (---) et accords (do,mi,sol).
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <textarea
          {...register('sequence')}
          placeholder="Ex: do/0.5 ré/1.0 --- (mi sol)"
          className="min-h-[120px] w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white placeholder:text-white/50"
          disabled={disabled || loading}
        />

        <div className="space-y-2">
          <label className="text-sm text-white/80">Tempo: {tempo} BPM</label>
          <input
            type="range"
            min={MIN_TEMPO}
            max={MAX_TEMPO}
            {...register('tempo', { valueAsNumber: true })}
            disabled={disabled || loading}
          />
        </div>

        <div className="flex flex-wrap gap-3 text-sm">
          <label className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2">
            <input type="radio" value="midi" {...register('output')} />
            MIDI
          </label>
          <label className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2">
            <input type="radio" value="mp3" {...register('output')} />
            MP3
          </label>
        </div>

        <button
          type="submit"
          disabled={disabled || loading}
          className="w-full rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
        >
          {loading ? 'Generation...' : 'Generer'}
        </button>
      </form>

      {lastFilename && (
        <div className="rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
          Fichier genere: <span className="font-semibold text-white">{lastFilename}</span>
        </div>
      )}
    </div>
  )
}

export default AdvancedMidiStudio
