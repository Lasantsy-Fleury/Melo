export const formatBytes = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(k)), sizes.length - 1)
  const value = bytes / Math.pow(k, index)
  const digits = value >= 10 || index === 0 ? 0 : 1
  return `${value.toFixed(digits)} ${sizes[index]}`
}

export const formatDirection = (direction: string): string => {
  if (direction === 'to_solfege') return 'Solfa -> Solfege'
  if (direction === 'to_solfa') return 'Solfege -> Solfa'
  return direction
}
