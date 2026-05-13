import type { ConversionHistoryEntry } from '../types/api.types'

const HISTORY_KEY = 'melo:conversion-history'

const readHistory = (): ConversionHistoryEntry[] => {
  try {
    const stored = window.localStorage.getItem(HISTORY_KEY)
    if (!stored) return []
    const parsed = JSON.parse(stored) as ConversionHistoryEntry[]
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

export const getConversionHistory = (): ConversionHistoryEntry[] => {
  return readHistory()
}

export const addConversionHistory = (entry: ConversionHistoryEntry) => {
  const current = readHistory()
  const updated = [entry, ...current].slice(0, 10)
  window.localStorage.setItem(HISTORY_KEY, JSON.stringify(updated))
  window.dispatchEvent(new Event('conversion-history-updated'))
  return updated
}

export const clearConversionHistory = () => {
  window.localStorage.removeItem(HISTORY_KEY)
  window.dispatchEvent(new Event('conversion-history-updated'))
}
