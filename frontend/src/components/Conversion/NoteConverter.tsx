import { useEffect, useState } from 'react'
import { convertNote } from '../../services/conversionApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import type { Direction } from '../../types/api.types'
import { addConversionHistory } from '../../utils/history'

interface NoteConverterProps {
  disabled?: boolean
  prefill?: {
    note: string
    direction: Direction
  }
}

const NoteConverter = ({ disabled = false, prefill }: NoteConverterProps) => {
  const [note, setNote] = useState('')
  const [direction, setDirection] = useState<Direction>('to_solfege')
  const [result, setResult] = useState('')
  const { execute, loading, error } = useApi(convertNote)
  const { notifyError, notifySuccess } = useToast()

  useEffect(() => {
    if (!prefill) return
    setNote(prefill.note)
    setDirection(prefill.direction)
  }, [prefill])

  const handleConvert = async () => {
    if (!note.trim()) {
      notifyError('Veuillez saisir une note.')
      return
    }

    const response = await execute(note.trim(), direction)
    if (!response) {
      notifyError(error ?? 'Conversion impossible.')
      return
    }

    setResult(response.converted)
    addConversionHistory({
      id: crypto.randomUUID(),
      type: 'note',
      input: note.trim(),
      output: response.converted,
      direction,
      createdAt: new Date().toISOString(),
    })
    notifySuccess('Conversion terminee.')
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">Conversion note seule</h2>
        <p className="text-sm text-white/70">
          Convertir une note solfa ou solfege en un clic.
        </p>
      </div>

      <div className="space-y-3">
        <input
          type="text"
          value={note}
          onChange={(event) => setNote(event.target.value)}
          placeholder="Ex: do ou C#"
          className="w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white placeholder:text-white/50"
          disabled={disabled || loading}
        />
        <div className="flex flex-wrap gap-3 text-sm">
          <label className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2">
            <input
              type="radio"
              name="direction-note"
              value="to_solfege"
              checked={direction === 'to_solfege'}
              onChange={() => setDirection('to_solfege')}
              disabled={disabled || loading}
            />
            Solfa {'->'} Solfege
          </label>
          <label className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2">
            <input
              type="radio"
              name="direction-note"
              value="to_solfa"
              checked={direction === 'to_solfa'}
              onChange={() => setDirection('to_solfa')}
              disabled={disabled || loading}
            />
            Solfege {'->'} Solfa
          </label>
        </div>
      </div>

      <button
        type="button"
        onClick={handleConvert}
        disabled={disabled || loading}
        className="w-full rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
      >
        {loading ? 'Conversion...' : 'Convertir'}
      </button>

      {result && (
        <div className="rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
          Resultat: <span className="font-semibold text-white">{result}</span>
        </div>
      )}
    </div>
  )
}

export default NoteConverter
