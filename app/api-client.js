// The Next rewrite keeps requests same-origin in development and production.
export function createApi() {
  let token = ''
  return async function request(path, method = 'GET', payload) {
    const headers = { Accept: 'application/json' }
    if (payload) headers['Content-Type'] = 'application/json'
    if (token) headers.Authorization = 'Bearer ' + token
    const unavailable = 'The review service is unavailable. Retry in a moment. For local use, check port 8000.'
    let response
    try {
      response = await fetch('/api/' + path, {
        method, headers, cache: 'no-store', signal: AbortSignal.timeout(60000),
        body: payload ? JSON.stringify(payload) : undefined
      })
    } catch {
      throw Error(unavailable)
    }
    if (method === 'DELETE') token = ''
    if (response.status === 204) return
    const data = await response.json().catch(() => null)
    if (!data || response.status >= 500) throw Error(unavailable)
    if (!response.ok) {
      const detail = data.detail
      throw Error(Array.isArray(detail) ? detail.map(e => e.loc.slice(1).join('.') + ' ' + e.msg).join(' · ') : detail || 'Request failed')
    }
    if (data.token) {
      token = data.token
      delete data.token
    }
    return data
  }
}
