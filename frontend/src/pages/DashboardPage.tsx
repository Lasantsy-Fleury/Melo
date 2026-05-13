import { useEffect, useMemo, useState } from 'react'
import Layout from '../components/Layout/Layout'
import Header from '../components/Layout/Header'
import Sidebar from '../components/Layout/Sidebar'
import DashboardOverview from '../components/Layout/DashboardOverview'
import NoteConverter from '../components/Conversion/NoteConverter'
import SequenceConverter from '../components/Conversion/SequenceConverter'
import MidiPlayer from '../components/Audio/MidiPlayer'
import FileList from '../components/Audio/FileList'
import MidiToSolfa from '../components/Conversion/MidiToSolfa'
import AudioPlayer, { type AudioTrack } from '../components/Audio/AudioPlayer'
import MidiVisualizer from '../components/Audio/MidiVisualizer'
import ConversionHistory from '../components/Conversion/ConversionHistory'
import PartitionProcess from '../components/Partition/PartitionProcess'
import AudioTranscription from '../components/Transcription/AudioTranscription'
import AdvancedMidiStudio from '../components/Midi/AdvancedMidiStudio'
import OutputsLibrary from '../components/Library/OutputsLibrary'
import Toast from '../components/Common/Toast'
import ErrorMessage from '../components/Common/ErrorMessage'
import LoadingSpinner from '../components/Common/LoadingSpinner'
import { useToast } from '../hooks/useToast'
import { checkHealth } from '../services/conversionApi'
import type {
  ConversionHistoryEntry,
  Direction,
  MidiFileEntry,
  TabKey,
} from '../types/api.types'
import { TAB_ITEMS, API_URL } from '../utils/constants'
import { getConversionHistory } from '../utils/history'
import {
  clearAuthState,
  getAuthState,
  setAuthUser,
  type AuthUser,
} from '../utils/auth'

type HealthStatus = 'checking' | 'healthy' | 'down'

