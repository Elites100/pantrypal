import { useState } from 'react'
import { api } from '../api'

export default function AuthPage({ onAuthed }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ username: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      if (mode === 'login') await api.login(form.username, form.password)
      else await api.register(form.username, form.email, form.password)
      onAuthed()
    } catch (err) {
      setError(err.status === 401 ? 'Wrong username or password.' : err.readable || 'Something went wrong.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-wrap">
      <form className="card auth-card" onSubmit={submit}>
        <div className="brand big">🥕 PantryPal</div>
        <p className="muted">Know what you have. Use it before you lose it.</p>
        {error && <div className="alert error">{error}</div>}
        <label>Username<input required autoComplete="username" value={form.username} onChange={set('username')} /></label>
        {mode === 'register' && (
          <label>Email (for expiry alerts)<input type="email" value={form.email} onChange={set('email')} /></label>
        )}
        <label>Password
          <input
            required type="password" minLength={mode === 'register' ? 8 : undefined}
            autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
            value={form.password} onChange={set('password')}
          />
        </label>
        <button className="btn primary" disabled={busy}>
          {busy ? 'Please wait…' : mode === 'login' ? 'Log in' : 'Create account'}
        </button>
        <button
          type="button" className="btn link"
          onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError('') }}
        >
          {mode === 'login' ? 'New here? Create an account' : 'Have an account? Log in'}
        </button>
      </form>
    </div>
  )
}
