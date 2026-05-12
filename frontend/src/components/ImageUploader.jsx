import { useState } from 'react'

export default function ImageUploader({ overlayLoaded, onOverlayLoaded }) {
  const [uploading, setUploading] = useState(false)
  const [fileName, setFileName] = useState(null)
  const [error, setError] = useState(null)

  const handleUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    setError(null)
    const formData = new FormData()
    formData.append('file', file)
    try {
      const res = await fetch('/api/upload-overlay', { method: 'POST', body: formData })
      const data = await res.json()
      if (data.status === 'ok') { setFileName(data.filename); onOverlayLoaded() }
      else setError(data.message || 'Upload failed')
    } catch { setError('Connection error') }
    finally { setUploading(false) }
  }

  return (
    <div className="space-y-3">
      <label className="font-ui text-xs font-bold text-txt-dim tracking-wider uppercase block">Overlay Image</label>
      <label className={`flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg border border-dashed cursor-pointer transition-all duration-200 ${overlayLoaded ? 'border-accent/40 bg-accent/5 hover:bg-accent/10' : 'border-border hover:border-accent/60 hover:bg-surface2'}`}>
        <input type="file" accept="image/*" onChange={handleUpload} className="hidden" id="overlay-upload" />
        {uploading ? (
          <span className="text-warning text-xs font-mono animate-pulse">Uploading...</span>
        ) : overlayLoaded ? (
          <span className="text-accent text-xs font-mono">✓ {fileName || 'Image loaded'}</span>
        ) : (
          <span className="text-txt-dim text-xs font-mono">📷 Upload image</span>
        )}
      </label>
      {error && <p className="text-danger text-[10px] font-mono">{error}</p>}
    </div>
  )
}
