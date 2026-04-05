const API = ''

export const uploadImage = async (formData) => {
  const res = await fetch(`${API}/api/images`, { method: 'POST', body: formData })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export const listImages = async (filters = {}) => {
  const params = new URLSearchParams()
  Object.entries(filters).forEach(([k, v]) => { if (v) params.set(k, v) })
  const res = await fetch(`${API}/api/images?${params}`)
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export const searchImages = async (q) => {
  const res = await fetch(`${API}/api/search?q=${encodeURIComponent(q)}`)
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export const getFilterOptions = async () => {
  const res = await fetch(`${API}/api/filters`)
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export const updateAnnotations = async (id, annotation) => {
  const res = await fetch(`${API}/api/images/${id}/annotations`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(annotation),
  })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export const deleteImage = async (id) => {
  const res = await fetch(`${API}/api/images/${id}`, { method: 'DELETE' })
  if (!res.ok) throw new Error(await res.text())
}
