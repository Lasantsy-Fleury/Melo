import type { UploadResponse } from '../types/api.types'

interface ResultDisplayProps {
  result: UploadResponse | null
  error: string | null
  onReset: () => void
}

const ResultDisplay = ({ result, error, onReset }: ResultDisplayProps) => {
  if (!result && !error) {
    return null
  }

  return (
    <div className="rounded-3xl border border-white/20 bg-white/10 px-6 py-5 text-white">
      {error ? (
        <div className="space-y-3">
          <p className="text-lg font-semibold text-red-100">Upload failed</p>
          <p className="text-sm text-white/80">{error}</p>
        </div>
      ) : (
        <div className="space-y-3">
          <p className="text-lg font-semibold text-emerald-100">Upload complete</p>
          <div className="grid gap-2 text-sm text-white/80">
            <p>
              <span className="font-semibold text-white">Original:</span> {result?.original_name}
            </p>
            <p>
              <span className="font-semibold text-white">Saved:</span> {result?.filename}
            </p>
            <p>
              <span className="font-semibold text-white">Type:</span> {result?.type}
            </p>
            <p>
              <span className="font-semibold text-white">Size:</span> {result?.size} bytes
            </p>
          </div>
        </div>
      )}

      <button
        type="button"
        onClick={onReset}
        className="mt-6 inline-flex items-center justify-center rounded-full border border-white/30 px-4 py-2 text-sm font-semibold text-white transition hover:border-white/60 hover:bg-white/10"
      >
        Reset
      </button>
    </div>
  )
}

export default ResultDisplay
