import {
  TICKET_PRIORITY_LABELS,
  TICKET_STATUS_LABELS,
} from '../../constants/ticket'
import type { Ticket } from '../../types/ticket'

interface TicketSummaryProps {
  ticket: Ticket
}

function formatTimestamp(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

export function TicketSummary({ ticket }: TicketSummaryProps) {
  return (
    <dl className="ticket-summary">
      <div>
        <dt>Status</dt>
        <dd>
          <span className={`status-pill status-pill--${ticket.status}`}>
            {TICKET_STATUS_LABELS[ticket.status]}
          </span>
        </dd>
      </div>
      <div>
        <dt>Priority</dt>
        <dd>{TICKET_PRIORITY_LABELS[ticket.priority]}</dd>
      </div>
      <div>
        <dt>Created by</dt>
        <dd className="mono">{ticket.created_by_id}</dd>
      </div>
      <div>
        <dt>Assignee</dt>
        <dd className="mono">{ticket.assigned_to_id ?? 'Unassigned'}</dd>
      </div>
      <div>
        <dt>Created</dt>
        <dd>{formatTimestamp(ticket.created_at)}</dd>
      </div>
      <div>
        <dt>Updated</dt>
        <dd>{formatTimestamp(ticket.updated_at)}</dd>
      </div>
      <div>
        <dt>Version</dt>
        <dd>{ticket.version}</dd>
      </div>
    </dl>
  )
}
