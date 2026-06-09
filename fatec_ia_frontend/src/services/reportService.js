import api from './api'

export const reportService = {
  async myReport() {
    const { data } = await api.get('/reports/me')
    return data
  }
}
