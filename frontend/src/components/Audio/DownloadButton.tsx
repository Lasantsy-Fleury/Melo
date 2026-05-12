interface DownloadButtonProps {
  url: string
  label?: string
}

const DownloadButton = ({ url, label = 'Telecharger' }: DownloadButtonProps) => {
  return (
    <a
      href={url}
      className="inline-flex items-center justify-center rounded-full border border-white/30 px-3 py-1 text-xs font-semibold text-white/80 transition hover:border-white/60 hover:bg-white/10"
    >
      {label}
    </a>
  )
}

export default DownloadButton
