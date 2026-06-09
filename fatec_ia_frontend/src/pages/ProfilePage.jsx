import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { KeyRound, Mail, Shield, Trash2, User } from 'lucide-react'

import { useAuth } from '../context/AuthContext'
import { profileService } from '../services/profileService'

export default function ProfilePage() {
  const navigate = useNavigate()
  const { user, logout } = useAuth()

  const [form, setForm] = useState({
    current_password: '',
    new_password: '',
    confirm_password: ''
  })

  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loadingPassword, setLoadingPassword] = useState(false)
  const [loadingDelete, setLoadingDelete] = useState(false)

  const handleChangePassword = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess('')

    if (form.new_password !== form.confirm_password) {
      setError('A nova senha e a confirmação não conferem.')
      return
    }

    setLoadingPassword(true)

    try {
      const response = await profileService.changePassword({
        current_password: form.current_password,
        new_password: form.new_password
      })

      setSuccess(response.message || 'Senha alterada com sucesso.')
      setForm({
        current_password: '',
        new_password: '',
        confirm_password: ''
      })
    } catch (err) {
      const detail = err.response?.data?.detail

      if (Array.isArray(detail)) {
        setError(detail.map((item) => item.msg).join(', '))
      } else if (typeof detail === 'string') {
        setError(detail)
      } else {
        setError('Não foi possível alterar a senha.')
      }
    } finally {
      setLoadingPassword(false)
    }
  }

  const handleDeleteAccount = async () => {
    const confirmed = window.confirm(
      'Tem certeza que deseja excluir sua conta? Você não conseguirá mais acessar o sistema com este usuário.'
    )

    if (!confirmed) return

    setError('')
    setSuccess('')
    setLoadingDelete(true)

    try {
      await profileService.deleteAccount()
      logout()
      navigate('/login', { replace: true })
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string' ? detail : 'Não foi possível excluir a conta.')
    } finally {
      setLoadingDelete(false)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-flex rounded-full border border-red-200 bg-red-50 px-4 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-red-700">
          Perfil
        </span>

        <h1 className="mt-5 text-3xl font-semibold tracking-tight text-slate-900">
          Minha conta
        </h1>

        <p className="mt-2 max-w-3xl leading-7 text-slate-600">
          Visualize suas informações, altere sua senha ou gerencie sua conta.
        </p>
      </section>

      <section className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-2xl font-semibold text-slate-900">
            Informações do perfil
          </h2>

          <div className="mt-6 space-y-4">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="flex items-center gap-3">
                <User className="text-red-600" size={20} />
                <div>
                  <p className="text-sm font-medium text-slate-600">Nome completo</p>
                  <p className="mt-1 font-semibold text-slate-900">
                    {user?.name || 'Nome não informado'}
                  </p>
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="flex items-center gap-3">
                <Mail className="text-red-600" size={20} />
                <div>
                  <p className="text-sm font-medium text-slate-600">E-mail</p>
                  <p className="mt-1 font-semibold text-slate-900">
                    {user?.email || 'E-mail não informado'}
                  </p>
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="flex items-center gap-3">
                <Shield className="text-red-600" size={20} />
                <div>
                  <p className="text-sm font-medium text-slate-600">Perfil de acesso</p>
                  <p className="mt-1 font-semibold text-slate-900">
                    {user?.role || 'student'}
                  </p>
                </div>
              </div>
            </div>
          </div>

          <button
            onClick={handleDeleteAccount}
            disabled={loadingDelete}
            className="mt-6 flex w-full items-center justify-center gap-2 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 font-semibold text-red-700 transition hover:bg-red-100 disabled:opacity-60"
          >
            <Trash2 size={18} />
            {loadingDelete ? 'Excluindo conta...' : 'Excluir conta'}
          </button>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="rounded-2xl border border-red-200 bg-red-50 p-3 text-red-600">
              <KeyRound size={20} />
            </div>

            <div>
              <h2 className="text-2xl font-semibold text-slate-900">
                Alterar senha
              </h2>
              <p className="mt-1 text-slate-600">
                Como você já está logado, informe sua senha atual e defina uma nova.
              </p>
            </div>
          </div>

          <form onSubmit={handleChangePassword} className="mt-6 space-y-4">
            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Senha atual
              </label>
              <input
                type="password"
                value={form.current_password}
                onChange={(e) =>
                  setForm((prev) => ({ ...prev, current_password: e.target.value }))
                }
                className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none transition focus:border-red-500 focus:ring-2 focus:ring-red-100"
                required
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Nova senha
              </label>
              <input
                type="password"
                value={form.new_password}
                onChange={(e) =>
                  setForm((prev) => ({ ...prev, new_password: e.target.value }))
                }
                className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none transition focus:border-red-500 focus:ring-2 focus:ring-red-100"
                required
                minLength={8}
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Confirmar nova senha
              </label>
              <input
                type="password"
                value={form.confirm_password}
                onChange={(e) =>
                  setForm((prev) => ({ ...prev, confirm_password: e.target.value }))
                }
                className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none transition focus:border-red-500 focus:ring-2 focus:ring-red-100"
                required
                minLength={8}
              />
            </div>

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
              disabled={loadingPassword}
              className="w-full rounded-2xl bg-red-600 px-4 py-3 font-semibold text-white transition hover:bg-red-700 disabled:opacity-60"
            >
              {loadingPassword ? 'Alterando senha...' : 'Alterar senha'}
            </button>
          </form>
        </div>
      </section>
    </div>
  )
}