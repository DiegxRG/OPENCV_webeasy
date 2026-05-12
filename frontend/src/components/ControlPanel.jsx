import ImageUploader from './ImageUploader'

const SHAPES = ['rectangle','circle','line','triangle','ellipse','polygon','all']

const NEEDS_OVERLAY = ['add','weighted','subtract','absdiff','bitwise_and','bitwise_or','bitwise_xor']

const MODE_DESC = {
  camera: 'Raw webcam feed without processing.',
  grayscale: 'Converts the image to grayscale using cv2.cvtColor.',
  face_detection: 'Detects faces and eyes using Haar cascades.',
  text_demo: 'Shows all 6 OpenCV font families with different colors.',
  contours: 'Finds contours using threshold + findContours.',
  motion: 'Compares current frame with previous to detect movement.',
  template: 'Uses matchTemplate to find a region in the frame.',
  sketch: 'Pencil sketch effect using divide + GaussianBlur.',
  cartoon: 'Cartoon effect with bilateral filter + adaptive threshold.',
  bitwise_not: 'Inverts all pixel colors using bitwise NOT.',
  add: 'Saturated pixel addition (cv2.add). Requires overlay image.',
  subtract: 'Saturated pixel subtraction (cv2.subtract). Requires overlay.',
  absdiff: 'Absolute difference |frame - overlay|. Requires overlay.',
  bitwise_and: 'Bitwise AND with mask from overlay. Requires overlay.',
  bitwise_or: 'Bitwise OR merge of frame and overlay.',
  bitwise_xor: 'Bitwise XOR highlights differences.',
}

function SliderControl({ label, value, min, max, step, unit, onChange }) {
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between items-center">
        <label className="text-[10px] font-mono text-txt-dim uppercase tracking-wider">{label}</label>
        <span className="text-xs font-mono text-accent tabular-nums">{value}{unit || ''}</span>
      </div>
      <input type="range" min={min} max={max} step={step || 1} value={value}
        onChange={e => onChange(parseFloat(e.target.value))} className="w-full" />
      <div className="flex justify-between text-[9px] font-mono text-txt-dim">
        <span>{min}</span><span>{max}</span>
      </div>
    </div>
  )
}

