import api from './api'

export const catalogService = {
  async getSubjects() {
    const { data } = await api.get('/catalog/subjects')
    return data
  },
  async getThemes(subjectId) {
    const { data } = await api.get('/catalog/themes', {
      params: subjectId ? { subject_id: subjectId } : undefined
    })
    return data
  }
}
