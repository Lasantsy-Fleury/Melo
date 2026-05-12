import DownloadButton from './DownloadButton'
import type { MidiFileEntry } from '../../types/api.types'

interface MidiPlayerProps {
  files: MidiFileEntry[]
}

const MidiPlayer = ({ files }: MidiPlayerProps) => {
  const latest = files[0]

  return (
    <div className="glass-card space-y-4 p-6">
      <h3 className="text-lg font-semibold">Lecture MIDI</h3>
      {latest ? (
        <div className="space-y-3 text-sm text-white/80">
          <p>
            Dernier fichier: <span className="font-semibold text-white">{latest.filename}</span>
          </p>
          <audio controls src={latest.downloadUrl} className="w-full" />
          <p className="text-xs text-white/60">
            Si votre navigateur ne lit pas le MIDI, telechargez et ecoutez dans VLC.
          </p>
          <DownloadButton url={latest.downloadUrl} />
        </div>
      ) : (
        <p className="text-sm text-white/60">Aucun MIDI disponible.</p>
      )}
    </div>
  )
}

export default MidiPlayer
