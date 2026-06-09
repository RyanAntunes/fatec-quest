import api from './api'

export const adminService = {
  async getUsers() {
    const { data } = await api.get('/admin/users')
    return data
  },

  async updateUserRole(userId, role) {
    const { data } = await api.patch(`/admin/users/${userId}/role`, {
      role
    })
    return data
  },

  async updateUserStatus(userId, isActive) {
    const { data } = await api.patch(`/admin/users/${userId}/status`, {
      is_active: isActive
    })
    return data
  }
}