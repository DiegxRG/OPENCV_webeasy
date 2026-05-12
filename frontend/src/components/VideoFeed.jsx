import { useEffect, useRef, useCallback } from 'react'

export default function VideoFeed({ settings, onStatusChange, onFpsUpdate }) {
  const imgRef = useRef(null)
  const wsRef = useRef(null)
  const settingsRef = useRef(settings)
  const fpsCountRef = useRef(0)
  const fpsIntervalRef = useRef(null)

  // Keep settings ref in sync
  useEffect(() => {
    settingsRef.current = settings
    // Send updated settings through WebSocket if connected
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(settings))
    }
  }, [settings])

  const connectWs = useCallback(() => {
    onStatusChange('connecting')

    // Determine WebSocket URL based on current location
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/video`

    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      onStatusChange('connected')
      // Send current settings immediately
      ws.send(JSON.stringify(settingsRef.current))
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.frame && imgRef.current) {
          imgRef.current.src = `data:image/jpeg;base64,${data.frame}`
          fpsCountRef.current++
        }
        if (data.error) {
          console.error('Server error:', data.error)
          onStatusChange('error')
        }
      } catch (e) {
        console.error('Parse error:', e)
      }
    }

    ws.onerror = () => {
      onStatusChange('error')
    }

    ws.onclose = () => {
      onStatusChange('disconnected')
      wsRef.current = null
      // Reconnect after 2 seconds
      setTimeout(connectWs, 2000)
    }
  }, [onStatusChange])

  // FPS counter
  useEffect(() => {
    fpsIntervalRef.current = setInterval(() => {
      onFpsUpdate(fpsCountRef.current)
      fpsCountRef.current = 0
    }, 1000)

    return () => clearInterval(fpsIntervalRef.current)
  }, [onFpsUpdate])

  // Connect WebSocket on mount
  useEffect(() => {
    connectWs()

    return () => {
      if (wsRef.current) {
        wsRef.current.onclose = null  // prevent reconnect on cleanup
        wsRef.current.close()
      }
    }
  }, [connectWs])

  return (
    <div className="flex flex-col items-center gap-3">
      {/* Video container */}
      <div className="video-container glow-accent">
        <img
          ref={imgRef}
          alt="Video Feed"
          className="w-full h-full object-cover"
          draggable={false}
        />
        {/* Scanline overlay effect */}
        <div
          className="absolute inset-0 pointer-events-none opacity-[0.03]"
          style={{
            backgroundImage: 'repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,255,136,0.1) 2px, rgba(0,255,136,0.1) 4px)',
          }}
        />
        {/* Corner decorations */}
        <div className="absolute top-0 left-0 w-4 h-4 border-l-2 border-t-2 border-accent opacity-60" />
        <div className="absolute top-0 right-0 w-4 h-4 border-r-2 border-t-2 border-accent opacity-60" />
        <div className="absolute bottom-0 left-0 w-4 h-4 border-l-2 border-b-2 border-accent opacity-60" />
        <div className="absolute bottom-0 right-0 w-4 h-4 border-r-2 border-b-2 border-accent opacity-60" />
      </div>

      {/* Resolution info */}
      <div className="flex items-center gap-3 text-txt-dim text-[10px] font-mono tracking-widest uppercase">
        <span>640 × 480</span>
        <span className="text-border">|</span>
        <span>JPEG</span>
        <span className="text-border">|</span>
        <span>WebSocket</span>
      </div>
    </div>
  )
}
