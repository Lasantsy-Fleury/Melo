import { useEffect, useState } from 'react'
import type { ConversionHistoryEntry } from '../../types/api.types'
import { clearConversionHistory, getConversionHistory } from '../../utils/history'

interface ConversionHistoryProps {
  onSelect: (entry: ConversionHistoryEntry) => void
}

const formatLabel = (entry: ConversionHistoryEntry) => {
  switch (entry.type) {
    case 'note':
      return 'Note'
    case 'sequence':
      return 'Sequence'
    case 'solfa-to-midi':
      return 'Solfa -> MIDI'
    case 'midi-to-solfa':
      return 'MIDI -> Solfa'
    default:
      return 'Conversion'
  }
}

const ConversionHistory = ({ onSelect }: ConversionHistoryProps) => {
  const [items, setItems] = useState<ConversionHistoryEntry[]>([])

  useEffect(() => {
    const refresh = () => {
      setItems(getConversionHistory())
    }

    refresh()
    window.addEventListener('conversion-history-updated', refresh)
    window.addEventListener('storage', refresh)

    return () => {
      window.removeEventListener('conversion-history-updated', refresh)
      window.removeEventListener('storage', refresh)
    }
  }, [])

  return (
    <div className="glass-card space-y-4 p-6">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">Historique des conversions</h3>
        {items.length > 0 && (
          <button
            type="button"
            onClick={clearConversionHistory}
            className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
          >
            Effacer
          </button>
        )}
      </div>

      {items.length === 0 ? (
        <p className="text-sm text-white/60">Aucune conversion recente.</p>
      ) : (
        <div className="space-y-3">
          {items.map((entry) => (
            <div
              key={entry.id}
              className="rounded-2xl border border-white/15 bg-white/10 px-4 py-3 text-sm"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.2em] text-white/60">
                    {formatLabel(entry)}
                  </p>
                  <p className="mt-1 font-semibold text-white">{entry.input}</p>
                  {entry.output && (
                    <p className="text-xs text-white/70">Resultat: {entry.output}</p>
                  )}
                </div>
                <button
                  type="button"
                  onClick={() => onSelect(entry)}
                  className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                >
                  Recharger
                </button>
              </div>
              <p className="mt-2 text-xs text-white/50">
                {new Date(entry.createdAt).toLocaleString()}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default ConversionHistory
