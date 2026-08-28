import { createContext, useContext, useState, useEffect } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('argus_token')
    if (token) {
      api.getMe().then(res => {
        if (res.success) setUser(res.data)
        else api.clearTokens()
        setLoading(false)
      })
    } else {
      setLoading(false)
    }
  }, [])

  const login = async (email, password) => {
    const res = await api.login(email, password)
    if (res.success) {
      api.setTokens(res.data.access_token, res.data.refresh_token)
      setUser(res.data.user)
      return { success: true }
    }
    return { success: false, error: res.error }
  }

  const register = async (data) => {
    const res = await api.register(data)
    if (res.success) {
      api.setTokens(res.data.access_token, res.data.refresh_token)
      setUser(res.data.user)
      return { success: true }
    }
    return { success: false, error: res.error }
  }

  const logout = async () => {
    await api.logout()
    api.clearTokens()
    setUser(null)
  }

  const hasRole = (...roles) => user?.role?.name && roles.includes(user.role.name)

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, hasRole, setUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
