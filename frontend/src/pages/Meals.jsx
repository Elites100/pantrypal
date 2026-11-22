import { useEffect, useState } from 'react'
import { api } from '../api'

export default function Meals() {
  const [meals, setMeals] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.meals().then(setMeals).catch((e) => setError(e.readable || 'Could not load suggestions'))
  }, [])

  const addMissing = async (ingredient) => {
    await api.createShopping({ name: ingredient })
    alert(`Added “${ingredient}” to your shopping list`)
  }

  return (
    <>
      <h1>Meal ideas</h1>
      <p className="muted">Ranked by how much of the recipe you already have, with a boost for ingredients that are about to expire.</p>
      {error && <div className="alert error">{error}</div>}
      {meals === null && !error && <p className="muted">Looking through your pantry…</p>}
      {meals && meals.length === 0 && (
        <div className="card empty">No matches yet. Add more items (that haven't expired) to your pantry.</div>
      )}
      <div className="cards">
        {meals?.map((m) => (
          <div key={m.title} className="card meal">
            {m.image && <img src={m.image} alt="" loading="lazy" />}
            <h3>{m.title}</h3>
            {m.summary && <p className="muted">{m.summary}</p>}
            {m.uses_expiring.length > 0 && (
              <div className="badge expiring_soon">Uses expiring: {m.uses_expiring.join(', ')}</div>
            )}
            <p><strong>You have:</strong> {m.have.join(', ') || '—'}</p>
            {m.missing.length > 0 && (
              <p>
                <strong>Missing:</strong>{' '}
                {m.missing.map((ing) => (
                  <button key={ing} className="chip" onClick={() => addMissing(ing)} title="Add to shopping list">
                    + {ing}
                  </button>
                ))}
              </p>
            )}
          </div>
        ))}
      </div>
    </>
  )
}
