import { BookOpen, FlaskConical, MessageSquare, Link2, ArrowRight } from 'lucide-react'

const FEATURES = [
  {
    icon: BookOpen,
    color: 'text-blue-400',
    bg: 'bg-blue-900/30 border-blue-800/40',
    title: 'Research-Backed Answers',
    desc: 'Every response is grounded in peer-reviewed publications from OpenAlex and PubMed.',
  },
  {
    icon: FlaskConical,
    color: 'text-emerald-400',
    bg: 'bg-emerald-900/30 border-emerald-800/40',
    title: 'Clinical Trial Discovery',
    desc: 'Surface recruiting and completed trials from ClinicalTrials.gov with eligibility and location context.',
  },
  {
    icon: MessageSquare,
    color: 'text-purple-400',
    bg: 'bg-purple-900/30 border-purple-800/40',
    title: 'Context-Aware Follow-Ups',
    desc: 'Continue refining your research through multi-turn conversation — disease context is remembered.',
  },
  {
    icon: Link2,
    color: 'text-amber-400',
    bg: 'bg-amber-900/30 border-amber-800/40',
    title: 'Full Source Attribution',
    desc: 'Every claim links back to the original publication or trial record. No black-box generation.',
  },
]

const EXAMPLE_PROMPTS = [
  'Latest treatment for lung cancer',
  'Clinical trials for diabetes in India',
  'Top researchers in Alzheimer\'s disease',
  'Recent studies on heart disease prevention',
  'Deep Brain Stimulation for Parkinson\'s disease',
  'mRNA vaccine efficacy in immunocompromised patients',
]

export default function LandingPanel({ onPrompt }) {
  return (
    <div className="h-full overflow-y-auto">
      <div className="max-w-2xl mx-auto px-6 py-10 space-y-10">

        {/* Hero */}
        <div className="text-center space-y-3">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-900/40 border border-blue-800/50 text-blue-400 text-xs font-medium mb-2">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse" />
            Research Preview
          </div>
          <h2 className="text-3xl font-bold text-white tracking-tight">
            AI Medical Research<br />
            <span className="text-blue-400">Assistant</span>
          </h2>
          <p className="text-slate-400 text-sm leading-relaxed max-w-md mx-auto">
            Explore peer-reviewed publications and active clinical trials with
            context-aware AI assistance. Ask naturally, refine with follow-ups,
            and inspect every source.
          </p>
        </div>

        {/* Feature cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {FEATURES.map(({ icon: Icon, color, bg, title, desc }) => (
            <div key={title} className={`glass-card p-4 border ${bg} space-y-2`}>
              <div className={`w-8 h-8 rounded-lg border ${bg} flex items-center justify-center`}>
                <Icon className={`w-4 h-4 ${color}`} />
              </div>
              <h3 className="text-sm font-semibold text-white">{title}</h3>
              <p className="text-xs text-slate-400 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>

        {/* Example prompts */}
        <div className="space-y-3">
          <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Example Queries
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {EXAMPLE_PROMPTS.map((prompt) => (
              <button
                key={prompt}
                onClick={() => onPrompt(prompt)}
                className="flex items-center justify-between gap-2 px-3 py-2.5 rounded-lg
                  bg-slate-800/60 border border-slate-700/50 hover:border-blue-600/50
                  hover:bg-slate-800 text-left text-xs text-slate-300 hover:text-white
                  transition-all duration-200 group"
              >
                <span>{prompt}</span>
                <ArrowRight className="w-3 h-3 text-slate-600 group-hover:text-blue-400 flex-shrink-0 transition-colors" />
              </button>
            ))}
          </div>
        </div>

        {/* Disclaimer */}
        <div className="glass-card p-4 border border-amber-800/30 bg-amber-900/10">
          <p className="text-xs text-amber-400/80 leading-relaxed">
            <strong className="text-amber-400">Research tool only.</strong> CuraLink is not a medical
            device and does not provide clinical advice. All results are sourced from public
            research databases. Always consult a qualified healthcare professional.
          </p>
        </div>

      </div>
    </div>
  )
}
