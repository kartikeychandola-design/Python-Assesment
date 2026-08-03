import type { TicketPriority, TicketStatus } from '../types/ticket'

export const PAGE_SIZE = 20

export const TICKET_STATUS_LABELS: Record<TicketStatus, string> = {
  open: 'Open',
  in_progress: 'In Progress',
  resolved: 'Resolved',
  closed: 'Closed',
  cancelled: 'Cancelled',
}

export const TICKET_PRIORITY_LABELS: Record<TicketPriority, string> = {
  low: 'Low',
  medium: 'Medium',
  high: 'High',
}

export const TICKET_STATUS_OPTIONS = Object.entries(TICKET_STATUS_LABELS).map(
  ([value, label]) => ({ value: value as TicketStatus, label }),
)

export const TICKET_PRIORITY_OPTIONS = Object.entries(TICKET_PRIORITY_LABELS).map(
  ([value, label]) => ({ value: value as TicketPriority, label }),
)
