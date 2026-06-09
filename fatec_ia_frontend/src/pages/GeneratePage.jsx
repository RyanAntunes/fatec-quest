import { useEffect, useMemo, useState } from 'react'
import QuestionCard from '../components/QuestionCard'
import { catalogService } from '../services/catalogService'
import { questionService } from '../services/questionService'

const difficultyOptions = ['Fácil', 'Médio', 'Difícil']

export default function GeneratePage() {
  const [subjects, setSubjects] = useState([])
  const [themes, setThemes] = useState([])
  const [loadingCatalog, setLoadingCatalog] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [question, setQuestion] = useState(null)
  const [result, setResult] = useState(null)
  const [questionStartedAt, setQuestionStartedAt] = useState(null)

  const [form, setForm] = useState({
    subject_id: '',
    theme_id: '',
    difficulty: 'Médio'
  })

  useEffect(() => {
    async function loadCatalog() {
      try {
        const [subjectsData, themesData] = await Promise.all([
          catalogService.getSubjects(),
          catalogService.getThemes()
        ])
        setSubjects(subjectsData)
        setThemes(themesData)
      } catch {
        setError('Não foi possível carregar disciplinas e temas.')
      } finally {
        setLoadingCatalog(false)
      }
    }

    loadCatalog()
  }, [])

  useEffect(() => {
    if (!form.subject_id) return
    catalogService
      .getThemes(form.subject_id)
      .then(setThemes)
      .catch(() => setThemes([]))
  }, [form.subject_id])

  const filteredThemes = useMemo(() => {
    if (!form.subject_id) return themes
    return themes.filter((theme) => String(theme.subject_id) === String(form.subject_id))
  }, [themes, form.subject_id])

  const handleGenerate = async (e) => {
    e.preventDefault()
    setError('')
    setResult(null)
    setGenerating(true)

    try {
      const generated = await questionService.generate(form)
      setQuestion(generated)
      setQuestionStartedAt(Date.now())
    } catch (err) {
      const detail = err.response?.data?.detail

      if (Array.isArray(detail)) {
        setError(detail.map((item) => item.msg).join(', '))
      } else if (typeof detail === 'string') {
        setError(detail)
      } else {
        setError('Falha ao gerar questão com IA.')
      }
    } finally {
      setGenerating(false)
    }
  }

  const handleSubmitAttempt = async (selectedOption) => {
    if (!question?.id) return

    setSubmitting(true)
    setError('')

    try {
      const attemptResult = await questionService.submitAttempt({
        question_id: question.id,
        selected_answer: selectedOption,
        response_time_seconds: questionStartedAt
          ? Math.max(1, Math.round((Date.now() - questionStartedAt) / 1000))
          : 0
      })
      setResult(attemptResult)
    } catch (err) {
      const detail = err.response?.data?.detail

      if (Array.isArray(detail)) {
        setError(detail.map((item) => item.msg).join(', '))
      } else if (typeof detail === 'string') {
        setError(detail)
      } else {
        setError('Não foi possível enviar a tentativa.')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[420px_1fr]">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-flex rounded-full border border-red-200 bg-red-50 px-4 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-red-700">
          Vestibular Fatec
        </span>

        <h1 className="mt-5 text-3xl font-semibold tracking-wide text-slate-900">
          Gerar questão com IA
        </h1>

        <p className="mt-2 leading-7 text-slate-500">
          Escolha os parâmetros do vestibular e gere uma questão inédita alinhada ao seu backend.
        </p>

        <form onSubmit={handleGenerate} className="mt-8 space-y-4">
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Disciplina</label>
            <select
              value={form.subject_id}
              onChange={(e) => setForm((prev) => ({ ...prev, subject_id: e.target.value, theme_id: '' }))}
              className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none transition focus:border-red-500 focus:ring-2 focus:ring-red-100"
              required
            >
              <option value="">Selecione</option>
              {subjects.map((subject) => (
                <option key={subject.id} value={subject.id}>
                  {subject.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Tema</label>
            <select
              value={form.theme_id}
              onChange={(e) => setForm((prev) => ({ ...prev, theme_id: e.target.value }))}
              className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none transition focus:border-red-500 focus:ring-2 focus:ring-red-100"
              required
            >
              <option value="">Selecione</option>
              {filteredThemes.map((theme) => (
                <option key={theme.id} value={theme.id}>
                  {theme.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Dificuldade</label>
            <div className="grid grid-cols-3 gap-2">
              {difficultyOptions.map((difficulty) => (
                <button
                  type="button"
                  key={difficulty}
                  onClick={() => setForm((prev) => ({ ...prev, difficulty }))}
                  className={`rounded-2xl border px-3 py-3 text-sm font-medium transition ${
                    form.difficulty === difficulty
                      ? 'border-red-600 bg-red-50 text-red-700'
                      : 'border-slate-300 bg-white text-slate-600 hover:border-red-300 hover:bg-red-50'
                  }`}
                >
                  {difficulty}
                </button>
              ))}
            </div>
          </div>

          {error ? (
            <p className="rounded-2xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {error}
            </p>
          ) : null}

          <button
            type="submit"
            disabled={generating || loadingCatalog}
            className="w-full rounded-2xl bg-red-600 px-4 py-3 font-semibold text-white transition hover:bg-red-700 disabled:opacity-60"
          >
            {generating ? 'Gerando questão...' : 'Gerar nova questão'}
          </button>
        </form>
      </section>

      <QuestionCard question={question} onSubmit={handleSubmitAttempt} result={result} sending={submitting} />
    </div>
  )
}