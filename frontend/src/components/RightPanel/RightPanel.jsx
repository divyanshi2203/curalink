import LandingPanel from './LandingPanel'
import ResultsPanel from './ResultsPanel'

export default function RightPanel({ results, onPrompt }) {
  if (!results) {
    return (
      <div className="h-full bg-slate-950">
        <LandingPanel onPrompt={onPrompt} />
      </div>
    )
  }

  return (
    <div className="h-full bg-slate-950">
      <ResultsPanel results={results} />
    </div>
  )
}
