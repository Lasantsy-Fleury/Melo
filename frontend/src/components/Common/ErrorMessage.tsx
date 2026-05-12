interface ErrorMessageProps {
  message: string
}

const ErrorMessage = ({ message }: ErrorMessageProps) => {
  return (
    <div className="rounded-2xl border border-red-200/40 bg-red-500/15 px-4 py-3 text-sm text-red-100">
      {message}
    </div>
  )
}

export default ErrorMessage
