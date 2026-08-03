export type TicketStatus =
  | 'open'
  | 'in_progress'
  | 'resolved'
  | 'closed'
  | 'cancelled'

export type TicketPriority = 'low' | 'medium' | 'high'

export interface Ticket {
  id: string
  title: string
  description: string
  priority: TicketPriority
  status: TicketStatus
  assigned_to_id: string | null
  created_by_id: string
  created_at: string
  updated_at: string
  version: number
}

export interface TicketListResponse {
  items: Ticket[]
  limit: number
  offset: number
}

export interface TicketListParams {
  status?: TicketStatus
  priority?: TicketPriority
  assigned_to_id?: string
  created_by_id?: string
  q?: string
  limit?: number
  offset?: number
}

export interface TicketUpdateInput {
  title?: string
  description?: string
  priority?: TicketPriority
  assigned_to_id?: string | null
}

export interface AllowedTransitionsResponse {
  current_status: TicketStatus
  allowed_statuses: TicketStatus[]
}
