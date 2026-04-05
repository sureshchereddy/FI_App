export default function FilterBar({ options, filters, onChange }) {
  const fields = [
    { key: 'garment_type', label: 'Type', values: options.garment_types },
    { key: 'style', label: 'Style', values: options.styles },
    { key: 'material', label: 'Material', values: options.materials },
    { key: 'pattern', label: 'Pattern', values: options.patterns },
    { key: 'season', label: 'Season', values: options.seasons },
    { key: 'occasion', label: 'Occasion', values: options.occasions },
    { key: 'consumer_profile', label: 'Consumer', values: options.consumer_profiles },
    { key: 'continent', label: 'Continent', values: options.continents },
    { key: 'country', label: 'Country', values: options.countries },
    { key: 'city', label: 'City', values: options.cities },
    { key: 'year', label: 'Year', values: (options.years || []).map(String) },
    { key: 'designer', label: 'Designer', values: options.designers },
  ]

  return (
    <div style={styles.container}>
      {fields.map(({ key, label, values }) =>
        values && values.length > 0 ? (
          <select
            key={key}
            value={filters[key] || ''}
            onChange={(e) => onChange(key, e.target.value)}
            style={styles.select}
          >
            <option value="">All {label}s</option>
            {values.map((v) => (
              <option key={v} value={v}>{v}</option>
            ))}
          </select>
        ) : null
      )}
      {Object.values(filters).some(Boolean) && (
        <button onClick={() => onChange('__clear__')} style={styles.clearBtn}>
          Clear Filters
        </button>
      )}
    </div>
  )
}

const styles = {
  container: { display: 'flex', flexWrap: 'wrap', gap: 8, padding: '12px 0' },
  select: { padding: '7px 10px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, background: '#fff', cursor: 'pointer' },
  clearBtn: { padding: '7px 14px', background: '#eee', border: '1px solid #ccc', borderRadius: 4, cursor: 'pointer', fontSize: 13 },
}
