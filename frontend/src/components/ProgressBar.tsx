interface ProgressBarProps {
  progress: number
  isUploading: boolean
}

const ProgressBar = ({ progress, isUploading }: ProgressBarProps) => {
  if (!isUploading && progress === 0) {
    return null
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-sm text-white/80">
        <span>Upload progress</span>
        <span>{progress}%</span>
      </div>
      <div className="h-3 w-full overflow-hidden rounded-full bg-white/20">
        <div
          className="h-full rounded-full bg-gradient-to-r from-emerald-300 via-emerald-200 to-emerald-400 transition-all duration-300"
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  )
}

export default ProgressBar
