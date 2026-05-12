import { useEffect, useMemo, useState } from 'react'
import Layout from './components/Layout/Layout'
import Header from './components/Layout/Header'
import NoteConverter from './components/Conversion/NoteConverter'
import SequenceConverter from './components/Conversion/SequenceConverter'
import SolfaToMidi from './components/Conversion/SolfaToMidi'
import MidiPlayer from './components/Audio/MidiPlayer'
import FileUpload from './components/Upload/FileUpload'
import FileList from './components/Audio/FileList'
import MidiToSolfa from './components/Conversion/MidiToSolfa'
import Toast from './components/Common/Toast'
import ErrorMessage from './components/Common/ErrorMessage'
import LoadingSpinner from './components/Common/LoadingSpinner'
import { useToast } from './hooks/useToast'
import { checkHealth } from './services/conversionApi'
import type { MidiFileEntry, TabKey } from './types/api.types'
import { TAB_ITEMS } from './utils/constants'

type HealthStatus = 'checking' | 'healthy' | 'down'

const App = () => {
  const [activeTab, setActiveTab] = useState<TabKey>('notes')
  const [healthStatus, setHealthStatus] = useState<HealthStatus>('checking')
  const [healthError, setHealthError] = useState<string | null>(null)
  const [midiFiles, setMidiFiles] = useState<MidiFileEntry[]>([])
  const { notifyError, notifySuccess } = useToast()

  useEffect(() => {
    let mounted = true

    const verifyBackend = async () => {
      setHealthStatus('checking')
      setHealthError(null)
      try {
        const response = await checkHealth()
        if (!mounted) return
        if (response.status === 'healthy') {
          setHealthStatus('healthy')
          return
        }
        setHealthStatus('down')
        setHealthError('Backend reported an unhealthy status.')
      } catch (error) {
        if (!mounted) return
        setHealthStatus('down')
        setHealthError('Backend unreachable. Start FastAPI on 127.0.0.1:8000.')
        notifyError('Impossible de contacter le backend.')
      }
    }

    verifyBackend()

    return () => {
      mounted = false
    }
  }, [notifyError])

  const handleMidiGenerated = (entry: MidiFileEntry) => {
    setMidiFiles((prev) => {
      if (prev.some((item) => item.filename === entry.filename)) {
        return prev
      }
      return [entry, ...prev]
    })
    notifySuccess('MIDI genere avec succes.')
  }

  const handleRemoveMidi = (filename: string) => {
    setMidiFiles((prev) => prev.filter((item) => item.filename !== filename))
  }

  const isBackendReady = useMemo(() => healthStatus === 'healthy', [healthStatus])

  return (
    <Layout>
      <Toast />
      <Header
        activeTab={activeTab}
        tabs={TAB_ITEMS}
        onTabChange={setActiveTab}
        healthStatus={healthStatus}
      />

      {healthError && <ErrorMessage message={healthError} />}
      {healthStatus === 'checking' && <LoadingSpinner label="Verification backend..." />}

      {activeTab === 'notes' && (
        <section className="grid gap-8 lg:grid-cols-2">
          <NoteConverter disabled={!isBackendReady} />
          <SequenceConverter disabled={!isBackendReady} />
        </section>
      )}

      {activeTab === 'midi' && (
        <section className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)]">
          <div className="space-y-6">
            <SolfaToMidi
              disabled={!isBackendReady}
              onGenerated={handleMidiGenerated}
            />
            <MidiToSolfa
              disabled={!isBackendReady}
              midiFiles={midiFiles}
            />
          </div>
          <div className="space-y-6">
            <MidiPlayer files={midiFiles} />
            <FileList files={midiFiles} onRemove={handleRemoveMidi} />
          </div>
        </section>
      )}

      {activeTab === 'files' && (
        <section className="space-y-6">
          <FileUpload disabled={!isBackendReady} />
        </section>
      )}
    </Layout>
  )
}

export default App
