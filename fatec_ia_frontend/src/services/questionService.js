import api from './api'

export const questionService = {
  async generate(payload) {
    const normalizedPayload = {
      subject_id: Number(payload.subject_id),
      theme_id: Number(payload.theme_id),
      difficulty:
        payload.difficulty === 'Fácil'
          ? 'easy'
          : payload.difficulty === 'Médio'
          ? 'medium'
          : 'hard'
    }

    const { data } = await api.post('/questions/generate', normalizedPayload)
    return data
  },

  async submitAttempt(payload) {
    const normalizedPayload = {
      question_id: Number(payload.question_id),
      selected_answer: payload.selected_answer,
      response_time_seconds: payload.response_time_seconds ?? 0
    }

    const { data } = await api.post('/questions/attempts', normalizedPayload)
    return data
  }
}