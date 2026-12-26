import type { ReactNode } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from '@/components/AppLayout'
import { useAuth } from '@/auth'
import CandidatureDetail from '@/pages/CandidatureDetail'
import OffreDetail from '@/pages/OffreDetail'
import OffreNouvelle from '@/pages/OffreNouvelle'
import Profil from '@/pages/Profil'
import Dashboard from '@/pages/Dashboard'
import Home from '@/pages/Home'
import Login from '@/pages/Login'
import Offres from '@/pages/Offres'
import Register from '@/pages/Register'

function Protegee({ children }: { children: ReactNode }) {
  const { user, chargement } = useAuth()
  if (chargement) return null
  return user ? children : <Navigate to="/login" replace />
}
function Publique({ children }: { children: ReactNode }) {
  const { user, chargement } = useAuth()
  if (chargement) return null
  return user ? <Navigate to="/tableau-de-bord" replace /> : children
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Publique><Login /></Publique>} />
      <Route path="/register" element={<Publique><Register /></Publique>} />
      <Route element={<Protegee><AppLayout /></Protegee>}>
        <Route path="/tableau-de-bord" element={<Dashboard />} />
        <Route path="/offres" element={<Offres />} />
        <Route path="/offres/nouvelle" element={<OffreNouvelle />} />
        <Route path="/offres/:id" element={<OffreDetail />} />
        <Route path="/candidatures/:id" element={<CandidatureDetail />} />
        <Route path="/profil" element={<Profil />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
