import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function RegisterPage() {
  const navigate = useNavigate()
  const { register } = useAuth()
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    setLoading(true)

    try {
      await register(form)
      setSuccess('Cadastro realizado com sucesso. Agora faça login para continuar.')
      setTimeout(() => navigate('/login'), 1200)
    } catch (err) {
      const detail = err.response?.data?.detail

      if (Array.isArray(detail)) {
        setError(detail.map((item) => item.msg).join(', '))
      } else if (typeof detail === 'string') {
        setError(detail)
      } else {
        setError('Não foi possível concluir o cadastro.')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#f3f4f6] px-4 py-10">
      <div className="mx-auto grid max-w-6xl gap-8 lg:grid-cols-[1.1fr_0.9fr]">
        <section className="rounded-[2rem] border border-slate-200 bg-white p-8 shadow-sm md:p-12">
          <span className="inline-flex rounded-full border border-red-200 bg-red-50 px-4 py-2 text-sm font-semibold text-red-700">
            Vestibular Fatec • IA
          </span>

          <h1 className="mt-6 max-w-2xl text-4xl font-bold tracking-tight text-slate-900 md:text-6xl">
            Crie sua conta e comece a gerar questões inteligentes.
          </h1>

          <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600">
            Cadastre-se para acessar a plataforma, gerar questões por disciplina, responder alternativas e acompanhar seu desempenho.
          </p>

          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {['IA generativa', 'Feedback automático', 'Histórico de desempenho'].map((item) => (
              <div
                key={item}
                className="rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm font-medium text-slate-700"
              >
                {item}
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-[2rem] border border-slate-200 bg-white p-8 shadow-sm md:p-10">
          <h1 className="text-3xl font-semibold text-slate-900">Criar conta</h1>
          <p className="mt-2 text-slate-600">
            Cadastre um estudante para começar a gerar questões com IA.
          </p>

          <form onSubmit={handleSubmit} className="mt-8 space-y-4">
            {[
              ['name', 'Nome completo', 'text'],
              ['email', 'E-mail', 'email'],
              ['password', 'Senha', 'password']
            ].map(([key, label, type]) => (
              <div key={key}>
                <label className="mb-2 block text-sm font-medium text-slate-700">{label}</label>
                <input
                  type={type}
                  value={form[key]}
                  onChange={(e) => setForm((prev) => ({ ...prev, [key]: e.target.value }))}
                  className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none transition focus:border-red-500 focus:ring-2 focus:ring-red-100"
                  required
                />
              </div>
            ))}

            {error ? (
              <p className="rounded-2xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                {error}
              </p>
            ) : null}

            {success ? (
              <p className="rounded-2xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
                {success}
              </p>
            ) : null}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-2xl bg-red-600 px-4 py-3 font-semibold text-white transition hover:bg-red-700 disabled:opacity-60"
            >
              {loading ? 'Criando conta...' : 'Criar conta'}
            </button>
          </form>

          <p className="mt-6 text-sm text-slate-600">
            Já tem cadastro?{' '}
            <Link to="/login" className="font-semibold text-red-600 hover:text-red-700">
              Entrar
            </Link>
          </p>
        </section>
      </div>
    </div>
  )
}