import { useEffect, useState } from 'react'
import { Navigate, NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import { api } from './api'
import AuthPage from './pages/AuthPage'
import Dashboard from './pages/Dashboard'
import Meals from './pages/Meals'
import Pantry from './pages/Pantry'
import Shopping from './pages/Shopping'

function Protected({ authed, children }) {
  return authed ? children : <Navigate to="/login" replace />
}

export default function App() {
  const [authed, setAuthed] = useState(api.isLoggedIn())
  const navigate = useNavigate()

  // api.js fires this event when a refresh fails, so an expired session lands on the login page.
  useEffect(() => {
    const onLogout = () => { setAuthed(false); navigate('/login') }
    window.addEventListener('pp-logout', onLogout)
    return () => window.removeEventListener('pp-logout', onLogout)
  }, [navigate])

  const logout = () => { api.logout(); setAuthed(false); navigate('/login') }

  return (
    <>
      {authed && (
        <header className="topbar">
          <div className="brand">🥕 PantryPal</div>
          <nav>
            <NavLink to="/" end>Dashboard</NavLink>
            <NavLink to="/pantry">Pantry</NavLink>
            <NavLink to="/shopping">Shopping list</NavLink>
            <NavLink to="/meals">Meal ideas</NavLink>
          </nav>
          <button className="btn ghost" onClick={logout}>Log out</button>
        </header>
      )}
      <main className="container">
        <Routes>
          <Route path="/login" element={authed ? <Navigate to="/" replace /> : <AuthPage onAuthed={() => setAuthed(true)} />} />
          <Route path="/" element={<Protected authed={authed}><Dashboard /></Protected>} />
          <Route path="/pantry" element={<Protected authed={authed}><Pantry /></Protected>} />
          <Route path="/shopping" element={<Protected authed={authed}><Shopping /></Protected>} />
          <Route path="/meals" element={<Protected authed={authed}><Meals /></Protected>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  )
}
