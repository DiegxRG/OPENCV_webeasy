import { useState } from 'react'

const CATEGORIES = [
  {
    label: 'BÁSICO',
    icon: '◈',
    modes: [
      { id: 'camera',    label: 'Camera',    desc: 'Raw webcam feed' },
      { id: 'grayscale', label: 'Grayscale', desc: 'Convert to grayscale' },
    ],
  },
  {
    label: 'DETECCIÓN',
    icon: '◎',
    modes: [
      { id: 'face_detection',  label: 'Face Detection',  desc: 'Haar cascade face & eyes' },
      { id: 'contours',        label: 'Contours',        desc: 'Find & draw contours' },
      { id: 'motion',          label: 'Motion',          desc: 'Motion detection zones' },
      { id: 'color_detection', label: 'Color Detect',    desc: 'HSV color segmentation' },
    ],
  },
  {
    label: 'DIBUJO',
    icon: '✦',
    modes: [
      { id: 'draw_shapes', label: 'Shapes',    desc: 'Draw geometric shapes' },
      { id: 'text_demo',   label: 'Text Demo', desc: 'OpenCV font showcase' },
    ],
  },
  {
    label: 'FILTROS',
    icon: '◇',
    modes: [
      { id: 'blur',  label: 'Gaussian Blur', desc: 'Adjustable blur kernel' },
      { id: 'canny', label: 'Canny Edges',   desc: 'Edge detection' },
    ],
  },
  {
    label: 'ARITMÉTICA',
    icon: '△',
    modes: [
      { id: 'add',      label: 'cv2.add',         desc: 'Saturated addition' },
      { id: 'weighted', label: 'addWeighted',      desc: 'Alpha blend' },
      { id: 'subtract', label: 'cv2.subtract',     desc: 'Saturated subtraction' },
      { id: 'absdiff',  label: 'cv2.absdiff',      desc: 'Absolute difference' },
    ],
  },
  {
    label: 'BITWISE',
    icon: '⊕',
    modes: [
      { id: 'bitwise_and', label: 'AND',  desc: 'Bitwise AND with mask' },
      { id: 'bitwise_or',  label: 'OR',   desc: 'Bitwise OR merge' },
      { id: 'bitwise_xor', label: 'XOR',  desc: 'Bitwise XOR diff' },
      { id: 'bitwise_not', label: 'NOT',  desc: 'Invert colors' },
    ],
  },
  {
    label: 'EFECTOS',
    icon: '✧',
    modes: [
      { id: 'sketch',   label: 'Sketch',         desc: 'Pencil drawing effect' },
      { id: 'cartoon',  label: 'Cartoon',         desc: 'Cartoon stylization' },
      { id: 'template', label: 'Template Match',  desc: 'Template matching demo' },
    ],
  },
]

export default function Sidebar({ activeMode, onModeChange }) {
  const [collapsed, setCollapsed] = useState({})

  const toggleCategory = (label) => {
    setCollapsed(prev => ({ ...prev, [label]: !prev[label] }))
  }

  return (
    <aside className="w-56 bg-surface border-r border-border flex flex-col shrink-0 overflow-y-auto">
      {/* Sidebar header */}
      <div className="px-4 py-3 border-b border-border-dim">
        <h2 className="font-ui text-sm font-bold text-txt-dim tracking-[0.2em] uppercase">
          Modes
        </h2>
      </div>

      {/* Categories */}
      <nav className="flex-1 py-2">
        {CATEGORIES.map(cat => {
          const isCollapsed = collapsed[cat.label]
          const hasActive = cat.modes.some(m => m.id === activeMode)

          return (
            <div key={cat.label} className="mb-1">
              {/* Category header */}
              <button
                onClick={() => toggleCategory(cat.label)}
                className={`
                  w-full flex items-center gap-2 px-4 py-2 text-left
                  transition-colors duration-150
                  ${hasActive ? 'text-accent' : 'text-txt-dim hover:text-txt'}
                `}
              >
                <span className="text-xs">{cat.icon}</span>
                <span className="font-ui text-xs font-bold tracking-[0.15em] uppercase flex-1">
                  {cat.label}
                </span>
                <svg
                  className={`w-3 h-3 transition-transform duration-200 ${isCollapsed ? '-rotate-90' : ''}`}
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={2}
                >
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
                </svg>
              </button>

              {/* Mode buttons */}
              {!isCollapsed && (
                <div className="animate-fade-in">
                  {cat.modes.map(mode => {
                    const isActive = mode.id === activeMode
                    return (
                      <button
                        key={mode.id}
                        id={`mode-${mode.id}`}
                        onClick={() => onModeChange(mode.id)}
                        title={mode.desc}
                        className={`
                          w-full flex items-center gap-2 px-4 py-1.5 pl-8
                          text-left text-xs font-mono transition-all duration-150
                          ${isActive
                            ? 'text-accent bg-accent/10 border-l-2 border-accent'
                            : 'text-txt-dim hover:text-txt hover:bg-surface2 border-l-2 border-transparent'
                          }
                        `}
                      >
                        <span className={`w-1 h-1 rounded-full shrink-0 ${isActive ? 'bg-accent' : 'bg-border'}`} />
                        <span className="truncate">{mode.label}</span>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="px-4 py-3 border-t border-border-dim">
        <p className="text-[10px] font-mono text-txt-dim tracking-wide">
          21 MODES AVAILABLE
        </p>
      </div>
    </aside>
  )
}
