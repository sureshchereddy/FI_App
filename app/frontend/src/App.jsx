import { useEffect, useState, useCallback } from 'react'
import UploadPanel from './components/UploadPanel'
import FilterBar from './components/FilterBar'
import ImageCard from './components/ImageCard'
import { listImages, searchImages, getFilterOptions } from './api'

const EMPTY_FILTERS = {
  garment_type: '',
  style: '',
  material: '',
  pattern: '',
  season: '',
  occasion: '',
  consumer_profile: '',
  continent: '',
  country: '',
  city: '',
  year: '',
  designer: '',
}

export default function App() {
  const [images, setImages] = useState([])
  const [filterOptions, setFilterOptions] = useState({})
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [searchQuery, setSearchQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [loading, setLoading] = useState(false)
  const [tab, setTab] = useState('library')

  const loadFilterOptions = useCallback(async () => {
    try {
      const opts = await getFilterOptions()
      setFilterOptions(opts)
    } catch (_) {}
  }, [])

  const loadImages = useCallback(async () => {
    setLoading(true)
    try {
      const data = await listImages(filters)
      setImages(data)
    } finally {
      setLoading(false)
    }
  }, [filters])

  const doSearch = useCallback(async () => {
    if (!searchQuery.trim()) return loadImages()
    setSearching(true)
    try {
      const data = await searchImages(searchQuery)
      setImages(data)
    } finally {
      setSearching(false)
    }
  }, [searchQuery, loadImages])

  useEffect(() => { loadFilterOptions() }, [loadFilterOptions])
  useEffect(() => { if (!searchQuery) loadImages() }, [filters, loadImages, searchQuery])

  const handleFilterChange = (key, value) => {
    if (key === '__clear__') {
      setFilters(EMPTY_FILTERS)
    } else {
      setFilters((prev) => ({ ...prev, [key]: value }))
    }
  }

  const handleUploaded = (newImage) => {
    setImages((prev) => [newImage, ...prev])
    loadFilterOptions()
    setTab('library')
  }

  const handleUpdated = (updated) => {
    setImages((prev) => prev.map((img) => img.id === updated.id ? updated : img))
  }

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <h1 style={styles.title}>Fashion Inspiration</h1>
        <nav style={styles.nav}>
          <button style={tab === 'library' ? styles.activeTab : styles.tabBtn} onClick={() => setTab('library')}>Library</button>
          <button style={tab === 'upload' ? styles.activeTab : styles.tabBtn} onClick={() => setTab('upload')}>+ Upload</button>
        </nav>
      </header>

      <main style={styles.main}>
        {tab === 'upload' ? (
          <div style={styles.uploadWrap}>
            <UploadPanel onUploaded={handleUploaded} />
          </div>
        ) : (
          <>
            <div style={styles.searchRow}>
              <input
                type="text"
                placeholder='Search: "embroidered neckline", "artisan market"...'
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && doSearch()}
                style={styles.searchInput}
              />
              <button onClick={doSearch} disabled={searching} style={styles.searchBtn}>
                {searching ? '...' : 'Search'}
              </button>
              {searchQuery && (
                <button onClick={() => { setSearchQuery(''); loadImages() }} style={styles.clearSearch}>✕</button>
              )}
            </div>
            <FilterBar options={filterOptions} filters={filters} onChange={handleFilterChange} />
            {loading ? (
              <p style={styles.status}>Loading...</p>
            ) : images.length === 0 ? (
              <p style={styles.status}>No images found. Upload some to get started.</p>
            ) : (
              <div style={styles.grid}>
                {images.map((img) => (
                  <ImageCard key={img.id} image={img} onUpdated={handleUpdated} />
                ))}
              </div>
            )}
          </>
        )}
      </main>
    </div>
  )
}

const styles = {
  page: { minHeight: '100vh', background: '#f5f5f7', fontFamily: 'system-ui, sans-serif' },
  header: { background: '#1a1a2e', color: '#fff', padding: '0 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: 56 },
  title: { margin: 0, fontSize: 20, fontWeight: 700, letterSpacing: 1 },
  nav: { display: 'flex', gap: 8 },
  tabBtn: { background: 'transparent', color: '#aaa', border: 'none', padding: '6px 14px', cursor: 'pointer', borderRadius: 4, fontSize: 14 },
  activeTab: { background: '#fff', color: '#1a1a2e', border: 'none', padding: '6px 14px', cursor: 'pointer', borderRadius: 4, fontSize: 14, fontWeight: 600 },
  main: { maxWidth: 1400, margin: '0 auto', padding: '24px 20px' },
  uploadWrap: { maxWidth: 480, margin: '0 auto' },
  searchRow: { display: 'flex', gap: 8, marginBottom: 4 },
  searchInput: { flex: 1, padding: '9px 14px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14, background: '#fff' },
  searchBtn: { padding: '9px 20px', background: '#1a1a2e', color: '#fff', border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 14 },
  clearSearch: { padding: '9px 12px', background: '#eee', border: '1px solid #ccc', borderRadius: 4, cursor: 'pointer' },
  grid: { display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: 16, marginTop: 16 },
  status: { textAlign: 'center', color: '#888', marginTop: 60, fontSize: 15 },
}
