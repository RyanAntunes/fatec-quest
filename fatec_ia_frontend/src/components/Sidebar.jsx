import {
  BarChart3,
  BrainCircuit,
  LayoutDashboard,
  LogOut,
  Shield,
  UserRound
} from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const items = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/generate', label: 'Gerar questões', icon: BrainCircuit },
  { to: '/reports', label: 'Relatórios', icon: BarChart3 },
  { to: '/profile', label: 'Perfil', icon: UserRound },
  { to: '/admin', label: 'Admin', icon: Shield, adminOnly: true }
]

export default function Sidebar() {
  const { logout, user } = useAuth()

  const visibleItems = items.filter((item) => {
    if (item.adminOnly) {
      return user?.role === 'admin'
    }

    return true
  })

  return (
    <aside className="flex h-full min-h-screen w-full max-w-xs flex-col border-r border-slate-200 bg-white p-5 shadow-sm">
      <div>
        <div className="inline-flex w-full items-center gap-3 rounded-2xl border border-red-100 bg-red-50 px-4 py-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-red-600 text-sm font-bold text-white">
            IA
          </div>

          <div>
            <p className="text-xs font-medium uppercase tracking-[0.18em] text-slate-500">
              FATEC Quest
            </p>
            <h1 className="text-lg font-semibold text-slate-900">
              Painel inteligente
            </h1>
          </div>
        </div>

        <nav className="mt-8 space-y-2">
          {visibleItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/dashboard'}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-red-600 text-white shadow-sm'
                    : 'text-slate-600 hover:bg-red-50 hover:text-red-700'
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="mt-auto rounded-2xl border border-slate-200 bg-slate-50 p-4">
        <p className="text-sm text-slate-500">Conectado como</p>

        <p className="mt-1 font-semibold text-slate-900">
          {user?.name || 'Usuário'}
        </p>

        <p className="text-sm text-slate-500">
          {user?.email || 'sem e-mail'}
        </p>

        <NavLink
          to="/profile"
          className={({ isActive }) =>
            `mt-4 flex w-full items-center justify-center gap-2 rounded-2xl border px-4 py-3 text-sm font-semibold transition ${
              isActive
                ? 'border-red-600 bg-red-600 text-white'
                : 'border-slate-200 bg-white text-slate-700 hover:bg-red-50 hover:text-red-700'
            }`
          }
        >
          <UserRound size={16} />
          Meu perfil
        </NavLink>

        <button
          onClick={logout}
          className="mt-3 flex w-full items-center justify-center gap-2 rounded-2xl border border-red-200 bg-white px-4 py-3 text-sm font-semibold text-red-700 transition hover:bg-red-50"
        >
          <LogOut size={16} />
          Sair
        </button>
      </div>
    </aside>
  )
}
