import { Stethoscope, RotateCcw } from 'lucide-react'
import SearchForm from './SearchForm'
import ChatInterface from './ChatInterface'

export default function LeftPanel({
  messages,
  isLoading,
  statusText,
  activeContext,
  onSubmit,
  onClear,
}) {
  return (
    <div className="h-full flex flex-col bg-slate-900 border-r border-slate-700/50">
      {/* Header */}
      <div className="flex-shrink-0 px-4 pt-4 pb-3 border-b border-slate-700/50 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center">
              <Stethoscope className="w-4 h-4 text-white" />
            </div>
            <div>
              <h1 className="text-sm font-bold text-white tracking-tight">CuraLink</h1>
              <p className="text-[10px] text-slate-500">AI Medical Research Assistant</p>
            </div>
          </div>
          {messages.length > 0 && (
            <button
              onClick={onClear}
              title="New session"
              className="btn-ghost p-1.5 rounded-lg"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        {/* Search form */}
        <SearchForm
          onSubmit={onSubmit}
          isLoading={isLoading}
          activeContext={activeContext}
        />
      </div>

      {/* Chat area */}
      <ChatInterface
        messages={messages}
        isLoading={isLoading}
        statusText={statusText}
      />

      {/* Footer note */}
      <div className="flex-shrink-0 px-4 py-2.5 border-t border-slate-700/50">
        <p className="text-[10px] text-slate-600 text-center leading-relaxed">
          Powered by OpenAlex · PubMed · ClinicalTrials.gov · Open-source LLM
        </p>
      </div>
    </div>
  )
}
