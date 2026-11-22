import { useState } from 'react'
import { CATEGORIES, LOCATIONS } from '../api'

const today = () => new Date().toISOString().slice(0, 10)

// Used for both adding and editing pantry items. `initial` present => edit mode.
export default function ItemForm({ initial, onSave, onCancel }) {
  const [form, setForm] = useState({
    name: initial?.name ?? '',
    quantity: initial?.quantity ?? 1,
    unit: initial?.unit ?? '',
    category: initial?.category ?? 'other',
    location: initial?.location ?? 'shelf',
    purchase_date: initial?.purchase_date ?? today(),
    expiration_date: initial?.expiration_date ?? '',
    notes: initial?.notes ?? '',
  })
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const submit = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await onSave({ ...form, expiration_date: form.expiration_date || null })
    } catch (err) {
      setError(err.readable || 'Could not save item')
      setSaving(false)
    }
  }

  return (
    <form className="card form-grid" onSubmit={submit}>
      <h3>{initial ? 'Edit item' : 'Add item'}</h3>
      {error && <div className="alert error">{error}</div>}
      <label>Name<input required value={form.name} onChange={set('name')} placeholder="e.g. Greek yogurt" /></label>
      <label>Quantity<input type="number" min="0" step="0.01" value={form.quantity} onChange={set('quantity')} /></label>
      <label>Unit<input value={form.unit} onChange={set('unit')} placeholder="lb, box, bag…" /></label>
      <label>Category
        <select value={form.category} onChange={set('category')}>
          {CATEGORIES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
      </label>
      <label>Stored in
        <select value={form.location} onChange={set('location')}>
          {LOCATIONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
      </label>
      <label>Purchased<input type="date" value={form.purchase_date} onChange={set('purchase_date')} /></label>
      <label>Expires<input type="date" value={form.expiration_date} onChange={set('expiration_date')} /></label>
      <label className="span2">Notes<input value={form.notes} onChange={set('notes')} /></label>
      <div className="actions span2">
        <button className="btn primary" disabled={saving}>{saving ? 'Saving…' : 'Save'}</button>
        <button type="button" className="btn ghost" onClick={onCancel}>Cancel</button>
      </div>
    </form>
  )
}
