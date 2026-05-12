import { useCallback, useState } from 'react'
import { extractErrorMessage } from '../services/api'

export const useApi = <T, Args extends unknown[]>(
  handler: (...args: Args) => Promise<T>,
) => {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const execute = useCallback(
    async (...args: Args): Promise<T | null> => {
      setLoading(true)
      setError(null)

      try {
        const response = await handler(...args)
        return response
      } catch (err) {
        setError(extractErrorMessage(err))
        return null
      } finally {
        setLoading(false)
      }
    },
    [handler],
  )

  return {
    execute,
    loading,
    error,
    setError,
  }
}
