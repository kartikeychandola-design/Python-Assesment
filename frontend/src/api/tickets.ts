import { apiRequest } from './client'
import type { TicketListParams, TicketListResponse } from '../types/ticket'

export function listTickets(params: TicketListParams = {}): Promise<TicketListResponse> {
  const searchParams = new URLSearchParams()

  if (params.status) searchParams.set('status', params.status)
  if (params.priority) searchParams.set('priority', params.priority)
  if (params.assigned_to_id) searchParams.set('assigned_to_id', params.assigned_to_id)
  if (params.created_by_id) searchParams.set('created_by_id', params.created_by_id)
  if (params.q?.trim()) searchParams.set('q', params.q.trim())
  if (params.limit !== undefined) searchParams.set('limit', String(params.limit))
  if (params.offset !== undefined) searchParams.set('offset', String(params.offset))

  const query = searchParams.toString()
  return apiRequest<TicketListResponse>(`/tickets${query ? `?${query}` : ''}`)
}
