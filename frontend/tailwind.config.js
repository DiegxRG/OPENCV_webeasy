/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        app:          '#060b0f',
        surface:      '#0b1520',
        surface2:     '#0f1d2a',
        topbar:       '#070e15',
        border:       '#1a3044',
        'border-dim': '#112030',
        accent:       '#00ff88',
        'accent-dim': '#00cc6a',
        accent2:      '#00d4ff',
        danger:       '#ff3d5a',
        warning:      '#ffaa00',
        'txt':        '#b8cdd8',
        'txt-dim':    '#4a6678',
        'txt-bright': '#e0eef8',
      },
      fontFamily: {
        mono:  ['"JetBrains Mono"', 'monospace'],
        ui:    ['"Rajdhani"', 'sans-serif'],
      },
      animation: {
        'pulse-glow': 'pulseGlow 2s ease-in-out infinite',
        'fade-in':    'fadeIn 0.3s ease-out',
        'slide-down': 'slideDown 0.25s ease-out',
      },
      keyframes: {
        pulseGlow: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.6' },
        },
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(-4px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideDown: {
          '0%': { opacity: '0', maxHeight: '0' },
          '100%': { opacity: '1', maxHeight: '500px' },
        },
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
  ],
}
