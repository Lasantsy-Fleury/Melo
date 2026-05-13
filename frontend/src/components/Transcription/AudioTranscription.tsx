import { useForm } from 'react-hook-form'
import { useState } from 'react'
import { transcribeAudio } from '../../services/transcriptionApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import type { TranscriptionResponse } from '../../types/api.types'

interface TranscriptionFormValues {
  file: FileList
}

const AudioTranscription = () => {
  const { register, handleSubmit } = useForm<TranscriptionFormValues>()
  const { execute, loading, error } = useApi(transcribeAudio)
  const { notifyError, notifySuccess } = useToast()
  const [result, setResult] = useState<TranscriptionResponse | null>(null)

  const onSubmit = async (values: TranscriptionFormValues) => {
    const file = values.file?.[0]
    if (!file) {
      notifyError('Veuillez choisir un fichier MP3.')
      return
    }

    const response = await execute(file)
    if (!response) {
      notifyError(error ?? 'Transcription impossible.')
      return
    }

    setResult(response)
    notifySuccess('Transcription terminee.')
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">Transcription Audio</h2>
        <p className="text-sm text-white/70">
          Analysez un MP3 pour obtenir une sequence solfa.
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <input
          type="file"
          accept="audio/mpeg"
          {...register('file')}
          className="w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white"
        />

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
        >
          {loading ? 'Transcription...' : 'Transcrire'}
        </button>
      </form>

      {result?.solfa_sequence && (
        <div className="rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
          Solfa: <span className="font-semibold text-white">{result.solfa_sequence}</span>
        </div>
      )}
    </div>
  )
}

export default AudioTranscription
