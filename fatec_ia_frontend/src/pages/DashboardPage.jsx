import { useEffect, useState } from 'react'
import { Activity, Brain, ChartSpline, GraduationCap } from 'lucide-react'
import StatCard from '../components/StatCard'
import { reportService } from '../services/reportService'
import { useAuth } from '../context/AuthContext'

export default function DashboardPage() {
  const { user } = useAuth()
  const [report, setReport] = useState(null)

  useEffect(() => {
    reportService.myReport().then(setReport).catch(() => setReport(null))
  }, [])

  const metrics = [
    {
      title: 'Questões respondidas',
      value: report?.total_attempts ?? 0,
      description: 'Total acumulado de tentativas do aluno',
      icon: Activity
    },
    {
      title: 'Taxa de acerto',
      value: `${report?.accuracy ?? 0}%`,
      description: 'Percentual geral de acerto nas questões',
      icon: ChartSpline
    },
    {
      title: 'Disciplinas ativas',
      value: report?.subjects_studied ?? 0,
      description: 'Quantidade de disciplinas já estudadas',
      icon: GraduationCap
    },
    {
      title: 'Sugestões geradas',
      value: report?.study_recommendations ?? 0,
      description: 'Feedbacks inteligentes já apresentados',
      icon: Brain
    }
  ]

  return (
    <div>
      <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-red-600">
            Painel do estudante
          </p>

          <h1 className="mt-2 text-4xl font-semibold tracking-tight text-slate-900">
            Olá, {user?.name?.split(' ')[0] || 'Ryan'}
          </h1>

          <p className="mt-3 max-w-3xl leading-7 text-slate-600">
            Acompanhe sua evolução, gere novas questões e use os feedbacks automáticos para estudar de forma mais estratégica.
          </p>
        </div>
      </div>

      <div className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {metrics.map((item) => (
          <StatCard key={item.title} {...item} />
        ))}
      </div>

      <div className="mt-8 grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-2xl font-semibold text-slate-900">Resumo inteligente</h2>

          <p className="mt-3 leading-7 text-slate-600">
            {report?.summary ||
              'Assim que o aluno começar a responder questões, este card pode mostrar tendências de desempenho, dificuldades recorrentes e recomendações por disciplina.'}
          </p>

          <div className="mt-6 grid gap-4 md:grid-cols-3">
            {[
              ['Diagnóstico', report?.weakest_subject || 'Sem dados'],
              ['Melhor disciplina', report?.strongest_subject || 'Sem dados'],
              ['Última atividade', report?.last_activity || 'Sem histórico']
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-sm font-medium text-slate-600">{label}</p>
                <p className="mt-2 font-semibold text-slate-900">{value}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-2xl font-semibold text-slate-900">Fluxo ideal do projeto</h2>

          <div className="mt-5 space-y-4">
            {[
              '1. Usuário autentica na plataforma',
              '2. Seleciona disciplina, tema e dificuldade',
              '3. Backend consulta IA e gera questão estruturada',
              '4. Estudante responde e recebe feedback imediato',
              '5. Histórico alimenta relatórios personalizados'
            ].map((item) => (
              <div
                key={item}
                className="rounded-2xl border border-slate-200 bg-slate-50 p-4 font-medium text-slate-700"
              >
                {item}
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}