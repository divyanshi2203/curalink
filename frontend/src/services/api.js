import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || '/api'

const client = axios.create({
  baseURL: BASE_URL,
  timeout: 120000,
  headers: { 'Content-Type': 'application/json' },
})

client.interceptors.response.use(
  (res) => res,
  (err) => {
    const message =
      err.response?.data?.detail ||
      err.response?.data?.message ||
      err.message ||
      'An unexpected error occurred'
    return Promise.reject(new Error(message))
  }
)

export const api = {
  /**
   * Main chat/research endpoint
   * @param {Object} payload
   * @param {string} payload.session_id
   * @param {string} payload.message
   * @param {string} [payload.disease]
   * @param {string} [payload.location]
   * @param {string} [payload.query]
   * @param {boolean} [payload.is_followup]
   */
  chat: (payload) => client.post('/chat', payload).then((r) => r.data),

  /**
   * Restore session state
   * @param {string} sessionId
   */
  getSession: (sessionId) => client.get(`/session/${sessionId}`).then((r) => r.data),

  /**
   * Health check
   */
  health: () => client.get('/health').then((r) => r.data),
}

export default api
