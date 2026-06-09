import api from './api'

export const authService = {
  async login(payload) {
    const formData = new URLSearchParams()
    formData.append('username', payload.email)
    formData.append('password', payload.password)

    const { data } = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    })

    return data
  },

  async register(payload) {
    const { data } = await api.post('/auth/register', payload)
    return data
  },

  async me() {
    const { data } = await api.get('/users/me')
    return data
  },

  async forgotPassword(payload) {
  const { data } = await api.post('/auth/forgot-password', payload)
  return data
},

  async resetPassword(payload) {
    const { data } = await api.post('/auth/reset-password', payload)
    return data
  }
}