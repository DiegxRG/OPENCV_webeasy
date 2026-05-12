const STATUS_CONFIG = {
  connected:    { color: 'bg-accent',  text: 'text-accent',  label: 'CONNECTED' },
  connecting:   { color: 'bg-warning', text: 'text-warning', label: 'CONNECTING' },
  disconnected: { color: 'bg-danger',  text: 'text-danger',  label: 'DISCONNECTED' },
  error:        { color: 'bg-danger',  text: 'text-danger',  label: 'ERROR' },
}

const MODE_LABELS = {
  camera: 'Camera',
  grayscale: 'Grayscale',
  face_detection: 'Face Detection',
  draw_shapes: 'Draw Shapes',
  text_demo: 'Text Demo',
  blur: 'Gaussian Blur',
  canny: 'Canny Edges',
  contours: 'Contours',
  add: 'cv2.add',
  weighted: 'addWeighted',
  subtract: 'cv2.subtract',
  absdiff: 'cv2.absdiff',
  bitwise_and: 'Bitwise AND',
  bitwise_or: 'Bitwise OR',
  bitwise_xor: 'Bitwise XOR',
  bitwise_not: 'Bitwise NOT',
  color_detection: 'Color Detection',
  motion: 'Motion Detection',
  template: 'Template Match',
  sketch: 'Sketch',
  cartoon: 'Cartoon',
}

export default function TopBar({ wsStatus, fps, mode, activeLab, setActiveLab }) {
  const status = STATUS_CONFIG[wsStatus] || STATUS_CONFIG.error

  return (
    <header className="h-12 bg-topbar border-b border-border flex items-center px-4 justify-between shrink-0">
      {/* Logo */}
      <div className="flex items-center gap-3">
        <h1 className="font-ui text-xl font-bold tracking-wider">
          <span className="text-accent">cv</span>
          <span className="text-txt-bright">LAB</span>
        </h1>
        <div className="h-5 w-px bg-border-dim" />
        <span className="text-txt-dim text-xs tracking-wide hidden sm:block">
          OpenCV Vision System
        </span>
      </div>

      {/* Center: Lab Switcher */}
      <div className="absolute left-1/2 -translate-x-1/2 flex items-center bg-surface border border-border rounded-full p-1 gap-1">
        <button
          onClick={() => setActiveLab('vision')}
          className={`px-4 py-1.5 rounded-full text-xs font-ui font-bold tracking-widest uppercase transition-all duration-200 ${
            activeLab === 'vision' 
              ? 'bg-accent/20 text-accent border border-accent/30 shadow-[0_0_10px_rgba(0,255,136,0.1)]' 
              : 'text-txt-dim hover:text-txt-bright hover:bg-surface2 border border-transparent'
          }`}
        >
          Vision Lab
        </button>
        <button
          onClick={() => setActiveLab('dataviz')}
          className={`px-4 py-1.5 rounded-full text-xs font-ui font-bold tracking-widest uppercase transition-all duration-200 ${
            activeLab === 'dataviz' 
              ? 'bg-accent2/20 text-accent2 border border-accent2/30 shadow-[0_0_10px_rgba(0,212,255,0.1)]' 
              : 'text-txt-dim hover:text-txt-bright hover:bg-surface2 border border-transparent'
          }`}
        >
          Data Viz Lab
        </button>
      </div>

      {/* Right side: Status + FPS (Only show in vision mode) */}
      <div className="flex items-center gap-4">
        {activeLab === 'vision' && (
          <div className="contents">
            {/* FPS counter */}
            <div className="flex items-center gap-1.5">
              <span className="text-txt-dim text-xs font-mono">FPS</span>
              <span className="text-accent2 text-sm font-mono font-semibold tabular-nums min-w-[28px] text-right">
                {fps}
              </span>
            </div>

            <div className="h-5 w-px bg-border-dim" />

            {/* Connection status */}
            <div className="flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full ${status.color} ${wsStatus === 'connected' ? 'animate-pulse-glow' : ''}`} />
              <span className={`text-xs font-mono tracking-wide ${status.text}`}>
                {status.label}
              </span>
            </div>
            
            <div className="h-5 w-px bg-border-dim mx-2" />
            {/* Active Mode Badge */}
            <div className="bg-surface2 border border-border rounded-md px-3 py-1 flex items-center gap-2">
              <div className="w-1.5 h-1.5 rounded-full bg-accent animate-pulse-glow" />
              <span className="text-accent text-[10px] font-mono font-medium tracking-wide uppercase">
                {MODE_LABELS[mode] || mode}
              </span>
            </div>
          </div>
        )}
      </div>
    </header>
  )
}
