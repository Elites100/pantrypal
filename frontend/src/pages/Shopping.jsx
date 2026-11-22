import { useEffect, useState } from 'react'
import { api, CATEGORIES } from '../api'

export default function Shopping() {
  const [items, setItems] = useState([])
  const [name, setName] = useState('')
  const [category, setCategory] = useState('other')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const load = async () => {
    try {
      setItems((await api.listShopping()).results)
    } catch (err) {
      setError(err.readable || 'Could not load list')
    }
  }
  useEffect(() => { load() }, [])

  const add = async (e) => {
    e.preventDefault()
    if (!name.trim()) return
    try {
      await api.createShopping({ name: name.trim(), category })
      setName('')
      load()
    } catch (err) {
      setError(err.readable)
    }
  }

  const toggle = async (it) => {
    // Optimistic update so the checkbox feels instant.
    setItems(items.map((x) => (x.id === it.id ? { ...x, checked: !x.checked } : x)))
    try {
      await api.updateShopping(it.id, { checked: !it.checked })
    } catch {
      load()
    }
  }

  const remove = async (it) => { await api.deleteShopping(it.id); load() }

  const moveChecked = async () => {
    const { moved } = await api.moveChecked()
    setNotice(`Moved ${moved} item${moved === 1 ? '' : 's'} to your pantry. Add expiration dates there.`)
    load()
  }

  const checkedCount = items.filter((i) => i.checked).length

  return (
    <>
      <h1>Shopping list</h1>
      {error && <div className="alert error">{error}</div>}
      {notice && <div className="alert ok">{notice}</div>}

      <form className="inline-form" onSubmit={add}>
        <input required placeholder="Add an item…" aria-label="Item name" value={name} onChange={(e) => setName(e.target.value)} />
        <select aria-label="Category" value={category} onChange={(e) => setCategory(e.target.value)}>
          {CATEGORIES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
        <button className="btn primary">Add</button>
      </form>

      {items.length === 0 ? (
        <div className="card empty">Your list is empty.</div>
      ) : (
        <ul className="card shop-list">
          {items.map((it) => (
            <li key={it.id} className={it.checked ? 'done' : ''}>
              <label>
                <input type="checkbox" checked={it.checked} onChange={() => toggle(it)} />
                <span>{it.name}</span>
              </label>
              <button className="btn small danger" onClick={() => remove(it)} aria-label={`Remove ${it.name}`}>✕</button>
            </li>
          ))}
        </ul>
      )}

      <button className="btn primary" disabled={checkedCount === 0} onClick={moveChecked}>
        Bought it: move {checkedCount || ''} checked to pantry
      </button>
    </>
  )
}
