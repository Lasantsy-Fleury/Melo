import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Midi } from '@tonejs/midi'

export type AudioTrackType = 'mp3' | 'midi'

export interface AudioTrack {
  id: string
  label: string
  url: string
  type: AudioTrackType
}

interface AudioPlayerProps {
  tracks: AudioTrack[]
}

const createWavFromBuffer = (buffer: AudioBuffer): Blob => {
  const numChannels = buffer.numberOfChannels
  const sampleRate = buffer.sampleRate
  const numFrames = buffer.length
  const bytesPerSample = 2
  const blockAlign = numChannels * bytesPerSample
  const bufferLength = 44 + numFrames * blockAlign
  const arrayBuffer = new ArrayBuffer(bufferLength)
  const view = new DataView(arrayBuffer)

  let offset = 0
  const writeString = (value: string) => {
    for (let i = 0; i < value.length; i += 1) {
      view.setUint8(offset, value.charCodeAt(i))
      offset += 1
    }
  }

  const writeUint32 = (value: number) => {
    view.setUint32(offset, value, true)
    offset += 4
  }

  const writeUint16 = (value: number) => {
    view.setUint16(offset, value, true)
    offset += 2
  }

  writeString('RIFF')
  writeUint32(bufferLength - 8)
  writeString('WAVE')
  writeString('fmt ')
  writeUint32(16)
  writeUint16(1)
  writeUint16(numChannels)
  writeUint32(sampleRate)
  writeUint32(sampleRate * blockAlign)
  writeUint16(blockAlign)
  writeUint16(bytesPerSample * 8)
  writeString('data')
  writeUint32(numFrames * blockAlign)

  const channelData = [] as Float32Array[]
  for (let channel = 0; channel < numChannels; channel += 1) {
    channelData.push(buffer.getChannelData(channel))
  }

  for (let i = 0; i < numFrames; i += 1) {
    for (let channel = 0; channel < numChannels; channel += 1) {
      const sample = Math.max(-1, Math.min(1, channelData[channel]?.[i] ?? 0))
      view.setInt16(offset, sample * 0x7fff, true)
      offset += 2
    }
  }

  return new Blob([arrayBuffer], { type: 'audio/wav' })
}

