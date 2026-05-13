import { useForm } from 'react-hook-form'
import { useState } from 'react'
import { processPartition } from '../../services/pipelineApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import type { PartitionOutputFormat, PartitionProcessResponse } from '../../types/api.types'
import { API_URL } from '../../utils/constants'

interface PartitionFormValues {
  file: FileList
  outputFormat: PartitionOutputFormat
}

const PartitionProcess = () => {
  const { register, handleSubmit, reset } = useForm<PartitionFormValues>({
    defaultValues: {
      outputFormat: 'all',
    },
  })
  const { execute, loading, error } = useApi(processPartition)
  const { notifyError, notifySuccess } = useToast()
  const [result, setResult] = useState<PartitionProcessResponse | null>(null)

  const onSubmit = async (values: PartitionFormValues) => {
    const file = values.file?.[0]
    if (!file) {
      notifyError('Veuillez choisir une image de partition.')
      return
    }

    const response = await execute(file, values.outputFormat)
    if (!response) {
      notifyError(error ?? 'Analyse impossible.')
      return
    }

    setResult(response)
    notifySuccess('Analyse terminee.')
    reset({ outputFormat: values.outputFormat })
  }

  const toAbsoluteUrl = (url?: string) => {
    if (!url) return ''
    return url.startsWith('http') ? url : `${API_URL}${url}`
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">Partition &rarr; Musique</h2>
        <p className="text-sm text-white/70">
          Analysez une image de partition pour obtenir la sequence solfa et des fichiers MIDI/MP3.
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <input
          type="file"
          accept="image/png,image/jpeg,image/svg+xml"
          {...register('file')}
          className="w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white"
        />

        <div className="flex flex-wrap gap-3 text-sm">
          {(['solfa', 'midi', 'mp3', 'all'] as PartitionOutputFormat[]).map((format) => (
            <label key={format} className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2">
              <input type="radio" value={format} {...register('outputFormat')} />
              {format.toUpperCase()}
            </label>
          ))}
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
        >
          {loading ? 'Analyse...' : 'Analyser la partition'}
        </button>
      </form>

      {result && (
        <div className="space-y-3 rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
          {result.solfa_sequence && (
            <p>
              Solfa: <span className="font-semibold text-white">{result.solfa_sequence}</span>
            </p>
          )}
          {result.structure && (
            <div className="grid gap-2 sm:grid-cols-2">
              <p>Notes: {result.structure.total_notes ?? '-'}</p>
              <p>Mesures: {result.structure.total_measures ?? '-'}</p>
            </div>
          )}
          <div className="flex flex-wrap gap-3">
            {result.midi_url && (
              <a
                className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                href={toAbsoluteUrl(result.midi_url)}
              >
                Telecharger MIDI
              </a>
            )}
            {result.mp3_url && (
              <a
                className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                href={toAbsoluteUrl(result.mp3_url)}
              >
                Telecharger MP3
              </a>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default PartitionProcess
