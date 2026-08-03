import { ApiError, type ApiErrorBody } from '../types/api-error'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api/v1'

function getActingUserId(): string | null {
  return window.localStorage.getItem('actingUserId')
}

async function parseError(response: Response): Promise<ApiError> {
  try {
    const body = (await response.json()) as ApiErrorBody
    if (body?.error?.code && body?.error?.message) {
      return new ApiError(response.status, body.error)
    }
  } catch {
    // Fall through to a generic failure.
  }
  return new ApiError(response.status, {
    code: 'http_error',
    message: `Request failed with status ${response.status}`,
  })
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
  options: { requireActingUser?: boolean } = {},
): Promise<T> {
  const headers = new Headers(init.headers)
  if (!headers.has('Accept')) {
    headers.set('Accept', 'application/json')
  }
  if (init.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }

  if (options.requireActingUser) {
    const actingUserId = getActingUserId()
    if (!actingUserId) {
      throw new ApiError(401, {
        code: 'missing_acting_user',
        message: 'Select an acting user before performing this action',
      })
    }
    headers.set('X-Acting-User-Id', actingUserId)
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  })

  if (!response.ok) {
    throw await parseError(response)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}
