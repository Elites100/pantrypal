// Small fetch wrapper: attaches the JWT, and transparently refreshes it once on a 401.
const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const tokens = {
  get access() { return localStorage.getItem('pp_access') },
  get refresh() { return localStorage.getItem('pp_refresh') },
  set(a, r) {
    localStorage.setItem('pp_access', a)
    if (r) localStorage.setItem('pp_refresh', r)
  },
  clear() {
    localStorage.removeItem('pp_access')
    localStorage.removeItem('pp_refresh')
  },
}

async function refreshAccess() {
  if (!tokens.refresh) return false
  const res = await fetch(`${BASE}/auth/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh: tokens.refresh }),
  })
  if (!res.ok) return false
  const data = await res.json()
  tokens.set(data.access, data.refresh)
  return true
}

export class ApiError extends Error {
  constructor(status, data) {
    super(typeof data === 'string' ? data : 'Request failed')
    this.status = status
    this.data = data
  }
  // Flatten DRF validation errors ({field: ["msg"]}) into one readable string.
  get readable() {
    if (!this.data || typeof this.data !== 'object') return this.message
    return Object.entries(this.data)
      .map(([k, v]) => {
        const msg = Array.isArray(v) ? v.join(' ') : String(v)
        return k === 'detail' || k === 'non_field_errors' ? msg : `${k}: ${msg}`
      })
      .join(' · ')
  }
}

async function request(path, { method = 'GET', body, auth = true } = {}, retry = true) {
  const headers = { 'Content-Type': 'application/json' }
  if (auth && tokens.access) headers.Authorization = `Bearer ${tokens.access}`
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })
  if (res.status === 401 && auth && retry && (await refreshAccess())) {
    return request(path, { method, body, auth }, false)
  }
  if (res.status === 204) return null
  let data = null
  try { data = await res.json() } catch { /* empty body */ }
  if (!res.ok) {
    if (res.status === 401 && auth) {
      tokens.clear()
      window.dispatchEvent(new Event('pp-logout'))
    }
    throw new ApiError(res.status, data)
  }
  return data
}

const qs = (params = {}) => {
  const clean = Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined),
  )
  const s = new URLSearchParams(clean).toString()
  return s ? `?${s}` : ''
}

export const api = {
  isLoggedIn: () => !!tokens.access,
  async login(username, password) {
    const d = await request('/auth/login/', { method: 'POST', body: { username, password }, auth: false })
    tokens.set(d.access, d.refresh)
  },
  async register(username, email, password) {
    await request('/auth/register/', { method: 'POST', body: { username, email, password }, auth: false })
    await api.login(username, password)
  },
  logout: () => tokens.clear(),

  listPantry: (params) => request(`/pantry/${qs({ ...params, ordering: params?.ordering || 'expiration_date' })}`),
  createPantry: (body) => request('/pantry/', { method: 'POST', body }),
  updatePantry: (id, body) => request(`/pantry/${id}/`, { method: 'PATCH', body }),
  deletePantry: (id) => request(`/pantry/${id}/`, { method: 'DELETE' }),
  expiring: (days = 7) => request(`/pantry/expiring/?days=${days}`),
  summary: () => request('/pantry/summary/'),

  listShopping: () => request('/shopping-list/'),
  createShopping: (body) => request('/shopping-list/', { method: 'POST', body }),
  updateShopping: (id, body) => request(`/shopping-list/${id}/`, { method: 'PATCH', body }),
  deleteShopping: (id) => request(`/shopping-list/${id}/`, { method: 'DELETE' }),
  moveChecked: () => request('/shopping-list/move-checked/', { method: 'POST' }),

  meals: () => request('/meals/'),
}

export const CATEGORIES = [
  ['produce', 'Produce'],
  ['dairy', 'Dairy'],
  ['meat', 'Meat & Seafood'],
  ['bakery', 'Bakery'],
  ['pantry', 'Dry Goods'],
  ['frozen', 'Frozen'],
  ['beverage', 'Beverages'],
  ['other', 'Other'],
]
export const LOCATIONS = [
  ['fridge', 'Fridge'],
  ['freezer', 'Freezer'],
  ['shelf', 'Pantry shelf'],
]
