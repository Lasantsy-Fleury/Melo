import { useEffect, useState } from 'react'
import { convertSequence } from '../../services/conversionApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import type { Direction } from '../../types/api.types'
import { addConversionHistory } from '../../utils/history'

interface SequenceConverterProps {
  disabled?: boolean
  prefill?: {
    sequence: string
    direction: Direction
  }
}

const SequenceConverter = ({ disabled = false, prefill }: SequenceConverterProps) => {
  const [sequence, setSequence] = useState('')
  const [direction, setDirection] = useState<Direction>('to_solfege')
  const [result, setResult] = useState('')
  const { execute, loading, error } = useApi(convertSequence)
  const { notifyError, notifySuccess } = useToast()

  useEffect(() => {
    if (!prefill) return
    setSequence(prefill.sequence)
    setDirection(prefill.direction)
  }, [prefill])

  const handleConvert = async () => {
    if (!sequence.trim()) {
      notifyError('Veuillez saisir une sequence.')
      return
    }

    const response = await execute(sequence.trim(), direction)
    if (!response) {
      notifyError(error ?? 'Conversion impossible.')
      return
    }

    setResult(response.converted)
    addConversionHistory({
      id: crypto.randomUUID(),
      type: 'sequence',
      input: sequence.trim(),
      output: response.converted,
      direction,
      createdAt: new Date().toISOString(),
    })
    notifySuccess('Sequence convertie.')
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">Conversion de sequence</h2>
        <p className="text-sm text-white/70">
          Convertir des sequences de notes avec une direction choisie.
        </p>
      </div>

      <div className="space-y-3">
        <textarea
          value={sequence}
          onChange={(event) => setSequence(event.target.value)}
          placeholder="Ex: do mi sol si"
          className="min-h-[96px] w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white placeholder:text-white/50"
          disabled={disabled || loading}
        />
        <div className="flex flex-wrap gap-3 text-sm">
          <label className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2">
            <input
              type="radio"
              name="direction-sequence"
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
              name="direction-sequence"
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

export default SequenceConverter
