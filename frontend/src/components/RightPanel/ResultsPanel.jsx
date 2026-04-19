import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { BookOpen, FlaskConical, Link2, Lightbulb, ChevronRight } from 'lucide-react'
import PublicationCard from './PublicationCard'
import TrialCard from './TrialCard'

const TABS = [
  { id: 'summary',  label: 'Summary',       icon: Lightbulb  },
  { id: 'papers',   label: 'Publications',  icon: BookOpen   },
  { id: 'trials',   label: 'Clinical Trials', icon: FlaskConical },
  { id: 'sources',  label: 'Sources',       icon: Link2      },
]

export default function ResultsPanel({ results }) {
  const [activeTab, setActiveTab] = useState('summary')

  const { structured_response: sr = {}, publications = [], trials = [], sources = [], context = {}, query } = results

  const tabCount = {
    papers:  publications.length,
    trials:  trials.length,
    sources: sources.length,
  }

  return (
    <div className="h-full flex flex-col">
      {/* Top bar */}
      <div className="flex-shrink-0 px-5 pt-5 pb-3 border-b border-slate-700/50 space-y-2">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-white leading-tight">
              {context.disease || query || 'Research Results'}
            </h2>
            {context.location && (
              <p className="text-xs text-slate-500 mt-0.5">📍 {context.location}</p>
            )}
          </div>
          <div className="flex gap-1.5 flex-shrink-0">
            {publications.length > 0 && (
              <span className="badge-blue">{publications.length} papers</span>
            )}
            {trials.length > 0 && (
              <span className="badge-green">{trials.length} trials</span>
            )}
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-1">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors
                ${activeTab === id
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'
                }`}
            >
              <Icon className="w-3.5 h-3.5" />
              {label}
              {tabCount[id] > 0 && (
                <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${activeTab === id ? 'bg-blue-500' : 'bg-slate-700'}`}>
                  {tabCount[id]}
                </span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Tab content */}
      <div className="flex-1 overflow-y-auto px-5 py-4">

        {/* ── SUMMARY TAB ── */}
        {activeTab === 'summary' && (
          <div className="space-y-4 animate-fade-in">
            {sr.condition_overview && (
              <Section title="Condition Overview" icon="🩺">
                <p className="text-sm text-slate-300 leading-relaxed">{sr.condition_overview}</p>
              </Section>
            )}
            {sr.research_insights && (
              <Section title="Research Insights" icon="📊">
                <div className="prose-dark text-sm">
                  <ReactMarkdown>{sr.research_insights}</ReactMarkdown>
                </div>
              </Section>
            )}
            {sr.key_takeaway && (
              <div className="glass-card p-4 border border-blue-800/40 bg-blue-900/10">
                <div className="flex items-start gap-2.5">
                  <span className="text-lg">💡</span>
                  <div>
                    <h4 className="text-xs font-semibold text-blue-400 uppercase tracking-wide mb-1">Key Takeaway</h4>
                    <p className="text-sm text-slate-300 leading-relaxed">{sr.key_takeaway}</p>
                  </div>
                </div>
              </div>
            )}
            {!sr.condition_overview && !sr.research_insights && !sr.key_takeaway && (
              <EmptyState icon="📋" message="Summary will appear here after the first search." />
            )}
          </div>
        )}

        {/* ── PUBLICATIONS TAB ── */}
        {activeTab === 'papers' && (
          <div className="space-y-3 animate-fade-in">
            {publications.length > 0 ? (
              publications.map((pub, i) => (
                <PublicationCard key={pub.url || i} pub={pub} index={i} />
              ))
            ) : (
              <EmptyState icon="📚" message="No publications found for this query." />
            )}
          </div>
        )}

        {/* ── CLINICAL TRIALS TAB ── */}
        {activeTab === 'trials' && (
          <div className="space-y-3 animate-fade-in">
            {trials.length > 0 ? (
              trials.map((trial, i) => (
                <TrialCard key={trial.url || i} trial={trial} index={i} />
              ))
            ) : (
              <EmptyState icon="🧪" message="No clinical trials found matching this query and location." />
            )}
          </div>
        )}

        {/* ── SOURCES TAB ── */}
        {activeTab === 'sources' && (
          <div className="space-y-2 animate-fade-in">
            {sources.length > 0 ? (
              sources.map((src, i) => (
                <SourceRow key={i} source={src} index={i} />
              ))
            ) : (
              <EmptyState icon="🔗" message="Source references will appear here." />
            )}
          </div>
        )}
      </div>
    </div>
  )
}

function Section({ title, icon, children }) {
  return (
    <div className="glass-card p-4 space-y-2">
      <h3 className="flex items-center gap-2 text-xs font-semibold text-slate-400 uppercase tracking-wider">
        <span>{icon}</span>{title}
      </h3>
      {children}
    </div>
  )
}

function SourceRow({ source, index }) {
  return (
    <div className="flex items-start gap-3 px-3 py-2.5 rounded-lg bg-slate-800/40 border border-slate-700/40 hover:border-slate-600/60 transition-colors">
      <span className="flex-shrink-0 w-5 h-5 rounded bg-slate-700 text-slate-400 text-[10px] font-bold flex items-center justify-center mt-0.5">
        {index + 1}
      </span>
      <div className="flex-1 min-w-0 space-y-1">
        <p className="text-xs text-slate-200 leading-snug line-clamp-2 font-medium">{source.title}</p>
        {source.snippet && (
          <p className="text-[11px] text-slate-500 line-clamp-2 italic">"{source.snippet}"</p>
        )}
        <div className="flex items-center gap-2 flex-wrap">
          {source.year && <span className="text-[10px] text-slate-600">{source.year}</span>}
          {source.platform && <span className="badge-slate text-[10px]">{source.platform}</span>}
          {source.url && (
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-0.5 text-[10px] text-blue-500 hover:text-blue-400 transition-colors"
            >
              View <ChevronRight className="w-2.5 h-2.5" />
            </a>
          )}
        </div>
      </div>
    </div>
  )
}

function EmptyState({ icon, message }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-3 text-center">
      <span className="text-3xl opacity-50">{icon}</span>
      <p className="text-sm text-slate-600 max-w-xs">{message}</p>
    </div>
  )
}
