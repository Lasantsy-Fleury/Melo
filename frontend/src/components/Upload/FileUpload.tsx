import { useMemo } from 'react'
import DragDropZone from './DragDropZone'
import UploadProgress from './UploadProgress'
import { useFileUpload } from '../../hooks/useFileUpload'
import { useToast } from '../../hooks/useToast'
import { formatBytes } from '../../utils/formatters'
import { buildDownloadUrl } from '../../services/uploadApi'
import type { UploadedFileEntry } from '../../types/api.types'

interface FileUploadProps {
  disabled?: boolean
  onUploadComplete?: (entry: UploadedFileEntry) => void
  onRemove?: (filename: string) => void
}

const FileUpload = ({
  disabled = false,
  onUploadComplete,
  onRemove,
}: FileUploadProps) => {
  const {
    selectedFile,
    isUploading,
    progress,
    files,
    error,
    selectFile,
    upload,
    reset,
    removeFile,
  } = useFileUpload()
  const { notifyError, notifySuccess } = useToast()

  const canUpload = useMemo(() => {
    return Boolean(selectedFile) && !isUploading && !disabled
  }, [selectedFile, isUploading, disabled])

  const handleUpload = async () => {
    const entry = await upload()
    if (!entry) {
      notifyError(error ?? 'Upload impossible.')
      return
    }
    onUploadComplete?.(entry)
    notifySuccess('Fichier uploade.')
  }

  const handleFileRejected = (message: string) => {
    notifyError(message)
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)]">
      <div className="space-y-6">
        <DragDropZone
          onFileSelected={selectFile}
          onFileRejected={handleFileRejected}
          disabled={disabled || isUploading}
        />

        <div className="glass-card space-y-4 p-6">
          <div className="flex items-center justify-between text-sm text-white/70">
            <span>Fichier selectionne</span>
            {selectedFile && (
              <span className="rounded-full bg-white/20 px-3 py-1 text-xs text-white">
                {formatBytes(selectedFile.size)}
              </span>
            )}
          </div>
          <div className="text-white">
            {selectedFile ? (
              <p className="font-semibold">{selectedFile.name}</p>
            ) : (
              <p className="text-sm text-white/60">Aucun fichier choisi.</p>
            )}
          </div>
          <UploadProgress progress={progress} visible={isUploading || progress > 0} />
          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              onClick={handleUpload}
              disabled={!canUpload}
              className="flex-1 rounded-full bg-white px-4 py-2 text-sm font-semibold text-[#5f50c8] transition hover:-translate-y-0.5 hover:bg-white/90 disabled:cursor-not-allowed disabled:bg-white/60"
            >
              {isUploading ? 'Upload...' : 'Uploader'}
            </button>
            <button
              type="button"
              onClick={reset}
              disabled={isUploading}
              className="flex-1 rounded-full border border-white/30 px-4 py-2 text-sm font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
            >
              Reinitialiser
            </button>
          </div>
        </div>
      </div>

      <div className="glass-card space-y-4 p-6">
        <h3 className="text-lg font-semibold">Fichiers uploades</h3>
        {files.length === 0 ? (
          <p className="text-sm text-white/60">Aucun fichier charge pour le moment.</p>
        ) : (
          <div className="space-y-3">
            {files.map((file) => (
              <div
                key={file.filename}
                className="rounded-2xl border border-white/15 bg-white/10 px-4 py-3 text-sm"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="font-semibold text-white">{file.originalName}</p>
                    <p className="text-xs text-white/60">{file.type}</p>
                  </div>
                  <span className="rounded-full bg-white/20 px-3 py-1 text-xs">
                    {formatBytes(file.size)}
                  </span>
                </div>
                <div className="mt-3 flex flex-wrap gap-3">
                  <a
                    href={buildDownloadUrl(file.filename)}
                    className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                  >
                    Telecharger
                  </a>
                  <button
                    type="button"
                    onClick={() => {
                      removeFile(file.filename)
                      onRemove?.(file.filename)
                    }}
                    className="rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
                  >
                    Supprimer
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default FileUpload
