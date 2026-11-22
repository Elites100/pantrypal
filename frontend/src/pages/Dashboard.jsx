import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import ExpiryBadge from '../components/ExpiryBadge'

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [expiring, setExpiring] = useState([])
  const [days, setDays] = useState(7)
  const [error, setError] = useState('')

  useEffect(() => {
    let live = true
    Promise.all([api.summary(), api.expiring(days)])
      .then(([s, e]) => { if (live) { setSummary(s); setExpiring(e) } })
      .catch((err) => live && setError(err.readable || 'Could not load dashboard'))
    return () => { live = false }
  }, [days])

  const tiles = summary && [
    ['Items in pantry', summary.total, 'neutral'],
    ['Expired', summary.expired, 'expired'],
    ['Expiring in 3 days', summary.expiring_soon, 'expiring_soon'],
    ['Fresh', summary.fresh, 'fresh'],
  ]

  return (
    <>
      <h1>Dashboard</h1>
      {error && <div className="alert error">{error}</div>}
      {tiles && (
        <div className="tiles">
          {tiles.map(([label, n, kind]) => (
            <div key={label} className={`tile ${kind}`}>
              <div className="tile-n">{n}</div>
              <div className="tile-l">{label}</div>
            </div>
          ))}
        </div>
      )}

      <div className="row-between">
        <h2>Use these up first</h2>
        <label className="inline">
          Show items expiring within
          <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
            {[3, 7, 14, 30].map((d) => <option key={d} value={d}>{d} days</option>)}
          </select>
        </label>
      </div>

      {expiring.length === 0 ? (
        <div className="card empty">Nothing is about to expire. 🎉 <Link to="/pantry">Go to your pantry</Link></div>
      ) : (
        <div className="cards">
          {expiring.map((it) => (
            <div key={it.id} className={`card item-card ${it.status}`}>
              <div className="item-title">{it.name}</div>
              <div className="muted">
                {Number(it.quantity)} {it.unit} · {it.location}
              </div>
              <ExpiryBadge item={it} />
            </div>
          ))}
        </div>
      )}
      {expiring.length > 0 && (
        <p><Link className="btn primary" to="/meals">See meals that use them →</Link></p>
      )}
    </>
  )
}