const DashboardPage = () => {
  const [activeTab, setActiveTab] = useState<TabKey>('notes')
  const [healthStatus, setHealthStatus] = useState<HealthStatus>('checking')
  const [healthError, setHealthError] = useState<string | null>(null)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [authUser, setAuthUserState] = useState<AuthUser | null>(null)
  const [authReady, setAuthReady] = useState(false)
  const [midiFiles, setMidiFiles] = useState<MidiFileEntry[]>([])
  const [audioTracksExtra, setAudioTracksExtra] = useState<AudioTrack[]>([])
  const [selectedMidiFilename, setSelectedMidiFilename] = useState<string | null>(null)
  const [notePrefill, setNotePrefill] = useState<
    { note: string; direction: Direction } | null
  >(null)
  const [sequencePrefill, setSequencePrefill] = useState<
    { sequence: string; direction: Direction } | null
  >(null)
  const [midiPrefill, setMidiPrefill] = useState<
    { sequence: string; tempo: number } | null
  >(null)
  const [midiToSolfaPrefill, setMidiToSolfaPrefill] = useState<
    { filename: string } | null
  >(null)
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

  useEffect(() => {
    const stored = getAuthState()
    if (stored?.user) {
      setAuthUserState(stored.user)
      setAuthReady(true)
      return
    }

    if (!stored?.tokens?.accessToken) {
      setAuthReady(true)
      return
    }

    const loadProfile = async () => {
      try {
        const response = await fetch(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${stored.tokens.accessToken}`,
          },
        })
        if (!response.ok) {
          throw new Error('Profile fetch failed')
        }
        const data = (await response.json()) as AuthUser
        setAuthUser(data)
        setAuthUserState(data)
      } catch {
        clearAuthState()
      } finally {
        setAuthReady(true)
      }
    }

    void loadProfile()
  }, [])

  const handleMidiGenerated = (entry: MidiFileEntry) => {
    setMidiFiles((prev) => {
      if (prev.some((item) => item.filename === entry.filename)) {
        return prev
      }
      return [entry, ...prev]
    })
    setSelectedMidiFilename(entry.filename)
    notifySuccess('MIDI genere avec succes.')
  }

  const handleRemoveMidi = (filename: string) => {
    setMidiFiles((prev) => prev.filter((item) => item.filename !== filename))
    if (selectedMidiFilename === filename) {
      setSelectedMidiFilename(null)
    }
  }

  const handleHistorySelect = (entry: ConversionHistoryEntry) => {
    if (entry.type === 'note') {
      setActiveTab('notes')
      setNotePrefill({
        note: entry.input,
        direction: entry.direction ?? 'to_solfege',
      })
      return
    }

    if (entry.type === 'sequence') {
      setActiveTab('notes')
      setSequencePrefill({
        sequence: entry.input,
        direction: entry.direction ?? 'to_solfege',
      })
      return
    }

    if (entry.type === 'solfa-to-midi') {
      setActiveTab('midi')
      setMidiPrefill({
        sequence: entry.input,
        tempo: 120,
      })
      return
    }

    if (entry.type === 'midi-to-solfa') {
      setActiveTab('midi')
      setMidiToSolfaPrefill({ filename: entry.input })
    }
  }

  const isBackendReady = useMemo(() => healthStatus === 'healthy', [healthStatus])
  const activeTabMeta = useMemo(
    () => TAB_ITEMS.find((tab) => tab.key === activeTab) ?? TAB_ITEMS[0],
    [activeTab],
  )

  const selectedMidi = useMemo(() => {
    if (!midiFiles.length) return null
    if (selectedMidiFilename) {
      return midiFiles.find((file) => file.filename === selectedMidiFilename) ?? midiFiles[0]
    }
    return midiFiles[0]
  }, [midiFiles, selectedMidiFilename])

  const audioTracks = useMemo(() => {
    const midiTracks = midiFiles.map((file) => ({
      id: `midi-${file.filename}`,
      label: file.filename,
      url: file.downloadUrl,
      type: 'midi' as const,
    }))

    return [...midiTracks, ...audioTracksExtra]
  }, [midiFiles, audioTracksExtra])

  const metrics = useMemo(() => {
    const historyCount = getConversionHistory().length
    return [
      {
        label: 'Conversions recentes',
        value: historyCount.toString(),
        detail: 'Historique local',
      },
      {
        label: 'Fichiers MIDI',
        value: midiFiles.length.toString(),
        detail: 'Dans cette session',
      },
      {
        label: 'Pistes audio',
        value: audioTracksExtra.length.toString(),
        detail: 'MP3 generees',
      },
    ]
  }, [audioTracksExtra.length, midiFiles.length])

  const handleLogout = () => {
    clearAuthState()
    setAuthUserState(null)
  }

  return (
    <Layout>
      <Toast />
      <div className="app-shell">
        <Sidebar
          collapsed={sidebarCollapsed}
          activeTab={activeTab}
          tabs={TAB_ITEMS}
          onTabChange={setActiveTab}
          onToggle={() => setSidebarCollapsed((prev) => !prev)}
        />
        <div className="app-main">
          <Header
            healthStatus={healthStatus}
            isSidebarCollapsed={sidebarCollapsed}
            onToggleSidebar={() => setSidebarCollapsed((prev) => !prev)}
            authUser={authUser}
            authReady={authReady}
            onLogout={handleLogout}
          />

          <DashboardOverview
            title={activeTabMeta.label}
            subtitle={activeTabMeta.description}
            metrics={metrics}
          />

          {healthError && <ErrorMessage message={healthError} />}
          {healthStatus === 'checking' && (
            <LoadingSpinner label="Verification backend..." />
          )}

          {activeTab === 'notes' && (
            <section className="app-content-grid">
              <div className="space-y-6">
                <NoteConverter disabled={!isBackendReady} prefill={notePrefill ?? undefined} />
                <SequenceConverter
                  disabled={!isBackendReady}
                  prefill={sequencePrefill ?? undefined}
                />
              </div>
              <ConversionHistory onSelect={handleHistorySelect} />
            </section>
          )}

          {activeTab === 'partition' && (
            <section className="space-y-6">
              <PartitionProcess />
            </section>
          )}

          {activeTab === 'transcription' && (
            <section className="space-y-6">
              <AudioTranscription />
            </section>
          )}

          {activeTab === 'midi' && (
            <section className="app-content-grid">
              <div className="space-y-6">
                <AdvancedMidiStudio
                  disabled={!isBackendReady}
                  onMidiGenerated={handleMidiGenerated}
                  onMp3Generated={(filename, url) => {
                    setAudioTracksExtra((prev) => [
                      ...prev,
                      {
                        id: `mp3-${filename}`,
                        label: filename,
                        url,
                        type: 'mp3',
                      },
                    ])
                  }}
                  prefill={midiPrefill ?? undefined}
                />
                <MidiToSolfa
                  disabled={!isBackendReady}
                  midiFiles={midiFiles}
                  prefill={midiToSolfaPrefill ?? undefined}
                />
                <ConversionHistory onSelect={handleHistorySelect} />
              </div>
              <div className="space-y-6">
                <MidiPlayer files={midiFiles} />
                <MidiVisualizer midiUrl={selectedMidi?.downloadUrl} />
                <AudioPlayer tracks={audioTracks} />
                <FileList
                  files={midiFiles}
                  onRemove={handleRemoveMidi}
                  onSelect={setSelectedMidiFilename}
                  selectedFilename={selectedMidiFilename}
                />
              </div>
            </section>
          )}

          {activeTab === 'library' && (
            <section className="space-y-6">
              <OutputsLibrary />
            </section>
          )}
        </div>
      </div>
    </Layout>
  )
}

export default DashboardPage
