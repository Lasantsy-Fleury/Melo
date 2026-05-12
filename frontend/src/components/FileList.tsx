interface FileListProps {
  file: File | null
}

const formatBytes = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.min(Math.floor(Math.log(bytes) / Math.log(k)), sizes.length - 1)
  const value = bytes / Math.pow(k, i)
  const digits = value >= 10 || i === 0 ? 0 : 1
  return `${value.toFixed(digits)} ${sizes[i]}`
}

const FileList = ({ file }: FileListProps) => {
  if (!file) {
    return (
      <div className="rounded-2xl border border-white/20 bg-white/5 px-5 py-4 text-sm text-white/70">
        No file selected yet.
      </div>
    )
  }

  return (
    <div className="rounded-2xl border border-white/20 bg-white/10 px-5 py-4 text-sm text-white/80">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-base font-semibold text-white">{file.name}</p>
          <p className="mt-1 text-xs text-white/60">{file.type || 'Unknown type'}</p>
        </div>
        <span className="rounded-full bg-white/20 px-3 py-1 text-xs font-semibold text-white">
          {formatBytes(file.size)}
        </span>
      </div>
    </div>
  )
}

export default FileList
