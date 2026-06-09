import { useEffect, useState } from 'react'
import { adminService } from '../services/adminService'
import { useAuth } from '../context/AuthContext'

export default function AdminPage() {
  const { user } = useAuth()
  const [users, setUsers] = useState([])
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(true)

  const loadUsers = async () => {
    setLoading(true)
    setError('')

    try {
      const data = await adminService.getUsers()
      setUsers(data)
    } catch (err) {
      const detail = err.response?.data?.detail

      if (typeof detail === 'string') {
        setError(detail)
      } else {
        setError('Não foi possível carregar os usuários. Verifique se seu usuário possui perfil administrador.')
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadUsers()
  }, [])

  const handleRoleChange = async (userId, role) => {
    setError('')
    setSuccess('')

    try {
      await adminService.updateUserRole(userId, role)
      setSuccess('Perfil do usuário atualizado com sucesso.')
      await loadUsers()
    } catch {
      setError('Não foi possível alterar o perfil do usuário.')
    }
  }

  const handleStatusToggle = async (item) => {
    setError('')
    setSuccess('')

    const currentStatus = item.is_active !== false

    try {
      await adminService.updateUserStatus(item.id, !currentStatus)
      setSuccess('Status do usuário atualizado com sucesso.')
      await loadUsers()
    } catch {
      setError('Não foi possível alterar o status do usuário.')
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-flex rounded-full border border-red-200 bg-red-50 px-4 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-red-700">
          Administração
        </span>

        <h1 className="mt-5 text-3xl font-semibold tracking-tight text-slate-900">
          Área administrativa
        </h1>

        <p className="mt-2 max-w-3xl leading-7 text-slate-600">
          Gerencie usuários cadastrados, perfis de acesso e status das contas do sistema.
        </p>
      </section>

      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-semibold text-slate-900">Usuários cadastrados</h2>
            <p className="mt-2 text-slate-600">Usuário atual: {user?.email}</p>
          </div>

          <button
            onClick={loadUsers}
            className="rounded-2xl border border-red-200 bg-white px-4 py-3 text-sm font-semibold text-red-700 transition hover:bg-red-50"
          >
            Atualizar lista
          </button>
        </div>

        {error ? (
          <p className="mt-6 rounded-2xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-700">
            {error}
          </p>
        ) : null}

        {success ? (
          <p className="mt-6 rounded-2xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
            {success}
          </p>
        ) : null}

        <div className="mt-6 overflow-hidden rounded-3xl border border-slate-200">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="px-4 py-3 font-semibold">Nome</th>
                <th className="px-4 py-3 font-semibold">E-mail</th>
                <th className="px-4 py-3 font-semibold">Perfil</th>
                <th className="px-4 py-3 font-semibold">Status</th>
                <th className="px-4 py-3 font-semibold">Ações</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-200 bg-white text-slate-700">
              {loading ? (
                <tr>
                  <td colSpan="5" className="px-4 py-6 text-slate-500">
                    Carregando usuários...
                  </td>
                </tr>
              ) : users.length ? (
                users.map((item) => {
                  const isActive = item.is_active !== false

                  return (
                    <tr key={item.id || item.email} className="transition hover:bg-red-50/50">
                      <td className="px-4 py-4 font-medium text-slate-900">
                        {item.name}
                      </td>

                      <td className="px-4 py-4">
                        {item.email}
                      </td>

                      <td className="px-4 py-4">
                        <select
                          value={item.role || 'user'}
                          onChange={(e) => handleRoleChange(item.id, e.target.value)}
                          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:border-red-500 focus:ring-2 focus:ring-red-100"
                        >
                          <option value="user">user</option>
                          <option value="admin">admin</option>
                        </select>
                      </td>

                      <td className="px-4 py-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold ${
                            isActive
                              ? 'bg-emerald-50 text-emerald-700'
                              : 'bg-red-50 text-red-700'
                          }`}
                        >
                          {isActive ? 'ativo' : 'bloqueado'}
                        </span>
                      </td>

                      <td className="px-4 py-4">
                        <button
                          onClick={() => handleStatusToggle(item)}
                          className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
                        >
                          {isActive ? 'Bloquear' : 'Ativar'}
                        </button>
                      </td>
                    </tr>
                  )
                })
              ) : (
                <tr>
                  <td colSpan="5" className="px-4 py-6 text-slate-500">
                    Nenhum usuário encontrado.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}