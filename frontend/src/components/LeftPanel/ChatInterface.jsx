import { useEffect, useRef } from 'react'
import ChatMessage from './ChatMessage'
import LoadingDots from '../shared/LoadingDots'

export default function ChatInterface({ messages, isLoading, statusText }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-center px-4 py-8 gap-3">
        <div className="w-12 h-12 rounded-full bg-blue-900/40 border border-blue-800/50 flex items-center justify-center">
          <span className="text-2xl">💬</span>
        </div>
        <p className="text-slate-500 text-sm leading-relaxed max-w-xs">
          Ask a question above or use the structured fields to explore medical research and clinical trials.
        </p>
        <div className="mt-2 space-y-1.5 w-full max-w-xs">
          {[
            'Latest treatment for lung cancer',
            'Clinical trials for diabetes in India',
            'Alzheimer\'s disease deep brain stimulation',
          ].map((prompt) => (
            <div
              key={prompt}
              className="text-xs text-slate-500 bg-slate-800/50 border border-slate-700/50 rounded-lg px-3 py-2 italic"
            >
              "{prompt}"
            </div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 overflow-y-auto py-4 px-3 space-y-4">
      {messages.map((msg) => (
        <ChatMessage key={msg.id} message={msg} />
      ))}

      {isLoading && (
        <div className="flex gap-3 message-enter">
          <div className="flex-shrink-0 w-7 h-7 rounded-full bg-slate-700 flex items-center justify-center">
            <span className="text-xs">🤖</span>
          </div>
          <div className="bg-slate-700/60 rounded-xl rounded-tl-sm px-3 py-2.5 flex flex-col gap-2">
            <LoadingDots size="sm" />
            {statusText && (
              <p className="text-xs text-slate-400 animate-pulse">{statusText}</p>
            )}
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}
