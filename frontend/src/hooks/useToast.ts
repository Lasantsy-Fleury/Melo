import { useCallback } from 'react'
import toast from 'react-hot-toast'

export const useToast = () => {
  const notifySuccess = useCallback((message: string) => {
    toast.success(message)
  }, [])

  const notifyError = useCallback((message: string) => {
    toast.error(message)
  }, [])

  const notifyInfo = useCallback((message: string) => {
    toast(message)
  }, [])

  return {
    notifySuccess,
    notifyError,
    notifyInfo,
  }
}
