import ReactMarkdown from 'react-markdown'
import { Bot, User, AlertCircle } from 'lucide-react'

function formatTime(date) {
  return new Date(date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export default function ChatMessage({ message }) {
  const isUser      = message.role === 'user'
  const isError     = message.isError
  const isAssistant = message.role === 'assistant'

  let parsed = null

  if (isAssistant && !isError) {
    try {
      let text = message.content

      //  Extract JSON between first { and last }
      const start = text.indexOf('{')
      const end = text.lastIndexOf('}')

      if (start !== -1 && end !== -1) {
        const jsonString = text.substring(start, end + 1)
        parsed = JSON.parse(jsonString)
      }
    } catch (e) {
      parsed = null
    }
  }

  return (
    <div className={`flex gap-3 message-enter ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center text-xs
          ${isUser
            ? 'bg-blue-600 text-white'
            : isError
            ? 'bg-red-900 text-red-400'
            : 'bg-slate-700 text-blue-400'
          }`}
      >
        {isUser
          ? <User className="w-3.5 h-3.5" />
          : isError
          ? <AlertCircle className="w-3.5 h-3.5" />
          : <Bot className="w-3.5 h-3.5" />}
      </div>

      {/* Bubble */}
      <div className={`max-w-[85%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        <div
          className={`px-3 py-2 rounded-xl text-sm leading-relaxed
            ${isUser
              ? 'bg-blue-600 text-white rounded-tr-sm'
              : isError
              ? 'bg-red-900/40 text-red-300 border border-red-800/50 rounded-tl-sm'
              : 'bg-slate-700/60 text-slate-200 rounded-tl-sm'
            }`}
        >
          {isAssistant && !isError ? (
            parsed ? (
              <div className="space-y-3">
                <div>
                  <h4 className="text-blue-400 font-semibold text-xs mb-1">🧠 Overview</h4>
                  <p className="text-sm">{parsed.condition_overview}</p>
                </div>

                <div>
                  <h4 className="text-purple-400 font-semibold text-xs mb-1">📊 Research Insights</h4>
                  <ReactMarkdown className="prose-dark text-sm">
                    {parsed.research_insights}
                  </ReactMarkdown>
                </div>

                <div>
                  <h4 className="text-yellow-400 font-semibold text-xs mb-1">⚡ Key Takeaway</h4>
                  <p className="text-sm">{parsed.key_takeaway}</p>
                </div>

                <div>
                  <h4 className="text-green-400 font-semibold text-xs mb-1">💬 Answer</h4>
                  <p className="text-sm">{parsed.conversational_answer}</p>
                </div>
              </div>
            ) : (
              <div className="prose-dark">
                <ReactMarkdown>{message.content}</ReactMarkdown>
              </div>
            )
          ) : (
            <span>{message.content}</span>
          )}
        </div>

        <span className="text-[10px] text-slate-600">
          {formatTime(message.timestamp)}
        </span>
      </div>
    </div>
  )
}