import { useEffect, useState } from 'react'
import { midiToSolfa } from '../../services/conversionApi'
import { useApi } from '../../hooks/useApi'
import { useToast } from '../../hooks/useToast'
import type { MidiFileEntry } from '../../types/api.types'
import { addConversionHistory } from '../../utils/history'

interface MidiToSolfaProps {
  disabled?: boolean
  midiFiles: MidiFileEntry[]
  prefill?: {
    filename: string
  }
}

const MidiToSolfa = ({ disabled = false, midiFiles, prefill }: MidiToSolfaProps) => {
  const [selected, setSelected] = useState('')
  const [customFilename, setCustomFilename] = useState('')
  const [result, setResult] = useState('')
  const { execute, loading, error } = useApi(midiToSolfa)
  const { notifyError, notifySuccess } = useToast()

  const hasList = midiFiles.length > 0

  useEffect(() => {
    if (!prefill) return
    setSelected(prefill.filename)
    setCustomFilename('')
  }, [prefill])

  const handleConvert = async () => {
    const filename = selected === 'custom' ? customFilename.trim() : selected
    if (!filename) {
      notifyError('Veuillez selectionner un fichier MIDI.')
      return
    }

    const response = await execute(filename)
    if (!response) {
      notifyError(error ?? 'Conversion MIDI impossible.')
      return
    }

    if (response.success) {
      setResult(response.solfa_sequence)
      addConversionHistory({
        id: crypto.randomUUID(),
        type: 'midi-to-solfa',
        input: filename,
        output: response.solfa_sequence,
        createdAt: new Date().toISOString(),
      })
      notifySuccess('Conversion MIDI terminee.')
    }
  }

  return (
    <div className="glass-card space-y-5 p-6">
      <div>
        <h2 className="text-lg font-semibold">MIDI {'->'} Solfa</h2>
        <p className="text-sm text-white/70">
          Choisissez un fichier MIDI genere pour le convertir en solfa.
        </p>
      </div>

      <div className="space-y-3">
        <select
          value={selected}
          onChange={(event) => setSelected(event.target.value)}
          disabled={disabled || loading}
          className="w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white"
        >
          <option value="" className="text-slate-900">
            {hasList ? 'Selectionner un MIDI' : 'Aucun MIDI disponible'}
          </option>
          {midiFiles.map((file) => (
            <option key={file.filename} value={file.filename} className="text-slate-900">
              {file.filename}
            </option>
          ))}
          <option value="custom" className="text-slate-900">
            Saisir un nom manuellement
          </option>
        </select>

        {selected === 'custom' && (
          <input
            type="text"
            value={customFilename}
            onChange={(event) => setCustomFilename(event.target.value)}
            placeholder="Nom du fichier MIDI"
            className="w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white placeholder:text-white/50"
            disabled={disabled || loading}
          />
        )}
      </div>

      <button
        type="button"
        onClick={handleConvert}
        disabled={disabled || loading}
        className="w-full rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
      >
        {loading ? 'Conversion...' : 'Convertir en Solfa'}
      </button>

      {result && (
        <div className="rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
          Sequence solfa: <span className="font-semibold text-white">{result}</span>
        </div>
      )}
    </div>
  )
}

export default MidiToSolfa
