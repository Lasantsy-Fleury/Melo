import { useEffect } from 'react'

interface MidiVisualizerProps {
  midiUrl?: string
}

const MidiVisualizer = ({ midiUrl }: MidiVisualizerProps) => {
  useEffect(() => {
    let mounted = true

    const load = async () => {
      if (!midiUrl) return
      await import('midi-visualizer')
    }

    if (mounted) {
      load()
    }

    return () => {
      mounted = false
    }
  }, [midiUrl])

  return (
    <div className="glass-card space-y-4 p-6">
      <h3 className="text-lg font-semibold">Piano roll</h3>
      {midiUrl ? (
        <midi-visualizer
          src={midiUrl}
          type="piano-roll"
          className="h-48 w-full rounded-2xl border border-white/15 bg-white/5"
        />
      ) : (
        <p className="text-sm text-white/60">Aucun MIDI a visualiser.</p>
      )}
    </div>
  )
}

export default MidiVisualizer
