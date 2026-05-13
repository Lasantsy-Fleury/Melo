import DownloadButton from './DownloadButton'
import type { MidiFileEntry } from '../../types/api.types'

interface FileListProps {
  files: MidiFileEntry[]
  onRemove: (filename: string) => void
  onSelect?: (filename: string) => void
  selectedFilename?: string | null
}

const FileList = ({ files, onRemove, onSelect, selectedFilename }: FileListProps) => {
  if (files.length === 0) {
    return (
      <div className="glass-card p-6 text-sm text-white/60">
        Aucun fichier MIDI pour le moment.
      </div>
    )
  }

  return (
    <div className="glass-card space-y-4 p-6">
      <h3 className="text-lg font-semibold">Fichiers MIDI generes</h3>
      <div className="space-y-3">
        {files.map((file) => (
          <div
            key={file.filename}
            className="rounded-2xl border border-white/15 bg-white/10 px-4 py-3 text-sm"
          >
            <div className="flex items-start justify-between gap-3">
              <button
                type="button"
                onClick={() => onSelect?.(file.filename)}
                className="text-left"
              >
                <p className="font-semibold text-white">{file.filename}</p>
                <p className="text-xs text-white/60">
                  {new Date(file.createdAt).toLocaleString()}
                </p>
                {selectedFilename === file.filename && (
                  <p className="mt-1 text-xs text-emerald-200">Selectionne</p>
                )}
              </button>
              <button
                type="button"
                onClick={() => onRemove(file.filename)}
                className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
              >
                Supprimer
              </button>
            </div>
            <div className="mt-3">
              <DownloadButton url={file.downloadUrl} />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default FileList
