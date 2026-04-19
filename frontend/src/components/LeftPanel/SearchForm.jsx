import { useState } from 'react'
import { Search, FlaskConical, MapPin, ChevronDown, ChevronUp } from 'lucide-react'

export default function SearchForm({ onSubmit, isLoading, activeContext }) {
  const [disease,  setDisease]  = useState(activeContext?.disease  || '')
  const [query,    setQuery]    = useState('')
  const [location, setLocation] = useState(activeContext?.location || '')
  const [expanded, setExpanded] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    const q = query.trim() || disease.trim()
    if (!q || isLoading) return
    onSubmit({ message: q, disease: disease.trim(), location: location.trim(), query: query.trim() })
    setQuery('')
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-3">
      {/* Quick query bar */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 pointer-events-none" />
        <input
          type="text"
          placeholder="Ask a medical research question…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          disabled={isLoading}
          className="input-field pl-9 pr-20"
        />
        <button
          type="submit"
          disabled={isLoading || (!query.trim() && !disease.trim())}
          className="absolute right-2 top-1/2 -translate-y-1/2 btn-primary py-1 px-3 text-xs"
        >
          Search
        </button>
      </div>

      {/* Toggle structured fields */}
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-300 transition-colors"
      >
        {expanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
        {expanded ? 'Hide' : 'Add'} structured fields
      </button>

      {expanded && (
        <div className="space-y-2 animate-fade-in">
          <div className="relative">
            <FlaskConical className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-500 pointer-events-none" />
            <input
              type="text"
              placeholder="Disease (e.g. Parkinson's disease)"
              value={disease}
              onChange={(e) => setDisease(e.target.value)}
              disabled={isLoading}
              className="input-field pl-9 text-xs"
            />
          </div>
          <div className="relative">
            <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-500 pointer-events-none" />
            <input
              type="text"
              placeholder="Location (e.g. Toronto, Canada)"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              disabled={isLoading}
              className="input-field pl-9 text-xs"
            />
          </div>
        </div>
      )}

      {/* Active context indicator */}
      {(activeContext?.disease || activeContext?.location) && (
        <div className="flex flex-wrap gap-1.5 text-xs">
          {activeContext.disease && (
            <span className="badge-blue">
              <FlaskConical className="w-3 h-3" />
              {activeContext.disease}
            </span>
          )}
          {activeContext.location && (
            <span className="badge-slate">
              <MapPin className="w-3 h-3" />
              {activeContext.location}
            </span>
          )}
        </div>
      )}
    </form>
  )
}
