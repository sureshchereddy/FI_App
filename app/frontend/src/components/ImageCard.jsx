import { useState } from 'react'
import { updateAnnotations } from '../api'

export default function ImageCard({ image, onUpdated }) {
  const [showDetail, setShowDetail] = useState(false)

  return (
    <>
      <div style={styles.card} onClick={() => setShowDetail(true)}>
        <img src={image.file_path} alt={image.filename} style={styles.img} />
        <div style={styles.info}>
          <p style={styles.type}>{image.garment_type || '—'}</p>
          <p style={styles.sub}>{image.style} · {image.occasion}</p>
          {image.user_tags?.length > 0 && (
            <div style={styles.tags}>
              {image.user_tags.map((t) => <span key={t} style={styles.tag}>{t}</span>)}
            </div>
          )}
        </div>
      </div>

      {showDetail && (
        <DetailModal
          image={image}
          onClose={() => setShowDetail(false)}
          onUpdated={(updated) => { onUpdated(updated); setShowDetail(false) }}
        />
      )}
    </>
  )
}

function DetailModal({ image, onClose, onUpdated }) {
  const [tags, setTags] = useState((image.user_tags || []).join(', '))
  const [notes, setNotes] = useState(image.user_notes || '')
  const [observations, setObservations] = useState(image.user_observations || '')
  const [saving, setSaving] = useState(false)

  const save = async () => {
    setSaving(true)
    const updated = await updateAnnotations(image.id, {
      user_tags: tags.split(',').map((t) => t.trim()).filter(Boolean),
      user_notes: notes,
      user_observations: observations,
    })
    setSaving(false)
    onUpdated(updated)
  }

  return (
    <div style={styles.overlay} onClick={onClose}>
      <div style={styles.modal} onClick={(e) => e.stopPropagation()}>
        <button style={styles.close} onClick={onClose}>✕</button>
        <div style={styles.modalInner}>
          <img src={image.file_path} alt={image.filename} style={styles.modalImg} />
          <div style={styles.modalContent}>
            <h3 style={{ margin: '0 0 12px' }}>{image.filename}</h3>

            <Section title="AI Description">
              <p style={styles.desc}>{image.description}</p>
            </Section>

            <Section title="AI Attributes">
              <table style={styles.attrTable}>
                <tbody>
                  {[
                    ['Type', image.garment_type],
                    ['Style', image.style],
                    ['Material', image.material],
                    ['Colors', (image.color_palette || []).join(', ')],
                    ['Pattern', image.pattern],
                    ['Season', image.season],
                    ['Occasion', image.occasion],
                    ['Consumer', image.consumer_profile],
                    ['Location', [image.city, image.country, image.continent].filter(Boolean).join(', ')],
                    ['Date', [image.month, image.year].filter(Boolean).join(' / ')],
                  ].map(([k, v]) => v ? (
                    <tr key={k}>
                      <td style={styles.attrKey}>{k}</td>
                      <td>{v}</td>
                    </tr>
                  ) : null)}
                </tbody>
              </table>
              {image.trend_notes && <p style={{ fontStyle: 'italic', marginTop: 8, color: '#555' }}>{image.trend_notes}</p>}
            </Section>

            <Section title="Your Annotations (designer-authored)">
              <label style={styles.label}>Tags (comma-separated)</label>
              <input value={tags} onChange={(e) => setTags(e.target.value)} style={styles.input} />
              <label style={styles.label}>Notes</label>
              <textarea value={notes} onChange={(e) => setNotes(e.target.value)} rows={2} style={styles.input} />
              <label style={styles.label}>Observations</label>
              <textarea value={observations} onChange={(e) => setObservations(e.target.value)} rows={2} style={styles.input} />
              <button onClick={save} disabled={saving} style={styles.saveBtn}>
                {saving ? 'Saving...' : 'Save Annotations'}
              </button>
            </Section>
          </div>
        </div>
      </div>
    </div>
  )
}

function Section({ title, children }) {
  return (
    <div style={{ marginBottom: 16 }}>
      <h4 style={{ margin: '0 0 6px', color: '#1a1a2e', fontSize: 13, textTransform: 'uppercase', letterSpacing: 1 }}>{title}</h4>
      {children}
    </div>
  )
}

const styles = {
  card: { background: '#fff', borderRadius: 8, overflow: 'hidden', cursor: 'pointer', boxShadow: '0 1px 4px rgba(0,0,0,.1)', transition: 'transform .15s', ':hover': { transform: 'scale(1.02)' } },
  img: { width: '100%', aspectRatio: '4/5', objectFit: 'cover' },
  info: { padding: '10px 12px' },
  type: { margin: 0, fontWeight: 600, fontSize: 14 },
  sub: { margin: '4px 0 6px', fontSize: 12, color: '#777' },
  tags: { display: 'flex', flexWrap: 'wrap', gap: 4 },
  tag: { background: '#e8f4fd', color: '#0072b1', padding: '2px 7px', borderRadius: 12, fontSize: 11 },
  overlay: { position: 'fixed', inset: 0, background: 'rgba(0,0,0,.6)', zIndex: 1000, display: 'flex', alignItems: 'center', justifyContent: 'center' },
  modal: { background: '#fff', borderRadius: 10, width: '90%', maxWidth: 860, maxHeight: '90vh', overflowY: 'auto', position: 'relative', padding: 24 },
  close: { position: 'absolute', top: 12, right: 14, background: 'none', border: 'none', fontSize: 20, cursor: 'pointer' },
  modalInner: { display: 'flex', gap: 24, flexWrap: 'wrap' },
  modalImg: { width: 280, objectFit: 'cover', borderRadius: 6, flexShrink: 0 },
  modalContent: { flex: 1, minWidth: 260 },
  desc: { fontSize: 13, color: '#333', lineHeight: 1.6, margin: 0 },
  attrTable: { borderCollapse: 'collapse', fontSize: 13, width: '100%' },
  attrKey: { fontWeight: 600, paddingRight: 12, paddingBottom: 4, color: '#555', width: 90, verticalAlign: 'top' },
  label: { display: 'block', fontSize: 12, fontWeight: 600, color: '#555', marginBottom: 3, marginTop: 8 },
  input: { width: '100%', padding: '7px 9px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, boxSizing: 'border-box', fontFamily: 'inherit' },
  saveBtn: { marginTop: 10, padding: '8px 18px', background: '#1a1a2e', color: '#fff', border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 13 },
}
