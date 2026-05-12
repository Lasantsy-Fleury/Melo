import { useMemo } from 'react'
import {
  useDropzone,
  type Accept,
  type FileRejection,
} from 'react-dropzone'

interface UploadZoneProps {
  onFileSelected: (file: File) => void
  onFileRejected: (message: string) => void
  isDisabled?: boolean
}

const ACCEPTED_TYPES: Accept = {
  'application/pdf': ['.pdf'],
  'image/jpeg': ['.jpg', '.jpeg'],
  'image/png': ['.png'],
  'audio/mpeg': ['.mp3'],
}

const buildRejectionMessage = (rejections: FileRejection[]): string => {
  if (rejections.length === 0) return 'File rejected'

  const error = rejections[0]?.errors?.[0]
  if (!error) return 'File rejected'

  switch (error.code) {
    case 'file-invalid-type':
      return 'Unsupported file type. Use PDF, JPG, PNG, or MP3.'
    case 'file-too-large':
      return 'File is too large.'
    default:
      return error.message || 'File rejected'
  }
}

const UploadZone = ({
  onFileSelected,
  onFileRejected,
  isDisabled = false,
}: UploadZoneProps) => {
  const {
    getRootProps,
    getInputProps,
    isDragActive,
    isDragReject,
  } = useDropzone({
    accept: ACCEPTED_TYPES,
    maxFiles: 1,
    multiple: false,
    disabled: isDisabled,
    onDrop: (acceptedFiles) => {
      const [file] = acceptedFiles
      if (file) {
        onFileSelected(file)
      }
    },
    onDropRejected: (rejections) => {
      onFileRejected(buildRejectionMessage(rejections))
    },
  })

  const containerClass = useMemo(() => {
    const base =
      'group flex min-h-[220px] flex-col items-center justify-center rounded-3xl border border-dashed px-8 py-10 text-center transition-all duration-300'

    if (isDisabled) {
      return `${base} cursor-not-allowed border-white/20 bg-white/5 text-white/60`
    }

    if (isDragReject) {
      return `${base} border-red-400/70 bg-red-500/10 text-red-100`
    }

    if (isDragActive) {
      return `${base} border-white/80 bg-white/15 text-white shadow-lg shadow-white/10`
    }

    return `${base} border-white/40 bg-white/10 text-white/90 hover:border-white/80 hover:bg-white/20`
  }, [isDisabled, isDragActive, isDragReject])

  return (
    <div {...getRootProps({ className: containerClass })}>
      <input {...getInputProps()} />
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-white/20 text-2xl shadow-lg shadow-black/20 transition-transform duration-300 group-hover:-translate-y-1">
        <span aria-hidden>+</span>
      </div>
      <h3 className="mt-6 text-lg font-semibold">
        {isDragActive ? 'Drop your file here' : 'Drag & drop your file'}
      </h3>
      <p className="mt-2 text-sm text-white/70">
        Or click to browse. PDF, JPG, PNG, and MP3 supported.
      </p>
    </div>
  )
}

export default UploadZone
