import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { api } from '@/lib/api'

export interface User { id: number; nom: string; email: string; entreprise?: string | null }
interface Ctx {
  user: User | null
  chargement: boolean
  login: (email: string, mdp: string) => Promise<void>
  register: (champs: { nom: string; email: string; entreprise: string | null; mot_de_passe: string }) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<Ctx | null>(null)
// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => useContext(AuthContext) as Ctx

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [chargement, setChargement] = useState(!!localStorage.getItem('token'))

  useEffect(() => {
    if (!localStorage.getItem('token')) return
    api.get('/auth/me').then((r) => setUser(r.data)).catch(() => localStorage.removeItem('token')).finally(() => setChargement(false))
  }, [])

  const login = useCallback(async (email: string, motDePasse: string) => {
    const form = new URLSearchParams({ username: email, password: motDePasse })
    const { data } = await api.post('/auth/login', form)
    localStorage.setItem('token', data.access_token)
    const me = await api.get('/auth/me')
    setUser(me.data)
  }, [])

  const register = useCallback(async (champs: Parameters<Ctx['register']>[0]) => {
    await api.post('/auth/register', champs)
    await login(champs.email, champs.mot_de_passe)
  }, [login])

  const logout = useCallback(() => { localStorage.removeItem('token'); setUser(null) }, [])

  return <AuthContext.Provider value={{ user, chargement, login, register, logout }}>{children}</AuthContext.Provider>
}
