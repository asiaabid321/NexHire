import axios from 'axios'

export const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem('token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(
  (r) => r,
  (err) => {
    const surAuth = ['/login', '/register'].includes(window.location.pathname)
    if (err.response?.status === 401 && !surAuth) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  },
)

// message lisible à partir d'une erreur axios / FastAPI
export function messageErreur(e: any): string {
  const d = e?.response?.data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.map((x) => x.msg?.replace('Value error, ', '')).join(' · ')
  if (e?.code === 'ERR_NETWORK') return 'Serveur injoignable. Le backend est-il lancé ?'
  return e?.message || 'Une erreur est survenue'
}
