import { useMemo } from 'react'
import { useDropzone, type FileRejection, type Accept } from 'react-dropzone'
import { ACCEPTED_UPLOAD_TYPES } from '../../utils/constants'

interface DragDropZoneProps {
  onFileSelected: (file: File) => void
  onFileRejected: (message: string) => void
  disabled?: boolean
}

const ACCEPTED_MAP: Accept = {
  'application/pdf': ['.pdf'],
  'image/jpeg': ['.jpg', '.jpeg'],
  'image/png': ['.png'],
  'audio/mpeg': ['.mp3'],
}

const buildRejectionMessage = (rejections: FileRejection[]): string => {
  if (rejections.length === 0) return 'Fichier refuse.'
  const error = rejections[0]?.errors?.[0]
  if (!error) return 'Fichier refuse.'
  if (error.code === 'file-invalid-type') {
    return 'Format non supporte. Utilisez PDF, JPG, PNG ou MP3.'
  }
  return error.message || 'Fichier refuse.'
}

const DragDropZone = ({
  onFileSelected,
  onFileRejected,
  disabled = false,
}: DragDropZoneProps) => {
  const { getRootProps, getInputProps, isDragActive, isDragReject } =
    useDropzone({
      accept: ACCEPTED_MAP,
      maxFiles: 1,
      multiple: false,
      disabled,
      onDrop: (acceptedFiles) => {
        const [file] = acceptedFiles
        if (file && ACCEPTED_UPLOAD_TYPES.includes(file.type)) {
          onFileSelected(file)
        }
      },
      onDropRejected: (rejections) => {
        onFileRejected(buildRejectionMessage(rejections))
      },
    })

  const containerClass = useMemo(() => {
    const base =
      'group flex min-h-[210px] flex-col items-center justify-center rounded-3xl border border-dashed px-8 py-10 text-center transition-all duration-300'

    if (disabled) {
      return `${base} cursor-not-allowed border-white/20 bg-white/5 text-white/60`
    }

    if (isDragReject) {
      return `${base} border-red-400/70 bg-red-500/10 text-red-100`
    }

    if (isDragActive) {
      return `${base} border-white/80 bg-white/15 text-white shadow-lg shadow-white/10`
    }

    return `${base} border-white/40 bg-white/10 text-white/90 hover:border-white/80 hover:bg-white/20`
  }, [disabled, isDragActive, isDragReject])

  return (
    <div {...getRootProps({ className: containerClass })}>
      <input {...getInputProps()} />
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-white/20 text-2xl shadow-lg shadow-black/20 transition-transform duration-300 group-hover:-translate-y-1">
        <span aria-hidden>+</span>
      </div>
      <h3 className="mt-6 text-lg font-semibold">
        {isDragActive ? 'Deposez votre fichier' : 'Glissez & deposez'}
      </h3>
      <p className="mt-2 text-sm text-white/70">
        Ou cliquez pour choisir un fichier. PDF, JPG, PNG et MP3 acceptes.
      </p>
    </div>
  )
}

export default DragDropZone
