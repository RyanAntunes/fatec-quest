export default function StatCard({ title, value, description, icon: Icon }) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-slate-600">{title}</p>

          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {value}
          </p>

          <p className="mt-2 text-sm leading-6 text-slate-600">
            {description}
          </p>
        </div>

        {Icon ? (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-3 text-red-600">
            <Icon size={20} />
          </div>
        ) : null}
      </div>
    </div>
  )
}