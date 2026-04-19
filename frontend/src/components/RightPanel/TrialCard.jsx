import { ExternalLink, MapPin, Activity, Users, Beaker } from 'lucide-react'

function statusBadge(status) {
  const s = (status || '').toLowerCase()
  if (s.includes('recruiting'))        return { label: 'Recruiting',        cls: 'badge-green' }
  if (s.includes('active'))            return { label: 'Active',            cls: 'badge-blue'  }
  if (s.includes('completed'))         return { label: 'Completed',         cls: 'badge-slate' }
  if (s.includes('not yet'))           return { label: 'Not Yet Recruiting', cls: 'badge-amber' }
  return status ? { label: status, cls: 'badge-slate' } : null
}

export default function TrialCard({ trial, index }) {
  const badge = statusBadge(trial.status)

  return (
    <div className="glass-card p-4 space-y-3 hover:border-slate-600/70 transition-colors animate-fade-in">
      {/* Title row */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-2.5 flex-1 min-w-0">
          <span className="flex-shrink-0 w-5 h-5 rounded bg-emerald-900/50 text-emerald-400 text-[10px] font-bold flex items-center justify-center mt-0.5">
            {index + 1}
          </span>
          <h4 className="text-sm font-medium text-white leading-snug line-clamp-2">
            {trial.title || 'Untitled Trial'}
          </h4>
        </div>
        {trial.url && (
          <a
            href={trial.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex-shrink-0 p-1.5 rounded-lg bg-slate-700/50 hover:bg-emerald-900/50
              text-slate-400 hover:text-emerald-400 transition-colors"
            title="Open on ClinicalTrials.gov"
          >
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        )}
      </div>

      {/* Summary */}
      {trial.summary && (
        <p className="text-xs text-slate-400 leading-relaxed line-clamp-2">{trial.summary}</p>
      )}

      {/* Eligibility snippet */}
      {trial.eligibility && (
        <div className="bg-slate-800/40 rounded-lg px-3 py-2">
          <p className="text-[11px] text-slate-500 leading-relaxed line-clamp-2">
            <strong className="text-slate-400">Eligibility: </strong>
            {trial.eligibility}
          </p>
        </div>
      )}

      {/* Meta row */}
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
        {badge && <span className={`${badge.cls} text-[10px]`}>{badge.label}</span>}

        {trial.phase && (
          <span className="flex items-center gap-1 text-[11px] text-slate-500">
            <Beaker className="w-3 h-3" />
            {trial.phase}
          </span>
        )}

        {trial.locations?.length > 0 && (
          <span className="flex items-center gap-1 text-[11px] text-slate-500">
            <MapPin className="w-3 h-3" />
            {trial.locations.slice(0, 2).join(', ')}
            {trial.locations.length > 2 && ` +${trial.locations.length - 2}`}
          </span>
        )}

        {trial.interventions?.length > 0 && (
          <span className="flex items-center gap-1 text-[11px] text-slate-500">
            <Activity className="w-3 h-3" />
            {trial.interventions.slice(0, 1).join(', ')}
          </span>
        )}

        {trial.platform && (
          <span className="badge-slate text-[10px]">{trial.platform}</span>
        )}
      </div>

      {/* Contact */}
      {trial.contact && (
        <p className="text-[11px] text-slate-600">
          Contact: {trial.contact}
        </p>
      )}
    </div>
  )
}