export default function ControlPanel({ settings, updateSetting, overlayLoaded, onOverlayLoaded }) {
  const mode = settings.mode
  const needsOverlay = NEEDS_OVERLAY.includes(mode)

  return (
    <aside className="w-72 bg-surface border-l border-border flex flex-col shrink-0 overflow-y-auto">
      <div className="px-4 py-3 border-b border-border-dim">
        <h2 className="font-ui text-sm font-bold text-txt-dim tracking-[0.2em] uppercase">Controls</h2>
      </div>

      <div className="flex-1 p-4 space-y-5">
        {/* Draw Shapes controls */}
        {mode === 'draw_shapes' && (
          <div className="space-y-4 animate-fade-in">
            <div className="space-y-1.5">
              <label className="text-[10px] font-mono text-txt-dim uppercase tracking-wider">Shape</label>
              <div className="grid grid-cols-2 gap-1.5">
                {SHAPES.map(s => (
                  <button key={s} onClick={() => updateSetting('shape', s)}
                    className={`px-2 py-1.5 rounded text-[10px] font-mono transition-all duration-150 ${
                      settings.shape === s
                        ? 'bg-accent/20 text-accent border border-accent/40'
                        : 'bg-surface2 text-txt-dim border border-border hover:text-txt hover:border-accent/30'
                    }`}>
                    {s}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-[10px] font-mono text-txt-dim uppercase tracking-wider">Color</label>
              <div className="flex items-center gap-3">
                <input type="color" value={settings.color} onChange={e => updateSetting('color', e.target.value)} />
                <span className="text-xs font-mono text-txt">{settings.color}</span>
              </div>
            </div>

            <SliderControl label="Thickness" value={settings.thickness} min={1} max={10} onChange={v => updateSetting('thickness', v)} />

            <div className="flex items-center justify-between">
              <label className="text-[10px] font-mono text-txt-dim uppercase tracking-wider">Filled</label>
              <button onClick={() => updateSetting('filled', !settings.filled)}
                className={`w-10 h-5 rounded-full transition-all duration-200 relative ${settings.filled ? 'bg-accent' : 'bg-border'}`}>
                <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white transition-all duration-200 ${settings.filled ? 'left-[22px]' : 'left-0.5'}`} />
              </button>
            </div>
          </div>
        )}

        {/* Blur controls */}
        {mode === 'blur' && (
          <div className="animate-fade-in">
            <SliderControl label="Kernel Size" value={settings.ksize} min={1} max={61} step={2} onChange={v => updateSetting('ksize', v)} />
          </div>
        )}

        {/* Canny controls */}
        {mode === 'canny' && (
          <div className="space-y-4 animate-fade-in">
            <SliderControl label="Threshold 1 (low)" value={settings.canny_t1} min={0} max={100} onChange={v => updateSetting('canny_t1', v)} />
            <SliderControl label="Threshold 2 (high)" value={settings.canny_t2} min={50} max={300} onChange={v => updateSetting('canny_t2', v)} />
          </div>
        )}

        {/* Weighted controls */}
        {mode === 'weighted' && (
          <div className="space-y-4 animate-fade-in">
            <SliderControl label="Alpha (camera weight)" value={settings.alpha} min={0} max={1} step={0.01} onChange={v => updateSetting('alpha', v)} />
            <ImageUploader overlayLoaded={overlayLoaded} onOverlayLoaded={onOverlayLoaded} />
          </div>
        )}

        {/* Color Detection controls */}
        {mode === 'color_detection' && (
          <div className="space-y-4 animate-fade-in">
            <SliderControl label="Hue (HSV)" value={settings.hue} min={0} max={180} onChange={v => updateSetting('hue', v)} />
            <SliderControl label="Hue Range" value={settings.hue_range} min={5} max={60} onChange={v => updateSetting('hue_range', v)} />
            <div className="p-3 rounded-lg bg-surface2 border border-border-dim">
              <p className="text-[10px] font-mono text-txt-dim mb-2">HSV HUE REFERENCE</p>
              <div className="space-y-1 text-[9px] font-mono">
                <div className="flex justify-between"><span className="text-red-400">Rojo</span><span className="text-txt-dim">0-10, 170-180</span></div>
                <div className="flex justify-between"><span className="text-orange-400">Naranja</span><span className="text-txt-dim">10-25</span></div>
                <div className="flex justify-between"><span className="text-yellow-400">Amarillo</span><span className="text-txt-dim">25-35</span></div>
                <div className="flex justify-between"><span className="text-green-400">Verde</span><span className="text-txt-dim">35-85</span></div>
                <div className="flex justify-between"><span className="text-blue-400">Azul</span><span className="text-txt-dim">85-130</span></div>
                <div className="flex justify-between"><span className="text-purple-400">Morado</span><span className="text-txt-dim">130-160</span></div>
              </div>
            </div>
          </div>
        )}

        {/* Overlay upload for arithmetic/bitwise modes (except weighted which has its own) */}
        {needsOverlay && mode !== 'weighted' && (
          <div className="animate-fade-in">
            <ImageUploader overlayLoaded={overlayLoaded} onOverlayLoaded={onOverlayLoaded} />
            {!overlayLoaded && (
              <div className="mt-3 p-2.5 rounded-lg bg-warning/10 border border-warning/30">
                <p className="text-warning text-[10px] font-mono">⚠ This mode requires an overlay image</p>
              </div>
            )}
          </div>
        )}

        {/* Mode description for modes with no controls */}
        {MODE_DESC[mode] && !['draw_shapes','blur','canny','weighted','color_detection'].includes(mode) && !needsOverlay && (
          <div className="animate-fade-in p-3 rounded-lg bg-surface2 border border-border-dim">
            <p className="text-xs font-mono text-txt leading-relaxed">{MODE_DESC[mode]}</p>
          </div>
        )}

        {/* Description for modes with controls too */}
        {MODE_DESC[mode] && ['draw_shapes','blur','canny','weighted','color_detection'].includes(mode) && (
          <div className="p-3 rounded-lg bg-surface2 border border-border-dim mt-2">
            <p className="text-[10px] font-mono text-txt-dim leading-relaxed">{MODE_DESC[mode]}</p>
          </div>
        )}
      </div>
    </aside>
  )
}
