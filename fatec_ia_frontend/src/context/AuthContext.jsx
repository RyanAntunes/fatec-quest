import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { authService } from '../services/authService'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('fatec_ia_token')
    if (!token) {
      setLoading(false)
      return
    }

    authService
      .me()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('fatec_ia_token')
        setUser(null)
      })
      .finally(() => setLoading(false))
  }, [])

  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated: Boolean(user),
      async login(payload) {
        const data = await authService.login(payload)
        localStorage.setItem('fatec_ia_token', data.access_token)
        const profile = await authService.me()
        setUser(profile)
        return profile
      },
      async register(payload) {
        return authService.register(payload)
      },
      logout() {
        localStorage.removeItem('fatec_ia_token')
        setUser(null)
      }
    }),
    [user, loading]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
