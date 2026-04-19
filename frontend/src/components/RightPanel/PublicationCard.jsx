import { ExternalLink, BookOpen, Calendar, Users } from 'lucide-react'

function relevanceBadge(score) {
  if (!score) return null
  if (score >= 0.75) return { label: 'Highly Relevant', cls: 'badge-green' }
  if (score >= 0.5)  return { label: 'Relevant',        cls: 'badge-blue'  }
  return null
}

export default function PublicationCard({ pub, index }) {
  const badge = relevanceBadge(pub.rank_score)

  return (
    <div className="glass-card p-4 space-y-3 hover:border-slate-600/70 transition-colors animate-fade-in">
      {/* Title row */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-2.5 flex-1 min-w-0">
          <span className="flex-shrink-0 w-5 h-5 rounded bg-blue-900/50 text-blue-400 text-[10px] font-bold flex items-center justify-center mt-0.5">
            {index + 1}
          </span>
          <h4 className="text-sm font-medium text-white leading-snug line-clamp-2">
            {pub.title || 'Untitled Publication'}
          </h4>
        </div>
        {pub.url && (
          <a
            href={pub.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex-shrink-0 p-1.5 rounded-lg bg-slate-700/50 hover:bg-blue-900/50
              text-slate-400 hover:text-blue-400 transition-colors"
            title="Open source"
          >
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        )}
      </div>

      {/* Abstract snippet */}
      {pub.abstract && (
        <p className="text-xs text-slate-400 leading-relaxed line-clamp-3">{pub.abstract}</p>
      )}

      {/* Meta row */}
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
        {pub.year && (
          <span className="flex items-center gap-1 text-[11px] text-slate-500">
            <Calendar className="w-3 h-3" />
            {pub.year}
          </span>
        )}
        {pub.journal && (
          <span className="flex items-center gap-1 text-[11px] text-slate-500">
            <BookOpen className="w-3 h-3" />
            <span className="truncate max-w-[160px]">{pub.journal}</span>
          </span>
        )}
        {pub.authors?.length > 0 && (
          <span className="flex items-center gap-1 text-[11px] text-slate-500">
            <Users className="w-3 h-3" />
            {pub.authors.slice(0, 2).join(', ')}
            {pub.authors.length > 2 && ` +${pub.authors.length - 2}`}
          </span>
        )}
        {pub.platform && (
          <span className="badge-slate text-[10px]">{pub.platform}</span>
        )}
        {badge && (
          <span className={`${badge.cls} text-[10px]`}>{badge.label}</span>
        )}
      </div>
    </div>
  )
}
