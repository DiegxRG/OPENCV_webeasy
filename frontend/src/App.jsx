import { useState, useCallback, useEffect } from 'react'
import TopBar from './components/TopBar'
import Sidebar from './components/Sidebar'
import VideoFeed from './components/VideoFeed'
import ControlPanel from './components/ControlPanel'
import DataVizLab from './components/DataVizLab'


const DEFAULT_SETTINGS = {
  mode: 'camera',
  shape: 'rectangle',
  color: '#00ff88',
  thickness: 2,
  filled: false,
  alpha: 0.5,
  ksize: 15,
  canny_t1: 50,
  canny_t2: 150,
  hue: 60,
  hue_range: 30,
}

export default function App() {
  const [activeLab, setActiveLab] = useState('vision') // 'vision' or 'dataviz'
  const [settings, setSettings] = useState(DEFAULT_SETTINGS)
  const [wsStatus, setWsStatus] = useState('connecting')
  const [fps, setFps] = useState(0)
  const [overlayLoaded, setOverlayLoaded] = useState(false)

  // Check health on mount
  useEffect(() => {
    fetch('/api/health')
      .then(r => r.json())
      .then(data => {
        if (data.overlay_loaded) setOverlayLoaded(true)
      })
      .catch(() => {})
  }, [])

  const updateSetting = useCallback((key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }))
  }, [])

  const updateSettings = useCallback((partial) => {
    setSettings(prev => ({ ...prev, ...partial }))
  }, [])

  const handleModeChange = useCallback((mode) => {
    setSettings(prev => ({ ...prev, mode }))
  }, [])

  return (
    <div className="h-screen flex flex-col bg-app overflow-hidden text-text">
      {/* Top Bar */}
      <TopBar 
        wsStatus={wsStatus} 
        fps={fps} 
        mode={settings.mode} 
        activeLab={activeLab}
        setActiveLab={setActiveLab}
      />

      {/* Main Content */}
      <div className="flex flex-1 overflow-hidden">
        {activeLab === 'vision' ? (
          <div key="vision" className="flex flex-1 overflow-hidden">
            <Sidebar
              activeMode={settings.mode}
              onModeChange={handleModeChange}
            />
            <div className="flex-1 flex items-center justify-center bg-app p-4">
              <VideoFeed
                settings={settings}
                onStatusChange={setWsStatus}
                onFpsUpdate={setFps}
              />
            </div>
            <ControlPanel
              settings={settings}
              updateSetting={updateSetting}
              updateSettings={updateSettings}
              overlayLoaded={overlayLoaded}
              onOverlayLoaded={() => setOverlayLoaded(true)}
            />
          </div>
        ) : (
          <div key="dataviz" className="flex flex-1 overflow-hidden">
            <DataVizLab />
          </div>
        )}
      </div>
    </div>
  )
}
