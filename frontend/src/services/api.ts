const API_BASE = (import.meta.env.VITE_API_URL?.trim().replace(/\/$/, '') || '/api/v1')
const TOKEN_KEY = 'provider_risk_token'
export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setToken = (token: string) => localStorage.setItem(TOKEN_KEY, token)
export const clearToken = () => localStorage.removeItem(TOKEN_KEY)

async function readPayload(response: Response): Promise<any> {
  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) return response.json().catch(() => null)
  return response.text().catch(() => '')
}
function messageFrom(payload: any, fallback: string): string {
  if (typeof payload === 'string' && payload.trim()) return payload
  if (typeof payload?.detail === 'string') return payload.detail
  if (Array.isArray(payload?.detail)) return payload.detail.map((item: any) => item.msg || JSON.stringify(item)).join('; ')
  if (typeof payload?.message === 'string') return payload.message
  return fallback
}
export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  const payload = await readPayload(response)
  if (response.status === 401) { clearToken(); window.dispatchEvent(new Event('session-expired')) }
  if (!response.ok) throw new Error(messageFrom(payload, `Error ${response.status}: no se pudo completar la solicitud`))
  return payload as T
}
export async function download(path: string, filename: string) {
  const headers = new Headers()
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  const response = await fetch(`${API_BASE}${path}`, { headers })
  if (!response.ok) {
    const payload = await readPayload(response)
    if (response.status === 401) { clearToken(); window.dispatchEvent(new Event('session-expired')) }
    throw new Error(messageFrom(payload, 'No se pudo descargar el reporte'))
  }
  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a'); link.href = url; link.download = filename
  document.body.appendChild(link); link.click(); link.remove()
  window.setTimeout(() => URL.revokeObjectURL(url), 1500)
}
