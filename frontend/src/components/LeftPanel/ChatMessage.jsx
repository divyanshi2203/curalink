import ReactMarkdown from 'react-markdown'
import { Bot, User, AlertCircle } from 'lucide-react'

function formatTime(date) {
  return new Date(date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export default function ChatMessage({ message }) {
  const isUser      = message.role === 'user'
  const isError     = message.isError
  const isAssistant = message.role === 'assistant'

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
        {isUser ? <User className="w-3.5 h-3.5" /> : isError ? <AlertCircle className="w-3.5 h-3.5" /> : <Bot className="w-3.5 h-3.5" />}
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
            <div className="prose-dark">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
          ) : (
            <span>{message.content}</span>
          )}
        </div>
        <span className="text-[10px] text-slate-600">{formatTime(message.timestamp)}</span>
      </div>
    </div>
  )
}
