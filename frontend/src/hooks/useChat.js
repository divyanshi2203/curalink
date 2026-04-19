import { useState, useCallback, useRef } from 'react'
import { v4 as uuidv4 } from 'uuid'
import api from '../services/api'

const SESSION_KEY = 'curalink_session_id'

function getOrCreateSessionId() {
  let id = sessionStorage.getItem(SESSION_KEY)
  if (!id) {
    id = uuidv4()
    sessionStorage.setItem(SESSION_KEY, id)
  }
  return id
}

export function useChat() {
  const [messages, setMessages]           = useState([])
  const [results, setResults]             = useState(null)
  const [isLoading, setIsLoading]         = useState(false)
  const [statusText, setStatusText]       = useState('')
  const [error, setError]                 = useState(null)
  const [activeContext, setActiveContext] = useState({ disease: '', location: '' })
  const sessionId                         = useRef(getOrCreateSessionId())
  const isFirstQuery                      = useRef(true)

  const appendMessage = useCallback((role, content, meta = {}) => {
    setMessages((prev) => [
      ...prev,
      { id: uuidv4(), role, content, timestamp: new Date(), ...meta },
    ])
  }, [])

  const sendQuery = useCallback(
    async ({ message, disease = '', location = '', query = '' }) => {
      if (isLoading) return
      setError(null)
      setIsLoading(true)

      const isFollowup = !isFirstQuery.current
      const userText = message || query || disease

      appendMessage('user', userText)

      // Progressive status messages
      const statusSteps = [
        '🔍 Analyzing your query…',
        '📚 Retrieving publications from OpenAlex & PubMed…',
        '🧪 Fetching clinical trials from ClinicalTrials.gov…',
        '⚖️ Filtering and ranking results…',
        '🤖 Synthesizing evidence with AI…',
      ]
      let stepIdx = 0
      setStatusText(statusSteps[0])
      const statusInterval = setInterval(() => {
        stepIdx = Math.min(stepIdx + 1, statusSteps.length - 1)
        setStatusText(statusSteps[stepIdx])
      }, 4000)

      try {
        // Persist context: prefer explicit fields, fall back to prior context
        const effectiveDisease   = disease   || activeContext.disease
        const effectiveLocation  = location  || activeContext.location

        const payload = {
          session_id:  sessionId.current,
          message:     userText,
          disease:     effectiveDisease,
          location:    effectiveLocation,
          query:       query || message,
          is_followup: isFollowup,
        }

        const data = await api.chat(payload)

        // Update context from response
        if (data.context) {
          setActiveContext({
            disease:  data.context.disease  || effectiveDisease,
            location: data.context.location || effectiveLocation,
          })
        }

        appendMessage('assistant', data.answer, {
          structured: data.structured_response,
        })

        setResults({
          publications:        data.publications       || [],
          trials:              data.trials             || [],
          structured_response: data.structured_response || {},
          sources:             data.sources            || [],
          context:             data.context            || {},
          query:               userText,
        })

        isFirstQuery.current = false
      } catch (err) {
        setError(err.message)
        appendMessage('assistant', `❌ Error: ${err.message}`, { isError: true })
      } finally {
        clearInterval(statusInterval)
        setStatusText('')
        setIsLoading(false)
      }
    },
    [isLoading, activeContext, appendMessage]
  )

  const clearSession = useCallback(() => {
    sessionStorage.removeItem(SESSION_KEY)
    sessionId.current = uuidv4()
    sessionStorage.setItem(SESSION_KEY, sessionId.current)
    setMessages([])
    setResults(null)
    setError(null)
    setActiveContext({ disease: '', location: '' })
    isFirstQuery.current = true
  }, [])

  return {
    messages,
    results,
    isLoading,
    statusText,
    error,
    activeContext,
    sendQuery,
    clearSession,
    sessionId: sessionId.current,
  }
}
