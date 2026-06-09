import api from './api'

export const profileService = {
  async changePassword(payload) {
    const { data } = await api.post('/users/me/change-password', payload)
    return data
  },

  async deleteAccount() {
    const { data } = await api.delete('/users/me')
    return data
  }
}