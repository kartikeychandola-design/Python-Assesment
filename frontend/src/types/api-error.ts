export interface ApiFieldError {
  field: string
  message: string
}

export interface ApiErrorBody {
  error: {
    code: string
    message: string
    details?: {
      fields?: ApiFieldError[]
      [key: string]: unknown
    }
  }
}

export class ApiError extends Error {
  readonly code: string
  readonly status: number
  readonly details?: ApiErrorBody['error']['details']

  constructor(status: number, body: ApiErrorBody['error']) {
    super(body.message)
    this.name = 'ApiError'
    this.status = status
    this.code = body.code
    this.details = body.details
  }
}
