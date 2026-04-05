import { useState } from 'react'
import { uploadImage } from '../api'

export default function UploadPanel({ onUploaded }) {
  const [file, setFile] = useState(null)
  const [designer, setDesigner] = useState('')
  const [year, setYear] = useState('')
  const [month, setMonth] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) return
    setLoading(true)
    setError('')
    try {
      const fd = new FormData()
      fd.append('file', file)
      if (designer) fd.append('designer', designer)
      if (year) fd.append('year', year)
      if (month) fd.append('month', month)
      const result = await uploadImage(fd)
      onUploaded(result)
      setFile(null)
      e.target.reset()
    } catch (err) {
      setError(`Upload failed: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <h2 style={styles.heading}>Upload Garment Image</h2>
      <input
        type="file"
        accept="image/jpeg,image/png,image/webp"
        required
        onChange={(e) => setFile(e.target.files[0])}
        style={styles.fileInput}
      />
      <input
        type="text"
        placeholder="Designer name (optional)"
        value={designer}
        onChange={(e) => setDesigner(e.target.value)}
        style={styles.input}
      />
      <div style={styles.row}>
        <input
          type="number"
          placeholder="Year"
          value={year}
          onChange={(e) => setYear(e.target.value)}
          style={{ ...styles.input, flex: 1 }}
          min="2000"
          max="2100"
        />
        <input
          type="number"
          placeholder="Month (1-12)"
          value={month}
          onChange={(e) => setMonth(e.target.value)}
          style={{ ...styles.input, flex: 1 }}
          min="1"
          max="12"
        />
      </div>
      <button type="submit" disabled={loading || !file} style={styles.button}>
        {loading ? 'Classifying with AI...' : 'Upload & Classify'}
      </button>
      {error && <p style={styles.error}>{error}</p>}
    </form>
  )
}

const styles = {
  form: { background: '#fff', padding: 24, borderRadius: 8, boxShadow: '0 1px 4px rgba(0,0,0,.1)' },
  heading: { margin: '0 0 16px', fontSize: 18 },
  fileInput: { display: 'block', width: '100%', marginBottom: 10 },
  input: { display: 'block', width: '100%', padding: '8px 10px', marginBottom: 10, border: '1px solid #ddd', borderRadius: 4, fontSize: 14, boxSizing: 'border-box' },
  row: { display: 'flex', gap: 10 },
  button: { width: '100%', padding: '10px 0', background: '#1a1a2e', color: '#fff', border: 'none', borderRadius: 4, fontSize: 15, cursor: 'pointer' },
  error: { color: 'crimson', marginTop: 8, fontSize: 13 },
}
