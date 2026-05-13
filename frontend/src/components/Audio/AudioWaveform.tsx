import { useEffect, useRef } from 'react'
import WaveSurfer from 'wavesurfer.js'

interface AudioWaveformProps {
  url: string
  title?: string
}

const AudioWaveform = ({ url, title }: AudioWaveformProps) => {
  const containerRef = useRef<HTMLDivElement | null>(null)
  const waveRef = useRef<WaveSurfer | null>(null)

  useEffect(() => {
    if (!containerRef.current) return

    waveRef.current?.destroy()
    waveRef.current = WaveSurfer.create({
      container: containerRef.current,
      waveColor: 'rgba(255,255,255,0.4)',
      progressColor: 'rgba(255,255,255,0.9)',
      height: 80,
      barWidth: 2,
      barGap: 2,
    })

    waveRef.current.load(url)

    return () => {
      waveRef.current?.destroy()
      waveRef.current = null
    }
  }, [url])

  return (
    <div className="glass-card space-y-3 p-6">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">{title ?? 'Lecture audio'}</h3>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => waveRef.current?.playPause()}
            className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
          >
            Play/Pause
          </button>
        </div>
      </div>
      <div ref={containerRef} />
    </div>
  )
}

export default AudioWaveform
