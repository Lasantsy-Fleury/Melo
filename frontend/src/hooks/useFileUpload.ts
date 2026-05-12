import { useCallback, useState } from 'react'
import { uploadFile } from '../services/uploadApi'
import { extractErrorMessage } from '../services/api'
import type { UploadedFileEntry } from '../types/api.types'

interface UseFileUploadResult {
  selectedFile: File | null
  isUploading: boolean
  progress: number
  files: UploadedFileEntry[]
  error: string | null
  selectFile: (file: File | null) => void
  upload: () => Promise<UploadedFileEntry | null>
  reset: () => void
  removeFile: (filename: string) => void
}

export const useFileUpload = (): UseFileUploadResult => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [isUploading, setIsUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [files, setFiles] = useState<UploadedFileEntry[]>([])
  const [error, setError] = useState<string | null>(null)

  const selectFile = useCallback((file: File | null) => {
    setSelectedFile(file)
    setError(null)
    setProgress(0)
  }, [])

  const reset = useCallback(() => {
    setSelectedFile(null)
    setProgress(0)
    setError(null)
    setIsUploading(false)
  }, [])

  const removeFile = useCallback((filename: string) => {
    setFiles((prev) => prev.filter((item) => item.filename !== filename))
  }, [])

  const upload = useCallback(async (): Promise<UploadedFileEntry | null> => {
    if (!selectedFile) {
      setError('Aucun fichier selectionne.')
      return null
    }

    setIsUploading(true)
    setProgress(0)
    setError(null)

    try {
      const response = await uploadFile(selectedFile, setProgress)
      const entry: UploadedFileEntry = {
        filename: response.filename,
        originalName: response.original_name ?? selectedFile.name,
        size: response.size,
        type: response.type ?? selectedFile.type,
        uploadedAt: new Date().toISOString(),
      }
      setFiles((prev) => [entry, ...prev])
      return entry
    } catch (err) {
      setError(extractErrorMessage(err))
      return null
    } finally {
      setIsUploading(false)
    }
  }, [selectedFile])

  return {
    selectedFile,
    isUploading,
    progress,
    files,
    error,
    selectFile,
    upload,
    reset,
    removeFile,
  }
}
