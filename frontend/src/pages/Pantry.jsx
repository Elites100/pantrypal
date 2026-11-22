import { useCallback, useEffect, useState } from 'react'
import { api, CATEGORIES, LOCATIONS } from '../api'
import ExpiryBadge from '../components/ExpiryBadge'
import ItemForm from '../components/ItemForm'

export default function Pantry() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [editing, setEditing] = useState(null) // null | 'new' | item
  const [filters, setFilters] = useState({ search: '', category: '', location: '', expiring_within: '' })

  const load = useCallback(async () => {
    try {
      const data = await api.listPantry(filters)
      setItems(data.results)
      setError('')
    } catch (err) {
      setError(err.readable || 'Could not load pantry')
    } finally {
      setLoading(false)
    }
  }, [filters])

  // Debounce so typing in the search box doesn't fire a request per keystroke.
  useEffect(() => {
    const t = setTimeout(load, 250)
    return () => clearTimeout(t)
  }, [load])

  const setFilter = (k) => (e) => setFilters({ ...filters, [k]: e.target.value })

  const save = async (body) => {
    if (editing === 'new') await api.createPantry(body)
    else await api.updatePantry(editing.id, body)
    setEditing(null)
    load()
  }

  const remove = async (item) => {
    if (!confirm(`Remove ${item.name} from your pantry?`)) return
    try {
      await api.deletePantry(item.id)
      load()
    } catch (err) {
      setError(err.readable || 'Could not delete')
    }
  }

  return (
    <>
      <div className="row-between">
        <h1>Pantry</h1>
        {!editing && <button className="btn primary" onClick={() => setEditing('new')}>+ Add item</button>}
      </div>

      {editing && (
        <ItemForm
          initial={editing === 'new' ? null : editing}
          onSave={save}
          onCancel={() => setEditing(null)}
        />
      )}

      <div className="filters">
        <input type="search" placeholder="Search items…" aria-label="Search" value={filters.search} onChange={setFilter('search')} />
        <select aria-label="Category" value={filters.category} onChange={setFilter('category')}>
          <option value="">All categories</option>
          {CATEGORIES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
        <select aria-label="Location" value={filters.location} onChange={setFilter('location')}>
          <option value="">Anywhere</option>
          {LOCATIONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
        <select aria-label="Expiry" value={filters.expiring_within} onChange={setFilter('expiring_within')}>
          <option value="">Any expiry</option>
          <option value="3">Within 3 days</option>
          <option value="7">Within 7 days</option>
          <option value="30">Within 30 days</option>
        </select>
      </div>

      {error && <div className="alert error">{error}</div>}
      {loading ? (
        <p className="muted">Loading…</p>
      ) : items.length === 0 ? (
        <div className="card empty">No items match. Add something to get started.</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Item</th><th>Qty</th><th>Category</th><th>Stored</th><th>Expires</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              {items.map((it) => (
                <tr key={it.id}>
                  <td data-label="Item"><strong>{it.name}</strong>{it.notes && <div className="muted small">{it.notes}</div>}</td>
                  <td data-label="Qty">{Number(it.quantity)} {it.unit}</td>
                  <td data-label="Category">{it.category}</td>
                  <td data-label="Stored">{it.location}</td>
                  <td data-label="Expires">{it.expiration_date || '—'}</td>
                  <td data-label="Status"><ExpiryBadge item={it} /></td>
                  <td className="row-actions">
                    <button className="btn small" onClick={() => setEditing(it)}>Edit</button>
                    <button className="btn small danger" onClick={() => remove(it)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}
