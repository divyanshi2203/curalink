import { useCallback } from 'react'
import LeftPanel from './components/LeftPanel/LeftPanel'
import RightPanel from './components/RightPanel/RightPanel'
import { useChat } from './hooks/useChat'

export default function App() {
  const {
    messages,
    results,
    isLoading,
    statusText,
    activeContext,
    sendQuery,
    clearSession,
  } = useChat()

  const handleSubmit = useCallback(
    (payload) => sendQuery(payload),
    [sendQuery]
  )

  const handlePrompt = useCallback(
    (prompt) => sendQuery({ message: prompt }),
    [sendQuery]
  )

  return (
    <div className="flex h-screen w-screen overflow-hidden">
      {/* Left panel – fixed width */}
      <div className="w-[380px] flex-shrink-0 flex flex-col">
        <LeftPanel
          messages={messages}
          isLoading={isLoading}
          statusText={statusText}
          activeContext={activeContext}
          onSubmit={handleSubmit}
          onClear={clearSession}
        />
      </div>

      {/* Right panel – fills remaining space */}
      <div className="flex-1 min-w-0">
        <RightPanel results={results} onPrompt={handlePrompt} />
      </div>
    </div>
  )
}
