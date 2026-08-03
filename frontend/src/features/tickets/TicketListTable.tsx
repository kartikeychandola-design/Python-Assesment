import {
  TICKET_PRIORITY_LABELS,
  TICKET_STATUS_LABELS,
} from '../../constants/ticket'
import { navigate } from '../../routes/navigation'
import type { Ticket } from '../../types/ticket'

interface TicketListTableProps {
  tickets: Ticket[]
}

function formatTimestamp(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

export function TicketListTable({ tickets }: TicketListTableProps) {
  if (tickets.length === 0) {
    return <p className="empty-state">No tickets match the current filters.</p>
  }

  return (
    <div className="table-wrap">
      <table className="ticket-table">
        <thead>
          <tr>
            <th scope="col">Title</th>
            <th scope="col">Status</th>
            <th scope="col">Priority</th>
            <th scope="col">Updated</th>
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => (
            <tr key={ticket.id}>
              <td>
                <button
                  type="button"
                  className="ticket-link"
                  onClick={() =>
                    navigate({ name: 'ticket-detail', ticketId: ticket.id })
                  }
                >
                  <span className="ticket-title">{ticket.title}</span>
                  <span className="ticket-id">{ticket.id}</span>
                </button>
              </td>
              <td>
                <span className={`status-pill status-pill--${ticket.status}`}>
                  {TICKET_STATUS_LABELS[ticket.status]}
                </span>
              </td>
              <td>{TICKET_PRIORITY_LABELS[ticket.priority]}</td>
              <td>{formatTimestamp(ticket.updated_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
