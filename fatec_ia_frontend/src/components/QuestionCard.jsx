import { useEffect, useMemo, useState } from 'react'

export default function QuestionCard({ question, onSubmit, result, sending }) {
  const [selected, setSelected] = useState('')

  useEffect(() => {
    setSelected('')
  }, [question?.id])

  const alternatives = useMemo(() => {
    if (!question?.alternatives) return []
    return Object.entries(question.alternatives)
  }, [question])

  if (!question) {
    return (
      <div className="rounded-3xl border border-slate-200 bg-white p-8 text-slate-500 shadow-sm">
        Gere uma questão para começar.
      </div>
    )
  }

  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm md:p-8">
      <div className="flex flex-wrap items-center gap-3">
        <span className="rounded-full border border-red-200 bg-red-50 px-3 py-1 text-xs font-semibold text-red-700">
          {question.subject_name || question.subject || 'Disciplina'}
        </span>
        <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-600">
          {question.difficulty || 'Nível não informado'}
        </span>
      </div>

      <h2 className="mt-5 text-2xl font-semibold leading-snug text-slate-900">
        {question.statement}
      </h2>

      <div className="mt-6 space-y-3">
        {alternatives.map(([letter, text]) => (
          <label
            key={letter}
            className={`flex cursor-pointer items-start gap-3 rounded-2xl border p-4 transition ${
              selected === letter
                ? 'border-red-600 bg-red-50'
                : 'border-slate-200 bg-white hover:border-red-300 hover:bg-red-50'
            }`}
          >
            <input
              type="radio"
              name="answer"
              className="mt-1 accent-red-600"
              checked={selected === letter}
              onChange={() => setSelected(letter)}
            />
            <div>
              <p className="text-sm font-semibold text-red-700">Alternativa {letter}</p>
              <p className="text-slate-700">{text}</p>
            </div>
          </label>
        ))}
      </div>

      <button
        disabled={!selected || sending}
        onClick={() => onSubmit(selected)}
        className="mt-6 rounded-2xl bg-red-600 px-5 py-3 font-semibold text-white transition hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {sending ? 'Enviando resposta...' : 'Responder questão'}
      </button>

      {result ? (
        <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-5">
          <p
            className={`text-sm font-semibold ${
              result?.is_correct ? 'text-emerald-700' : 'text-red-700'
            }`}
          >
            {result?.is_correct ? 'Resposta correta' : 'Resposta incorreta'}
          </p>

          <p className="mt-2 text-slate-700">
            Sua resposta: {String(result?.selected_answer ?? '-')}
          </p>

          {question?.correct_answer ? (
            <p className="mt-1 text-slate-700">
              Gabarito: {String(question.correct_answer)}
            </p>
          ) : null}

          <p className="mt-4 text-slate-700">
            {typeof result?.generated_feedback === 'string'
              ? result.generated_feedback
              : typeof question?.explanation === 'string'
              ? question.explanation
              : 'Feedback indisponível.'}
          </p>
        </div>
      ) : null}
    </div>
  )
}