const AudioPlayer = ({ tracks }: AudioPlayerProps) => {
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [buffer, setBuffer] = useState<AudioBuffer | null>(null)
  const [duration, setDuration] = useState(0)
  const [currentTime, setCurrentTime] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [wavUrl, setWavUrl] = useState<string | null>(null)
  const [volume, setVolume] = useState(0.9)

  const audioContextRef = useRef<AudioContext | null>(null)
  const sourceRef = useRef<AudioBufferSourceNode | null>(null)
  const gainRef = useRef<GainNode | null>(null)
  const startOffsetRef = useRef(0)
  const startTimeRef = useRef(0)
  const rafRef = useRef<number | null>(null)

  const availableTracks = useMemo(() => tracks, [tracks])
  const selectedTrack = useMemo(
    () => availableTracks.find((track) => track.id === selectedId) ?? null,
    [availableTracks, selectedId],
  )

  useEffect(() => {
    if (!selectedId && availableTracks.length > 0) {
      setSelectedId(availableTracks[0]?.id ?? null)
    }
  }, [availableTracks, selectedId])

  const getAudioContext = () => {
    if (!audioContextRef.current) {
      audioContextRef.current = new AudioContext()
    }
    return audioContextRef.current
  }

  const stopPlayback = useCallback(() => {
    if (sourceRef.current) {
      sourceRef.current.stop()
      sourceRef.current.disconnect()
      sourceRef.current = null
    }
    if (gainRef.current) {
      gainRef.current.disconnect()
      gainRef.current = null
    }
    setIsPlaying(false)
  }, [])

  const updateProgress = useCallback(() => {
    const context = audioContextRef.current
    if (!context) return
    const elapsed = context.currentTime - startTimeRef.current
    const nextTime = Math.min(elapsed, duration)
    setCurrentTime(nextTime)
    if (nextTime < duration && isPlaying) {
      rafRef.current = requestAnimationFrame(updateProgress)
    }
  }, [duration, isPlaying])

  const loadTrack = useCallback(async () => {
    if (!selectedTrack) {
      setBuffer(null)
      setDuration(0)
      return
    }

    setIsLoading(true)
    setError(null)
    setCurrentTime(0)
    startOffsetRef.current = 0
    stopPlayback()

    try {
      const response = await fetch(selectedTrack.url)
      const arrayBuffer = await response.arrayBuffer()
      const context = getAudioContext()

      if (selectedTrack.type === 'midi') {
        const midi = new Midi(arrayBuffer)
        const totalDuration = midi.duration
        const sampleRate = context.sampleRate
        const offline = new OfflineAudioContext(
          1,
          Math.ceil(totalDuration * sampleRate),
          sampleRate,
        )

        const toFrequency = (midiNote: number) =>
          440 * Math.pow(2, (midiNote - 69) / 12)

        midi.tracks.forEach((track) => {
          track.notes.forEach((noteEvent) => {
            const osc = offline.createOscillator()
            const gain = offline.createGain()
            osc.type = 'sine'
            osc.frequency.value = toFrequency(noteEvent.midi)
            gain.gain.setValueAtTime(0.0001, noteEvent.time)
            gain.gain.exponentialRampToValueAtTime(0.4, noteEvent.time + 0.01)
            gain.gain.exponentialRampToValueAtTime(
              0.0001,
              noteEvent.time + noteEvent.duration,
            )
            osc.connect(gain)
            gain.connect(offline.destination)
            osc.start(noteEvent.time)
            osc.stop(noteEvent.time + noteEvent.duration + 0.1)
          })
        })

        const rendered = await offline.startRendering()
        const wavBlob = createWavFromBuffer(rendered)
        const url = URL.createObjectURL(wavBlob)
        setWavUrl((prev) => {
          if (prev) URL.revokeObjectURL(prev)
          return url
        })
        setBuffer(rendered)
        setDuration(rendered.duration)
      } else {
        const decoded = await context.decodeAudioData(arrayBuffer)
        setBuffer(decoded)
        setDuration(decoded.duration)
      }
    } catch (err) {
      setError('Impossible de charger le fichier audio.')
    } finally {
      setIsLoading(false)
    }
  }, [selectedTrack, stopPlayback])

  useEffect(() => {
    void loadTrack()
    return () => {
      stopPlayback()
      if (wavUrl) {
        URL.revokeObjectURL(wavUrl)
      }
    }
  }, [loadTrack, stopPlayback, wavUrl])

  const handlePlay = async () => {
    if (!buffer) return
    const context = getAudioContext()
    await context.resume()

    const source = context.createBufferSource()
    source.buffer = buffer
    const gainNode = context.createGain()
    gainNode.gain.value = volume
    source.connect(gainNode)
    gainNode.connect(context.destination)

    startTimeRef.current = context.currentTime - startOffsetRef.current
    source.start(0, startOffsetRef.current)
    source.onended = () => {
      if (!sourceRef.current) return
      if (context.currentTime >= startTimeRef.current + duration) {
        startOffsetRef.current = 0
        setCurrentTime(0)
      }
      setIsPlaying(false)
    }

    sourceRef.current = source
    gainRef.current = gainNode
    setIsPlaying(true)
    rafRef.current = requestAnimationFrame(updateProgress)
  }

  useEffect(() => {
    if (gainRef.current) {
      gainRef.current.gain.value = volume
    }
  }, [volume])

  const handlePause = () => {
    if (!audioContextRef.current) return
    const elapsed = audioContextRef.current.currentTime - startTimeRef.current
    startOffsetRef.current = Math.min(elapsed, duration)
    stopPlayback()
  }

  const handleSeek = (value: number) => {
    startOffsetRef.current = value
    setCurrentTime(value)
    if (isPlaying) {
      stopPlayback()
      void handlePlay()
    }
  }

  const formattedTime = (value: number) => {
    const minutes = Math.floor(value / 60)
    const seconds = Math.floor(value % 60)
    return `${minutes}:${seconds.toString().padStart(2, '0')}`
  }

  return (
    <div className="glass-card space-y-4 p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-lg font-semibold">Lecteur audio</h3>
        {wavUrl && selectedTrack?.type === 'midi' && (
          <a
            href={wavUrl}
            download={`${selectedTrack.label}.wav`}
            className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
          >
            Export WAV
          </a>
        )}
      </div>

      {availableTracks.length === 0 ? (
        <p className="text-sm text-white/60">Aucune piste audio disponible.</p>
      ) : (
        <div className="space-y-4">
          <select
            value={selectedId ?? ''}
            onChange={(event) => setSelectedId(event.target.value)}
            className="w-full rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white"
          >
            {availableTracks.map((track) => (
              <option key={track.id} value={track.id} className="text-slate-900">
                {track.label}
              </option>
            ))}
          </select>

          <div className="space-y-2">
            <input
              type="range"
              min={0}
              max={duration || 0}
              step={0.01}
              value={currentTime}
              onChange={(event) => handleSeek(Number(event.target.value))}
              className="w-full"
              disabled={!buffer || isLoading}
            />
            <div className="flex items-center justify-between text-xs text-white/70">
              <span>{formattedTime(currentTime)}</span>
              <span>{formattedTime(duration)}</span>
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs text-white/70">Volume</label>
            <input
              type="range"
              min={0}
              max={1}
              step={0.01}
              value={volume}
              onChange={(event) => setVolume(Number(event.target.value))}
              className="w-full"
            />
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              onClick={isPlaying ? handlePause : handlePlay}
              disabled={!buffer || isLoading}
              className="rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
            >
              {isPlaying ? 'Pause' : 'Play'}
            </button>
            {isLoading && (
              <span className="text-xs text-white/70">Chargement audio...</span>
            )}
          </div>

          {error && <p className="text-xs text-red-200">{error}</p>}
        </div>
      )}
    </div>
  )
}

export default AudioPlayer
