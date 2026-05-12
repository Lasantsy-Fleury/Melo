interface LoadingSpinnerProps {
  label?: string
}

const LoadingSpinner = ({ label = 'Chargement...' }: LoadingSpinnerProps) => {
  return (
    <div className="flex items-center gap-3 rounded-2xl border border-white/20 bg-white/10 px-4 py-3 text-sm text-white/80">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
      <span>{label}</span>
    </div>
  )
}

export default LoadingSpinner
