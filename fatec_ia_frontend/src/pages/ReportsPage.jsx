import { useEffect, useMemo, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from 'recharts'
import { reportService } from '../services/reportService'

export default function ReportsPage() {
  const [report, setReport] = useState(null)

  useEffect(() => {
    reportService.myReport().then(setReport).catch(() => setReport(null))
  }, [])

  const chartData = useMemo(() => {
    const data = report?.by_subject || []

    return data.map((item) => ({
      subject: item.subject,
      accuracy: item.accuracy ?? item.accuracy_percentage ?? 0,
      attempts: item.attempts ?? 0,
      correct: item.correct ?? 0
    }))
  }, [report])

  const hasData = chartData.length > 0

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-flex rounded-full border border-red-200 bg-red-50 px-4 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-red-700">
          Desempenho
        </span>

        <h1 className="mt-5 text-3xl font-semibold tracking-tight text-slate-900">
          Relatórios de desempenho
        </h1>

        <p className="mt-2 max-w-3xl leading-7 text-slate-600">
          Visualize sua taxa de acerto, evolução por disciplina, volume de questões respondidas e tempo médio por questão.
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-4">
        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Questões respondidas</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {report?.total_attempts ?? 0}
          </p>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Acertos</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {report?.total_correct ?? 0}
          </p>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Taxa geral de acerto</p>
          <p className="mt-2 text-3xl font-semibold text-red-600">
            {report?.accuracy ?? report?.accuracy_percentage ?? 0}%
          </p>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Tempo médio por questão</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {report?.avg_time ?? '0 s'}
          </p>
        </div>
      </section>

      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="text-2xl font-semibold text-slate-900">
              Taxa de acerto por disciplina
            </h2>
            <p className="mt-2 text-slate-600">
              Cada barra representa o percentual de acertos dentro de uma disciplina.
            </p>
          </div>
        </div>

        <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-4">
          {hasData ? (
            <div className="h-[360px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartData}
                  margin={{ top: 30, right: 30, left: 0, bottom: 10 }}
                  barCategoryGap="35%"
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis dataKey="subject" stroke="#475569" />
                  <YAxis
                    stroke="#475569"
                    domain={[0, 100]}
                    tickFormatter={(value) => `${value}%`}
                  />
                  <Tooltip
                    formatter={(value, name) => {
                      if (name === 'accuracy') return [`${value}%`, 'Taxa de acerto']
                      return [value, name]
                    }}
                    labelFormatter={(label) => `Disciplina: ${label}`}
                    contentStyle={{
                      background: '#ffffff',
                      border: '1px solid #e5e7eb',
                      borderRadius: '12px',
                      color: '#0f172a'
                    }}
                  />
                  <Bar dataKey="accuracy" fill="#e30613" radius={[12, 12, 0, 0]} maxBarSize={90}>
                    <LabelList
                      dataKey="accuracy"
                      position="top"
                      formatter={(value) => `${value}%`}
                      fill="#0f172a"
                      fontSize={13}
                    />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex h-[260px] items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white text-slate-500">
              Nenhum dado disponível ainda. Responda algumas questões para gerar o relatório.
            </div>
          )}
        </div>
      </section>

      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-2xl font-semibold text-slate-900">
          Detalhamento por disciplina
        </h2>

        <div className="mt-6 overflow-hidden rounded-2xl border border-slate-200">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="px-4 py-3 font-semibold">Disciplina</th>
                <th className="px-4 py-3 font-semibold">Respondidas</th>
                <th className="px-4 py-3 font-semibold">Acertos</th>
                <th className="px-4 py-3 font-semibold">Taxa de acerto</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-200 bg-white text-slate-700">
              {hasData ? (
                chartData.map((item) => (
                  <tr key={item.subject} className="hover:bg-red-50/50">
                    <td className="px-4 py-4 font-medium text-slate-900">{item.subject}</td>
                    <td className="px-4 py-4">{item.attempts}</td>
                    <td className="px-4 py-4">{item.correct}</td>
                    <td className="px-4 py-4">
                      <span className="rounded-full bg-red-50 px-3 py-1 text-xs font-semibold text-red-700">
                        {item.accuracy}%
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td className="px-4 py-4 text-slate-500" colSpan="4">
                    Nenhum resultado encontrado.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Total de simulados</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {report?.simulations ?? report?.total_attempts ?? 0}
          </p>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Melhor sequência</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {report?.best_streak ?? 0}
          </p>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-slate-600">Disciplinas estudadas</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {report?.subjects_studied ?? 0}
          </p>
        </div>
      </section>
    </div>
  )
}